"""Dev tool: real Viewing Room screenshots for every lab (docs/images/shots). Needs the private solutions/ folder and Chrome.
   python3 tools/capture.py [lab numbers]"""
import json, shutil, subprocess, sys, tempfile, time
from pathlib import Path
from PIL import Image

R = Path(__file__).resolve().parent.parent; K = R / "lab-kit/larkspur"; S = R / "solutions"; SH = R / "docs/images/shots"; SH.mkdir(parents=True, exist_ok=True)
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
B = Path(tempfile.mkdtemp()); sys.path.insert(0, str(K)); sys.dont_write_bytecode = True
from vault.labs import LABS  # noqa: E402


def ignore(folder, names):
    top = Path(folder) == K
    return [n for n in names if n == "__pycache__" or (top and n in ("data", "house", "tests")) or (Path(folder).name == "review" and n in ("calls.json", "night"))]


class Kit:
    def __init__(s, tag, upto, port):
        s.d = B / tag; shutil.copytree(K, s.d, ignore=ignore); (s.d / "data").mkdir(exist_ok=True); shutil.copy(K / "data/class.key", s.d / "data/class.key"); s.port = port
        for i in range(1, upto + 1): s.fix(i); s.desk("check", i)

    def fix(s, n):
        for f in (S / f"lab{n:02d}").rglob("*"):
            if not f.is_file(): continue
            t = s.d / f.relative_to(S / f"lab{n:02d}"); t.parent.mkdir(parents=True, exist_ok=True)
            if f.name == "calls.json" and t.exists(): t.write_text(json.dumps({**json.loads(t.read_text()), **json.loads(f.read_text())}))
            else: shutil.copy(f, t)

    def desk(s, *a):
        return subprocess.run([sys.executable, "desk.py", *map(str, a)], cwd=s.d, capture_output=True, text=True).stdout

    def call(s, numbers, what="genuine"):
        for n in numbers: s.desk("call", n, what)

    def shot(s, name, query, w=1360, h=1000, wait=9000):
        srv = subprocess.Popen([sys.executable, "desk.py", "start", "--no-browser", str(s.port)], cwd=s.d, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1.2)
        try:
            f = B / f"{name}.png"
            subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size={w},{h}", "--force-device-scale-factor=2", f"--virtual-time-budget={wait}",
                            f"--screenshot={f}", f"http://127.0.0.1:{s.port}/?{query}&still"], capture_output=True, timeout=120)
            im = Image.open(f).convert("RGB")
            px, bg, y = im.load(), im.getpixel((im.width - 5, im.height - 5)), im.height - 1
            while y > 200 and all(px[x, y] == bg for x in range(0, im.width, 16)): y -= 1
            im = im.crop((0, 0, im.width, min(im.height, y + 50)))
            im = im.resize((1440, round(im.height * 1440 / im.width)), Image.LANCZOS)
            im.save(SH / f"{name}.webp", quality=84)
            print("shot", name, im.size, (SH / f"{name}.webp").stat().st_size // 1024, "KB")
        finally:
            srv.terminate(); srv.wait()


KEY = {2: 107, 3: 115, 4: 118, 5: 121, 6: 124}


def lab(n):
    port = 8500 + n
    if n == 1:
        k = Kit("l1", 0, port); k.shot("lab01-queue", "lab=1&pr=103", h=1080)
        k.call(LABS[1][1]); k.shot("lab01-before", "lab=1&sale", h=1180)
        shutil.copy(S / "lab01/review/test_premium.py", k.d / "review/test_premium.py"); k.call([103], "forgery"); k.shot("lab01-books", "lab=1&sale&check", h=1500)
    elif n in KEY:
        k = Kit(f"l{n}", n - 1, port); k.shot(f"lab{n:02d}-pr", f"lab={n}&pr={KEY[n]}", h=1250)
        k.call(LABS[n][1]); k.shot(f"lab{n:02d}-before", f"lab={n}&sale", h=1250)
        k.fix(n); k.shot(f"lab{n:02d}-after", f"lab={n}&sale&check", h=1700, wait=40000)
    # Lab 8 has no screenshots on purpose: any shot of a dealt wall shows one callsign's forgeries.

if __name__ == "__main__":
    for n in [int(a) for a in sys.argv[1:]] or [1, 2, 3, 4, 5, 6]:
        lab(n)
