#!/usr/bin/env python3
"""Course site integrity check. Usage: python3 tools/check.py [served_dir]
Checks: HTML tag balance, broken local links/images, step-minute chips summing to the lab timer,
banned words (AI slop) and banned names (from ~/.claude/courseware/banned-names.txt)."""
import os, re, sys, html.parser
ROOT = sys.argv[1] if len(sys.argv) > 1 else "docs"
SLOP = ["yes, really", "here's the thing", "let's dive", "let's ", "simply ", "seamless", "robust", "powerful", "delve", "in today's", "game-changer", "supercharge", "unlock the power"]
VOID = {"area","base","br","col","embed","hr","img","input","link","meta","source","track","wbr"}
errors = []
names = []
p = os.path.expanduser("~/.claude/courseware/banned-names.txt")
if os.path.exists(p):
    names = [l.strip().lower() for l in open(p) if l.strip() and not l.startswith("#")]

class Bal(html.parser.HTMLParser):
    def __init__(s): super().__init__(); s.stack=[]; s.bad=[]
    def handle_starttag(s,t,a):
        if t not in VOID: s.stack.append((t,s.getpos()[0]))
    def handle_endtag(s,t):
        if t in VOID: return
        if s.stack and s.stack[-1][0]==t: s.stack.pop(); return
        for i in range(len(s.stack)-1,-1,-1):
            if s.stack[i][0]==t: s.bad.append(f"unclosed {s.stack[i+1:]} before </{t}> line {s.getpos()[0]}"); del s.stack[i:]; return
        s.bad.append(f"stray </{t}> line {s.getpos()[0]}")

for dp, _, fs in os.walk(ROOT):
    for f in fs:
        path = os.path.join(dp, f)
        if f.endswith((".html", ".md", ".js", ".css", ".txt", ".json", ".svg")):
            txt = open(path, encoding="utf-8", errors="ignore").read(); low = txt.lower()
            for n in ([] if f.endswith(".css") else names):
                if re.search(r"(?<![a-z0-9])" + re.escape(n) + r"(?![a-z0-9])", low): errors.append(f"{path}: BANNED NAME '{n}'")
            for w in SLOP:
                if w in low and f.endswith((".html", ".md")): errors.append(f"{path}: slop '{w.strip()}'")
        if f.endswith(".html"):
            b = Bal(); b.feed(txt)
            for x in b.bad: errors.append(f"{path}: {x}")
            if b.stack: errors.append(f"{path}: unclosed at EOF {b.stack[-3:]}")
            for m in re.finditer(r'(?:href|src)="([^"#?][^"]*)"', txt):
                u = m.group(1)
                if u.startswith(("http", "mailto:", "data:", "javascript:")): continue
                t = os.path.normpath(os.path.join(dp if not u.startswith("/") else ROOT, u.split("?")[0].split("#")[0].lstrip("/")))
                if not os.path.exists(t): errors.append(f"{path}: missing target {u}")
            timer = re.search(r'data-lab-minutes="(\d+)"', txt)
            chips = [int(x) for x in re.findall(r'data-step-minutes="(\d+)"', txt)]
            if timer and chips and sum(chips) != int(timer.group(1)):
                errors.append(f"{path}: step chips sum {sum(chips)} != lab timer {timer.group(1)}")
# Lab structure: every built lab needs a story, overview, quick checks (one per Part), quiz, two challenges, takeaways
for f in sorted(os.listdir(ROOT)):
    if re.match(r"lab\d\d\.html$", f):
        t = open(os.path.join(ROOT, f), encoding="utf-8").read()
        parts = len(re.findall(r'<h2 id="part-', t))
        need = {"story": 'class="story"', "overview": 'callout overview', "quiz": 'class="quiz"', "takeaways": 'callout takeaways', "challenge A": 'Challenge A', "challenge B": 'Challenge B'}
        for k, v in need.items():
            if v not in t: errors.append(f"{f}: missing {k}")
        qc = t.count('class="qc-wrap"')
        if qc < parts: errors.append(f"{f}: {qc} quick checks for {parts} Parts")
        for w in ('gravity grove','tokenbooth','park.py','control room','ride running','fireworks night'):
            if w in t.lower(): errors.append(f"{f}: leftover '{w}'")
        if len(re.findall(r'class="see"',t)) < len(re.findall(r'class="mins"',t)) - 2: errors.append(f"{f}: steps without a You should see")
for e in errors: print(e)
print(f"{len(errors)} issue(s)")
sys.exit(1 if errors else 0)
