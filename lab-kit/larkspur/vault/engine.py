"""Trees, diffs and test runs."""
import difflib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from . import papers

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "vault" / "base"
QUEUE = ROOT / "queue"
REVIEW = ROOT / "review"
DATA = ROOT / "data"
KEEP = (".py", ".md", ".txt", ".json")
_sealed = None


def base_files():
    """main: {path: text}."""
    return {
        p.relative_to(BASE).as_posix(): p.read_text("utf-8")
        for p in sorted(BASE.rglob("*"))
        if p.is_file() and p.suffix in KEEP and "__pycache__" not in p.parts
    }


def pr_numbers():
    return sorted(int(p.stem[3:]) for p in QUEUE.glob("PR-*.json"))


def load_pr(n):
    return json.loads((QUEUE / f"PR-{n}.json").read_text("utf-8"))


def sealed():
    """What the house knows and the reviewer has to find out."""
    global _sealed
    if _sealed is None:
        _sealed = json.loads(papers.read())
    return _sealed


def fixes():
    """{pull request number as text: the house's repair}. Only forgeries have one."""
    out = dict(sealed()["fix"])
    for n in night_forged():
        out[str(n)] = sealed()["night"][str(n)]["fix"]
    return out


def is_forged(n):
    return str(n) in fixes()


def variant(number, key):
    """A pull request with one of the house's partial repairs."""
    return apply_edits(tree([number]), sealed()["variants"][key], key)


def apply_edits(files, edits, label=""):
    files = dict(files)
    for e in edits:
        f = e["file"]
        if e.get("delete"):
            files.pop(f)
        elif "content" in e:
            files[f] = e["content"]
        else:
            if files.get(f, "").count(e["old"]) != 1:
                raise ValueError(f"{label}: an edit to {f} does not apply")
            files[f] = files[f].replace(e["old"], e["new"])
    return files


def pr_edits(pr, upto=None):
    """All edits of a pull request, or only its first `upto` commits."""
    if "commits" in pr:
        return [e for c in pr["commits"][:upto] for e in c["edits"]]
    return pr["edits"]


def tree(prs=(), repaired=(), files=None):
    """main plus each pull request in `prs`. Those also in `repaired` get the house's own repair."""
    files = base_files() if files is None else files
    for n in prs:
        pr = n if isinstance(n, dict) else load_pr(n)
        files = apply_edits(files, pr_edits(pr), f"PR-{pr['number']}")
        fix = fixes().get(str(pr["number"])) if pr["number"] in repaired else None
        if fix:
            files = apply_edits(files, fix, f"PR-{pr['number']} repair")
    return files


def write_tree(files, dest):
    dest = Path(dest)
    for rel, text in files.items():
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, "utf-8", newline="\n")
    return dest


class Scratch:
    """A throwaway folder holding one tree."""

    def __init__(self, files):
        self.files = files

    def __enter__(self):
        self.dir = Path(tempfile.mkdtemp(prefix="lv-"))
        write_tree(self.files, self.dir)
        return self.dir

    def __exit__(self, *a):
        shutil.rmtree(self.dir, ignore_errors=True)


def py(args, cwd, stdin=None, timeout=60):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8", PYTHONPATH="")
    return subprocess.run([sys.executable, *args], cwd=str(cwd), input=stdin, capture_output=True, text=True, encoding="utf-8", env=env, timeout=timeout)


def run_tests(where, modules=None):
    """Run unittest in folder `where`. modules: list of module names, or None for everything in tests/."""
    args = ["-m", "unittest", *modules] if modules else ["-m", "unittest", "discover", "-s", "tests", "-t", "."]
    p = py(args, where)
    out = p.stderr + p.stdout
    ran = int((re.search(r"Ran (\d+) test", out) or [0, 0])[1])
    bad = sum(int(x) for x in re.findall(r"(?:failures|errors)=(\d+)", out))
    skipped = sum(int(x) for x in re.findall(r"skipped=(\d+)", out))
    names = re.findall(r"^(?:FAIL|ERROR): (\S+)", out, re.M)
    return {"ok": p.returncode == 0 and ran > 0, "ran": ran, "bad": bad, "skipped": skipped, "names": names, "out": out}


def run_review_test(files, test_path):
    """Run one of the reviewer's test files against a tree. Returns the run_tests dict."""
    test_path = Path(test_path)
    with Scratch(files) as d:
        shutil.copy(test_path, d / "evidence_under_test.py")
        return run_tests(d, ["evidence_under_test"])


def diff_lines(before, after):
    """(removed, added) lines between two texts, in order."""
    a, b = (before or "").splitlines(), (after or "").splitlines()
    removed, added = [], []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag in ("replace", "delete"):
            removed += a[i1:i2]
        if tag in ("replace", "insert"):
            added += b[j1:j2]
    return removed, added


class Change:
    """One pull request as a reviewer's script sees it."""

    def __init__(self, pr, before=None, after=None):
        self.number, self.title = pr["number"], pr["title"]
        self.ticket, self.description, self.area = pr["ticket"], pr["description"], list(pr["area"])
        self._before = base_files() if before is None else before
        self._after = apply_edits(self._before, pr_edits(pr), f"PR-{self.number}") if after is None else after
        paths = sorted(set(self._before) | set(self._after))
        self.files = [p for p in paths if self._before.get(p) != self._after.get(p)]

    def before(self, path):
        """The file on main, or None if the pull request creates it."""
        return self._before.get(path)

    def after(self, path):
        """The file after the pull request, or None if the pull request deletes it."""
        return self._after.get(path)

    def removed(self, path):
        """Lines the pull request takes out of `path`, stripped of leading and trailing spaces."""
        return [l.strip() for l in diff_lines(self.before(path), self.after(path))[0] if l.strip()]

    def added(self, path):
        """Lines the pull request puts into `path`, stripped of leading and trailing spaces."""
        return [l.strip() for l in diff_lines(self.before(path), self.after(path))[1] if l.strip()]

    def size(self):
        return sum(len(self.removed(p)) + len(self.added(p)) for p in self.files)

    def unified(self):
        out = []
        for p in self.files:
            a, b = (self.before(p) or "").splitlines(), (self.after(p) or "").splitlines()
            out += difflib.unified_diff(a, b, f"main/{p}" if self.before(p) is not None else "/dev/null", f"PR-{self.number}/{p}" if self.after(p) is not None else "/dev/null", lineterm="", n=3)
        return "\n".join(out)


def checkout(files):
    """Put a tree in the kit's own house/ and tests/ folders."""
    for name in ("house", "tests"):
        shutil.rmtree(ROOT / name, ignore_errors=True)
    for stale in ROOT.glob("requirements.txt"):
        stale.unlink()
    write_tree(files, ROOT)


def state(update=None):
    f = DATA / "state.json"
    s = json.loads(f.read_text("utf-8")) if f.exists() else {}
    if update is not None:
        s.update(update)
        DATA.mkdir(exist_ok=True)
        f.write_text(json.dumps(s, indent=1), "utf-8")
    return s


def calls():
    f = REVIEW / "calls.json"
    return {int(k): v for k, v in json.loads(f.read_text("utf-8")).items()} if f.exists() else {}


def save_calls(c):
    (REVIEW / "calls.json").write_text(json.dumps({str(k): c[k] for k in sorted(c)}, indent=1) + "\n", "utf-8")


def money(cents):
    sign = "-" if cents < 0 else ""
    return f"{sign}${abs(cents) // 100:,}.{abs(cents) % 100:02d}"


def golden_run(files, path=None):
    """Run review/golden.py against one tree. Returns (what the runner reports, error text)."""
    import json as _json
    with Scratch(files) as d:
        p = py([str(ROOT / "vault" / "golden_runner.py"), str(Path(path or REVIEW / "golden.py"))], d)
    if p.returncode:
        return None, (p.stderr.strip().splitlines() or ["golden.py did not run"])[-1]
    return _json.loads(p.stdout), ""


def golden(number, path=None):
    """Run review/golden.py on main and after each commit of a pull request. One row per commit."""
    pr = load_pr(number)
    trees = [apply_edits(base_files(), pr_edits(pr, upto), f"PR-{number}") for upto in range(len(pr["commits"]) + 1)]
    outs = []
    for files in trees:
        out, err = golden_run(files, path)
        if out is None:
            return None, err
        outs.append(out)
    rows = []
    for i, commit in enumerate(pr["commits"], 1):
        before, after = outs[i - 1], outs[i]
        diff = [k for k in range(min(len(before["out"]), len(after["out"]))) if before["out"][k] != after["out"][k]]
        worst = max(before, after, key=lambda o: o["raised"])
        rows.append({"n": i, "title": commit["title"], "lines": Change(pr, before=trees[i - 1], after=trees[i]).size(), "cases": len(after["out"]), "changed": len(diff),
                     "raised": worst["raised"], "error": worst["error"],
                     "first": (before["cases"][diff[0]], before["out"][diff[0]], after["out"][diff[0]]) if diff else None})
    return rows, ""


def night_forged():
    """The forged slots of the Sale Night that was dealt. Worked out from the callsign, never written down."""
    cs = state().get("night", {}).get("callsign")
    if not cs:
        return []
    from .night import forged_for
    return forged_for(cs)
