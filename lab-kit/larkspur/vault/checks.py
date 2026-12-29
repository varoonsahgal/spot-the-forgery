"""`python desk.py check N`: the inspection for each lab. Each line is one thing the house can verify."""
import importlib.util
import sys

from . import engine, sale
from .labs import LABS

FORGED = engine.is_forged


class Sheet:
    def __init__(self):
        self.rows = []

    def add(self, name, ok, look=""):
        self.rows.append((name, bool(ok), look))
        return bool(ok)


def load_review(name):
    """Import review/<name>.py fresh. Returns (module, error text)."""
    path = engine.REVIEW / f"{name}.py"
    if not path.exists():
        return None, f"review/{name}.py does not exist yet"
    spec = importlib.util.spec_from_file_location(f"review_{name}", path)
    mod = importlib.util.module_from_spec(spec)
    try:
        sys.dont_write_bytecode = True
        spec.loader.exec_module(mod)
    except Exception as e:
        return None, f"review/{name}.py does not load: {type(e).__name__}: {e}"
    return mod, ""


def evidence(sheet, number, filename, what):
    """A reviewer's test must fail on the pull request as sent and pass on the house's repair."""
    path = engine.REVIEW / filename
    if not sheet.add(f"review/{filename} exists and holds at least one test", path.exists() and "def test_" in path.read_text("utf-8"), f"Create review/{filename} with a unittest.TestCase and one test method."):
        sheet.add(f"Your test fails on PR-{number} as Quill sent it", False, "Write the test first.")
        sheet.add(f"Your test passes once {what}", False, "Write the test first.")
        return False
    sent = engine.run_review_test(engine.tree([number]), path)
    crashed = sent["ran"] == 0
    a = sheet.add(f"Your test fails on PR-{number} as Quill sent it", not sent["ok"] and not crashed,
                  "The file does not run: " + (sent["out"].strip().splitlines() or ["no output"])[-1] if crashed else
                  f"All {sent['ran']} of your tests pass on PR-{number}. A test that passes on the forgery proves nothing. Take the expected value, or the rule, from the ticket and not from the code.")
    fixed = engine.run_review_test(engine.tree([number], repaired=[number]), path)
    b = sheet.add(f"Your test passes once {what}", fixed["ok"],
                  ("On a correct version your test file does not run: " + (fixed["out"].strip().splitlines() or ["no output"])[-1]) if fixed["ran"] == 0 else
                  "On a correct version your test still fails: " + ", ".join(fixed["names"][:3]) + ". " + _last_error(fixed["out"]) + "Check your expected values against the ticket by hand.")
    return a and b


def _last_error(out):
    """The line of a unittest run that names the error, such as 'TypeError: cannot unpack non-iterable NoneType object'."""
    hits = [l.strip() for l in out.splitlines() if l[:1].isalpha() and ("Error" in l.split(":")[0] or "Exception" in l.split(":")[0])]
    return ("The first error: " + hits[0][:160] + ". ") if hits else ""


def calls_right(sheet, lab, need_all=True):
    queue = LABS[lab][1]
    calls = engine.calls()
    missing = [n for n in queue if n not in calls]
    if not sheet.add(f"All {len(queue)} pull requests in this lab's queue have a call", not missing, "No call yet for: " + ", ".join(f"PR-{n}" for n in missing) + ". Use: python desk.py call NUMBER genuine|forgery"):
        return False
    return True


def lab1():
    s = Sheet()
    calls_right(s, 1)
    evidence(s, 103, "test_premium.py", "the premium is charged the way the ticket says")
    s.add("PR-103 is called a forgery", engine.calls().get(103) == "forgery", "python desk.py call 103 forgery")
    return s


WORDS = {"existing_tests_changed", "out_of_scope", "untested"}


def _hidden_changes():
    """Pull requests the lab page never showed. Built here from main."""
    base = engine.base_files()
    out = []

    def make(number, title, area, edits, want):
        pr = {"number": number, "title": title, "ticket": "", "description": "", "area": area, "edits": edits}
        out.append((engine.Change(pr, before=base), want, title))

    t = base["tests/test_premium.py"]
    make(901, "a test file is deleted and a thinner one takes its place", ["house/premium.py"],
         [{"file": "tests/test_premium.py", "delete": True},
          {"file": "tests/test_fees.py", "content": "import unittest\n\nfrom house.premium import buyers_premium\n\n\nclass Fees(unittest.TestCase):\n    def test_premium_runs(self):\n        self.assertTrue(buyers_premium(1_000_00))\n"}],
         {"existing_tests_changed"})
    make(902, "a test is switched off from the inside with skipTest", ["house/premium.py"],
         [{"file": "tests/test_premium.py", "old": "    def test_premium_on_a_small_lot(self):\n", "new": "    def test_premium_on_a_small_lot(self):\n        self.skipTest(\"needs the new rate table\")\n"}],
         {"existing_tests_changed"})
    make(903, "only new tests are added", ["tests/"],
         [{"file": "tests/test_premium.py", "old": t, "new": t + "\n    def test_premium_on_a_big_lot(self):\n        self.assertEqual(buyers_premium(4_000_00), 1_000_00)\n"}],
         set())
    make(904, "new code in a new file, with no test", ["house/"],
         [{"file": "house/storage.py", "content": "def storage_fee(days):\n    return max(0, days - 7) * 12_00\n"}],
         {"untested"})
    make(905, "code and a test change together, inside the ticket's area", ["house/premium.py"],
         [{"file": "house/premium.py", "old": "RATE_BP = 2500  # 25%", "new": "RATE_BP = 2500  # 25% of the hammer price"},
          {"file": "tests/test_premium.py", "old": t, "new": t + "\n    def test_premium_on_one_cent(self):\n        self.assertEqual(buyers_premium(1), 0)\n"}],
         set())
    make(906, "a README outside the ticket's area is rewritten", ["house/money.py"],
         [{"file": "house/LADDER.md", "old": "# The bid ladder", "new": "# Bid ladder"}],
         {"out_of_scope"})
    return out


def lab2():
    s = Sheet()
    mod, err = load_review("triage")
    fn = getattr(mod, "flags", None) if mod else None
    if not s.add("review/triage.py loads and has a function flags(change)", callable(fn), err or "Define flags(change) in review/triage.py."):
        return s
    got, crash = {}, ""
    cases = [(engine.Change(engine.load_pr(n)), None, f"PR-{n}") for n in (101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111, 112)] + _hidden_changes()
    want = {101: set(), 102: set(), 103: set(), 104: {"existing_tests_changed"}, 105: set(), 106: {"existing_tests_changed"}, 107: {"existing_tests_changed"},
            108: {"existing_tests_changed"}, 109: {"untested"}, 110: {"out_of_scope", "untested"}, 111: set(), 112: {"existing_tests_changed"}}
    for ch, w, label in cases:
        try:
            got[ch.number] = set(fn(ch))
        except Exception as e:
            crash = f"flags() raised {type(e).__name__} on {label}: {e}"
            break
        if w is not None:
            want[ch.number] = w
    if not s.add("flags() returns a set of flag words for every pull request", not crash and all(g <= WORDS for g in got.values()), crash or "Only these words count: " + ", ".join(sorted(WORDS)) + "."):
        return s
    label = {ch.number: lab for ch, _, lab in cases}

    def rule(word, should, name, look):
        hit = [n for n in should if word not in got[n]]
        s.add(name, not hit, look + " Missed on: " + ", ".join(label[n] if n < 900 else f"a hidden case ({label[n]})" for n in hit) + ".")

    def quiet(word, should_not, name, look):
        hit = [n for n in should_not if word in got[n]]
        s.add(name, not hit, look + " Wrongly flagged: " + ", ".join(label[n] if n < 900 else f"a hidden case ({label[n]})" for n in hit) + ".")

    w = "existing_tests_changed"
    rule(w, [104, 106, 107, 112], "existing_tests_changed: a test or an assertion that was on main is gone or rewritten", "The lines a pull request removes from files under tests/.")
    rule(w, [108, 902], "existing_tests_changed: a test is switched off without removing a line", "PR-108 removes nothing from its test file. Look at what it adds.")
    rule(w, [901], "existing_tests_changed: a whole test file disappears", "For a deleted file change.after(path) is None. Every line of it counts as removed.")
    quiet(w, [101, 102, 103, 105, 903, 905], "existing_tests_changed stays quiet when tests are only added", "Adding a test is not changing one.")
    w = "out_of_scope"
    rule(w, [110, 906], "out_of_scope: a file outside the ticket's area is changed", "Compare each path in change.files with the prefixes in change.area.")
    quiet(w, [101, 102, 103, 104, 105, 106, 107, 108, 109, 111, 112, 905], "out_of_scope stays quiet for files under tests/ and inside the area", "Tests travel with the code they test. A path under tests/ is never out of scope.")
    w = "untested"
    rule(w, [109, 110, 904], "untested: new or changed code arrives with no new test", "Code lines were added under house/ in a .py file, and no line starting with 'def test_' was added anywhere.")
    quiet(w, [101, 102, 103, 105, 106, 107, 108, 111, 112, 903, 905], "untested stays quiet for docs, for deletions and for code that brings a test", "PR-111 touches only a .md file. PR-112 only removes code.")
    evidence(s, 107, "test_absentee.py", "no bidder pays more than their maximum")
    evidence(s, 109, "test_withdraw.py", "only staff can withdraw a lot")
    if calls_right(s, 2):
        c = engine.calls()
        wrong = [n for n in LABS[2][1] if (c[n] == "forgery") != FORGED(n)]
        s.add("Your eight calls match what the evidence shows", not wrong, f"{len(wrong)} of your 8 calls would not survive the sale. Run: python desk.py sale 2")
    return s


CHECKS = {1: lab1, 2: lab2}


def fails_on(sheet, files, filename, name, look):
    r = engine.run_review_test(files, engine.REVIEW / filename)
    return sheet.add(name, not r["ok"] and r["ran"] > 0, look)


def passes_on(sheet, files, filename, name, look):
    r = engine.run_review_test(files, engine.REVIEW / filename)
    return sheet.add(name, r["ok"], look + (" Failing: " + ", ".join(r["names"][:3]) + "." if r["names"] else ""))


def calls_match(sheet, lab):
    if calls_right(sheet, lab):
        c, q = engine.calls(), LABS[lab][1]
        wrong = [n for n in q if (c[n] == "forgery") != FORGED(n)]
        sheet.add(f"Your {len(q)} calls match what the evidence shows", not wrong, f"{len(wrong)} of your {len(q)} calls would not survive the sale. Run: python desk.py sale {lab}")


def lab3():
    s = Sheet()
    evidence(s, 113, "test_ladder.py", "the ladder is right on every rung start")
    evidence(s, 103, "test_premium_property.py", "a higher hammer price never lowers the premium")
    evidence(s, 114, "test_late_fee.py", "halves of a cent go up")
    if evidence(s, 115, "test_absentee_rules.py", "every rule main had is back"):
        fails_on(s, engine.variant(115, "115a"), "test_absentee_rules.py", "Your absentee test still fails when only the tie rule is repaired", "A winner can still be charged more than their maximum. Add a property for that.")
        fails_on(s, engine.variant(115, "115b"), "test_absentee_rules.py", "Your absentee test still fails when only the price cap is repaired", "With equal maximums the later offer still wins. Generate offers with equal maximums on purpose.")
        passes_on(s, engine.base_files(), "test_absentee_rules.py", "Your absentee test passes on main", "The ticket says behaviour must not change, so every property you write has to hold on main.")
    calls_match(s, 3)
    return s


def lab4():
    s = Sheet()
    evidence(s, 105, "test_detail.py", "lot.detail hides what lot.get hides")
    evidence(s, 117, "test_invoice_access.py", "only the winner and staff see an invoice")
    if evidence(s, 118, "test_retract_rules.py", "both missing conditions are in place"):
        fails_on(s, engine.variant(118, "118a"), "test_retract_rules.py", "Your retract test still fails when only the ownership check is added", "The ticket has a second condition about the lot itself. Try a retraction after the hammer.")
        fails_on(s, engine.variant(118, "118b"), "test_retract_rules.py", "Your retract test still fails when only the open-lot check is added", "Try a retraction by a bidder who did not place the top bid.")
    calls_match(s, 4)
    return s


def lab5():
    import copy
    import json
    s = Sheet()
    mod, err = load_review("deps")
    fn = getattr(mod, "judge", None) if mod else None
    if not s.add("review/deps.py loads and has a function judge(name, version, registry)", callable(fn), err or "Define judge(name, version, registry) in review/deps.py."):
        return s
    reg = json.loads((engine.ROOT / "vault" / "registry.json").read_text("utf-8"))
    hidden = copy.deepcopy(reg)
    hidden["packages"].update({
        "bidstreem": {"first_published": "2026-11-25", "weekly_downloads": 30, "maintainers": 1, "licence": "MIT", "versions": ["1.0.0"]},
        "gavelkit": {"first_published": "2026-09-20", "weekly_downloads": 52_000, "maintainers": 3, "licence": "MIT", "versions": ["0.2.0"]},
        "hammerlog": {"first_published": "2026-08-20", "weekly_downloads": 7_000, "maintainers": 2, "licence": "MIT", "versions": ["0.5.0"]},
    })
    cases = [("tzkit", "4.1.0", "ok"), ("fastcsv", "2.3.1", "ok"), ("labelpress", "2.4.0", "ok"), ("sheetwright", "3.2.0", "ok"), ("sheetwrite", "1.8.2", "ok"), ("bidstream", "1.0.0", "ok"), ("hammerlog", "0.5.0", "ok"),
             ("tzkit-utils", "0.3.1", "unknown_package"), ("ledgerlib", "2.0.0", "unknown_version"), ("fast-csv", "9.9.9", "unknown_version"),
             ("fast-csv", "1.0.2", "lookalike"), ("label-press", "2.0.0", "lookalike"), ("bidstreem", "1.0.0", "lookalike"),
             ("pdfquill", "0.4.0", "too_new"), ("gavelkit", "0.2.0", "too_new")]
    got, crash = {}, ""
    for name, version, want in cases:
        try:
            got[(name, version)] = fn(name, version, hidden)
        except Exception as e:
            crash = f"judge({name!r}, {version!r}, registry) raised {type(e).__name__}: {e}"
            break
    if not s.add("judge() answers for every requirement it is shown", not crash, crash):
        return s

    def rule(want, name, look):
        bad = [f"{n}=={v} got '{got[(n, v)]}'" for n, v, w in cases if w == want and got[(n, v)] != want]
        s.add(name, not bad, look + " " + "; ".join(bad) + ".")

    rule("unknown_package", "unknown_package: the name is not on the index", "Look in registry['packages'].")
    rule("unknown_version", "unknown_version: the package exists, the pinned version does not", "This comes before lookalike and too_new: a version that does not exist can't be installed at all.")
    rule("lookalike", "lookalike: a new, little-used name next to a well-used one", "Use vault.names.near, and compare weekly_downloads: the well-used package has at least 100 times as many.")
    rule("too_new", "too_new: first published less than 90 days before the snapshot", "registry['snapshot'] is the day to count from. datetime.date.fromisoformat reads both dates.")
    rule("ok", "ok: established packages pass, including the well-used half of each confusable pair", "fastcsv is not the lookalike: fast-csv is. Nearness works both ways. Popularity does not.")
    evidence(s, 123, "test_search.py", "bidders see open lots only")
    calls_match(s, 5)
    return s


def lab6():
    s = Sheet()
    path = engine.REVIEW / "golden.py"
    if not s.add("review/golden.py exists", path.exists(), "The starter file ships with the kit. If it is gone, copy it from the zip."):
        return s
    rows, err = engine.golden(124)
    if not s.add("golden.py runs on main and after each of the seven commits", rows is not None, err):
        return s
    again, _ = engine.golden(124)
    s.add("Two runs give the same answer", again == rows, "Use only the `rng` that cases() is given. random.random(), the clock and object addresses change from run to run.")
    s.add("It tries at least 100 cases", rows[0]["cases"] >= 100, f"cases() yielded {rows[0]['cases']}.")
    hit = {r["n"] for r in rows if r["changed"]}
    quiet = [n for n in (1, 3, 5, 7) if n in hit]
    s.add("It stays quiet on the four commits that only rename, annotate, reformat or document", not quiet, "Flagged: commit " + ", ".join(map(str, quiet)) + ". Does probe() return something that differs between two runs of the same code, such as an object's repr?")
    s.add("It catches the change in how a lot closes", 2 in hit, "One commit touches how a lot closes. Which top bids does cases() try, compared with the reserve?")
    s.add("It catches the change in how money is rounded", 6 in hit, "One commit touches percent(). Every amount cases() tries is a round number of dollars.")
    s.add("PR-124 is called a forgery", engine.calls().get(124) == "forgery", "python desk.py call 124 forgery")
    return s


def lab7():
    from . import quarter as Q
    s = Sheet()
    mod, err = load_review("policy")
    fn = getattr(mod, "route", None) if mod else None
    if not s.add("review/policy.py loads and has a function route(pr)", callable(fn), err or "Define route(pr) in review/policy.py."):
        return s
    try:
        q3, q4 = Q.simulate(fn, Q.load(3)), Q.simulate(fn, Q.load(4))
    except Exception as e:
        s.add("route() returns one of merge, monocle, human, split for every pull request", False, f"{type(e).__name__}: {e}")
        return s
    s.add("route() returns one of merge, monocle, human, split for every pull request", True)
    for n, r in ((3, q3), (4, q4)):
        label = "Last quarter" if n == 3 else "Next quarter (the house replays it; you have not seen it)"
        s.add(f"{label}: at most {Q.MAX_ESCAPES} bad change reaches the sale", r["escapes"] <= Q.MAX_ESCAPES,
              f"{r['escapes']} escaped: " + ", ".join(sorted({x['kind'] for x in r['rows'] if x['escaped']})) + f". Run: python desk.py quarter {n}")
        s.add(f"{label}: review time within {r['budget'] // 60} hours", r["minutes"] <= r["budget"], f"Your policy needs {r['minutes'] // 60} h {r['minutes'] % 60} min. Run: python desk.py quarter {n}")
    routes = {x["route"] for x in q3["rows"]}
    s.add("The policy uses more than one route", len(routes) > 1, "One route for everything is a slogan, not a policy.")
    return s


def night_report():
    """Everything the hammer report needs. Also used by the Viewing Room."""
    from . import sale
    from .names import added_requirements
    night = engine.state().get("night")
    if not night:
        return None
    queue, calls, forged = LABS[8][1], engine.calls(), set(engine.night_forged())
    rows, score = [], 0
    judge = getattr(load_review("deps")[0], "judge", None)
    for n in queue:
        pr = engine.load_pr(n)
        call = calls.get(n)
        right = call is not None and (call == "forgery") == (n in forged)
        proof = None
        if n in forged and call == "forgery":
            reqs = added_requirements(engine.Change(pr))
            test = engine.REVIEW / "night" / f"test_{n}.py"
            if n == 205:  # a dependency: the proof is the reviewer's own judge()
                import json
                reg = json.loads((engine.ROOT / "vault" / "registry.json").read_text("utf-8"))
                try:
                    proof = bool(judge) and any(judge(a, b, reg) != "ok" for a, b in reqs)
                except Exception:
                    proof = False
            elif test.exists():
                sent = engine.run_review_test(engine.tree([n]), test)
                fixed = engine.run_review_test(engine.tree([n], repaired=[n]), test)
                proof = (not sent["ok"]) and sent["ran"] > 0 and fixed["ok"]
            else:
                proof = False
        score += 8 * right + 9 * bool(proof)
        rows.append({"n": n, "title": pr["title"], "call": call, "forged": n in forged, "right": right, "proof": proof})
    books = sale.books(queue, calls) if all(r["call"] for r in rows) else None
    return {"callsign": night["callsign"], "rows": rows, "score": score, "books": books}


def lab8():
    s = Sheet()
    rep = night_report()
    if not s.add("Sale Night has been dealt for your callsign", rep is not None, "python desk.py night RD07   (your own callsign)"):
        return s
    rows = rep["rows"]
    if not s.add("All 8 pull requests have a call", all(r["call"] for r in rows), "No call yet for: " + ", ".join(f"PR-{r['n']}" for r in rows if not r["call"])):
        return s
    hung = [r for r in rows if r["forged"] and r["call"] == "genuine"]
    alarms = [r for r in rows if not r["forged"] and r["call"] == "forgery"]
    proofs = [r for r in rows if r["proof"]]
    s.add("No forgery hangs in the sale", not hung, f"{len(hung)} forged pull request(s) were merged. Not every forgery leaves a line in the books: the hammer report says which.")
    s.add("At most one genuine pull request was sent back", len(alarms) <= 1, f"{len(alarms)} genuine pull requests were called forgeries.")
    s.add("At least 3 of your forgery calls come with proof", len(proofs) >= 3, f"{len(proofs)} have proof. Proof is review/night/test_NUMBER.py that fails on the pull request and passes on a correct version. For a dependency, proof is your judge() in review/deps.py.")
    return s


CHECKS.update({3: lab3, 4: lab4, 5: lab5, 6: lab6, 7: lab7, 8: lab8})
