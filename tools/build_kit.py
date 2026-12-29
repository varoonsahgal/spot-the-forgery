"""Dev tool: lock the catch-up packs (needs the private solutions/ folder) and zip the kit for download."""
import hashlib, json, sys, zipfile
from pathlib import Path
R = Path(__file__).resolve().parent.parent; K = R / "lab-kit/larkspur"; S = R / "solutions"
sys.path.insert(0, str(K)); sys.dont_write_bytecode = True
from vault.catchup import lock, unlock
if S.exists():
    (K / "vault/packs").mkdir(exist_ok=True); files = {}
    codes = json.loads((S / "codes.json").read_text())
    for n in range(1, 8):
        d = S / f"lab{n:02d}"
        for f in sorted(d.rglob("*")):
            if not f.is_file() or f.name == ".DS_Store": continue
            rel = str(f.relative_to(d)).replace("\\", "/")
            if rel == "review/calls.json": files[rel] = json.dumps({**json.loads(files.get(rel, "{}")), **json.loads(f.read_text())})
            else: files[rel] = f.read_text("utf-8")
        word = codes[str(n + 1)]; salt = hashlib.sha256((f"larkspur-pack{n}" + json.dumps(files, sort_keys=True)).encode()).digest()[:16]
        blob = lock(files, word, salt); assert unlock(blob, word) == files and unlock(blob, "NOPE") is None
        (K / f"vault/packs/before-lab-{n+1:02d}.txt").write_text(blob)
z = R / "docs/downloads/larkspur.zip"; z.parent.mkdir(parents=True, exist_ok=True)
def skip(rel):
    p = rel.parts[1:]
    return (p[0] in ("data", "house", "tests", "requirements.txt") or "__pycache__" in p or rel.suffix in (".mine", ".pyc") or rel.name == ".DS_Store"
            or p[:2] == ("review", "calls.json") or p[:2] == ("review", "night") or (p[0] == "queue" and rel.name.startswith("PR-2")))
with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as out:
    for f in sorted(K.rglob("*")):
        rel = f.relative_to(K.parent)
        if f.is_file() and not skip(rel): out.write(f, rel)
print(z.stat().st_size // 1024, "KB,", len(zipfile.ZipFile(z).namelist()), "files")
