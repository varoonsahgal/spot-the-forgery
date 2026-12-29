"""Draws docs/images/card.png, the picture people see when they share a link. Needs Chrome.   python3 tools/card.py"""
import re, subprocess, tempfile
from pathlib import Path
R = Path(__file__).resolve().parent.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
svg = (R / "pages/hero.svg").read_text("utf-8")
svg = re.sub(r'<a href="[^"]+" class="fr"[^>]*>', '<g class="fr">', svg).replace("</a>", "</g>")
html = f"""<!doctype html><meta charset="utf-8"><link rel=stylesheet href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,500..800;1,9..144,600&family=Inter:wght@400;500&display=swap">
<style>.gallery{{width:560px;height:auto;display:block;overflow:visible}}.gallery svg.pic{{overflow:hidden}}</style>
<body style="margin:0;width:1200px;height:630px;overflow:hidden;background:radial-gradient(circle at 84% 0,#2A5547,transparent 60%),#12241E;color:#fff;font-family:'Fraunces',Georgia,serif;display:grid;grid-template-columns:1fr 580px;align-items:center;border-top:10px solid #D8B25C;box-sizing:border-box">
<div style="padding-left:70px"><div style="font-size:54px;font-weight:600;line-height:1">Spot the</div><div style="font-size:124px;font-weight:800;font-style:italic;line-height:1;letter-spacing:-.02em;background:linear-gradient(92deg,#F5DC94,#D8B25C 40%,#D4566A);-webkit-background-clip:text;background-clip:text;color:transparent;padding:0 .1em .08em 0">Forgery</div>
<p style="font:400 30px/1.35 Inter,sans-serif;color:#CBD6CC;margin:22px 0 0">Reviewing AI-written code.<br>Two days, eight labs,<br>one very tidy agent.</p></div>{svg}</body>"""
f = Path(tempfile.mkdtemp()) / "card.html"; f.write_text(html, "utf-8")
subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=1200,630", "--virtual-time-budget=6000", f"--screenshot={R / 'docs/images/card.png'}", f.as_uri()], capture_output=True)
print("card", (R / "docs/images/card.png").stat().st_size)
