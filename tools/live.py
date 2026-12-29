"""Is every published file live and the same size as the local one?   python3 tools/live.py"""
import subprocess, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path(__file__).resolve().parent.parent; U = "https://varoonsahgal.github.io/spot-the-forgery/"
files = [f[5:] for f in subprocess.run(["git", "ls-files", "docs"], cwd=R, capture_output=True, text=True).stdout.split() if not f.endswith(".nojekyll")]
def one(f):
    try:
        n = len(urllib.request.urlopen(U + f + "?live=1", timeout=30).read())
    except Exception as e:
        return f"  {f}: {e}"
    want = (R / "docs" / f).stat().st_size
    return None if n == want else f"  {f}: live {n}, local {want}"
with ThreadPoolExecutor(12) as ex: bad = [x for x in ex.map(one, files) if x]
print("\n".join(bad) or "all the same", f"\n{len(files)} files checked, {len(bad)} different")
