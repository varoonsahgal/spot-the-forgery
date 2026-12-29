"""Keep the instructor guide and answer keys on the site without putting them in the public repo.

instructor-src/*.md (git-ignored) is built to docs/instructor-<slug>-<name>.html: unlisted, noindex, never linked.
The repo only holds an encrypted copy, tools/instructor.enc (the slug is inside it too).

    python3 tools/solutions.py seal     # instructor-src/ -> tools/instructor.enc
    python3 tools/solutions.py unseal   # tools/instructor.enc -> instructor-src/   (CI does this with the SOLUTIONS_KEY secret)
    python3 tools/solutions.py url      # print the guide's address

Key: $SOLUTIONS_KEY or ~/.config/spot-the-forgery/solutions-key. Needs the openssl CLI.
"""
from __future__ import annotations
import json, os, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "instructor-src"
SEALED = ROOT / "tools" / "instructor.enc"
KEY_FILE = Path.home() / ".config" / "spot-the-forgery" / "solutions-key"
SITE = os.environ.get("COURSE_SITE", "")  # the published address, once there is one
CIPHER = ["-aes-256-cbc", "-pbkdf2", "-iter", "200000", "-md", "sha256", "-a", "-pass", "env:SOLUTIONS_KEY"]


def key() -> str | None:
    if os.environ.get("SOLUTIONS_KEY"):
        return os.environ["SOLUTIONS_KEY"].strip()
    return KEY_FILE.read_text().strip() if KEY_FILE.exists() else None


def openssl(extra: list[str], data: bytes, k: str) -> bytes:
    r = subprocess.run(["openssl", "enc", *extra, *CIPHER], input=data, capture_output=True, env={**os.environ, "SOLUTIONS_KEY": k})
    if r.returncode:
        sys.exit("openssl failed: wrong key or damaged tools/instructor.enc")
    return r.stdout


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else "url"
    k = key()
    if cmd == "seal":
        if not k: sys.exit("no key")
        files = {p.name: p.read_text() for p in sorted(SRC.iterdir()) if p.is_file() and p.suffix in (".md", "") and not p.name.startswith((".", "_"))}  # _drafts stay local, never sealed
        SEALED.write_bytes(openssl(["-salt"], json.dumps(files).encode(), k))
        print(f"sealed {len(files)} files -> {SEALED.relative_to(ROOT)}")
    elif cmd == "unseal":
        if not k or not SEALED.exists():
            print("unseal skipped (no key or no sealed file): site builds without instructor pages"); return
        SRC.mkdir(exist_ok=True)
        for name, text in json.loads(openssl(["-d"], SEALED.read_bytes(), k)).items():
            (SRC / name).write_text(text)
        print(f"unsealed into {SRC.relative_to(ROOT)}/")
    elif cmd == "url":
        slug = (SRC / "SLUG").read_text().strip() if (SRC / "SLUG").exists() else "?"
        print(f"{SITE}/instructor-{slug}-guide.html")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
