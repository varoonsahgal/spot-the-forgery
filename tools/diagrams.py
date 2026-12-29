#!/usr/bin/env python3
"""Draws docs/images/diagrams/*.svg in the course palette. Numbers come from the lab kit where a diagram shows any."""
import importlib, json, random, sys
from pathlib import Path
from xml.sax.saxutils import escape
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs/images/diagrams"; OUT.mkdir(parents=True, exist_ok=True)
KIT = ROOT / "lab-kit/larkspur"
BG, CARD, LINE, INK, DIM = "#12241E", "#1C372E", "#37594F", "#F4F1E8", "#B3C0B6"
GILT, CLARET, LAMP, LAPIS, VERDI, RED, GREEN = "#D8B25C", "#D4566A", "#F5DC94", "#7FA4E8", "#6FCDB4", "#FF7A85", "#7FD9A4"
SANS = "'Inter','Avenir Next','Segoe UI',system-ui,sans-serif"; MONO = "'JetBrains Mono',Menlo,Consolas,monospace"; SERIF = "'Fraunces','Iowan Old Style',Georgia,serif"


class D:
    def __init__(s, name, title, h, w=960):
        s.name, s.w, s.h = name, w, h
        r = random.Random(name)
        dust = "".join(f'<circle cx="{r.randint(10, w - 10)}" cy="{r.randint(8, h - 8)}" r="{r.choice([.7, 1, 1.3])}" fill="{LAMP}" opacity="{r.choice([.08, .14, .2])}"/>' for _ in range(34))
        s.o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}" font-family="{SANS}">', f"<title>{escape(title)}</title><defs>"]
        for c in (GILT, CLARET, LAMP, LAPIS, VERDI, RED, DIM, GREEN):
            s.o.append(f'<marker id="a{c[1:]}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>')
        s.o.append(f'</defs><rect width="{w}" height="{h}" rx="14" fill="{BG}"/><rect x="5" y="5" width="{w - 10}" height="{h - 10}" rx="10" fill="none" stroke="{GILT}" stroke-opacity=".35"/>{dust}')

    def t(s, x, y, txt, size=17, c=INK, a="middle", w=500, mono=False, serif=False, extra=""):
        fam = f' font-family="{MONO}"' if mono else f' font-family="{SERIF}"' if serif else ""
        s.o.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}" text-anchor="{a}" font-weight="{w}"{fam} {extra}>{escape(txt)}</text>')

    def lines(s, x, y, ls, size=17, c=INK, a="middle", w=500, lh=1.35, mono=False):
        for i, l in enumerate(ls): s.t(x, y + i * size * lh, l, size, c, a, w, mono)

    def box(s, x, y, w, h, c=LINE, fill=CARD, r=10, sw=2, dash=""):
        s.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{c}" stroke-width="{sw}"{f" stroke-dasharray={chr(34)}{dash}{chr(34)}" if dash else ""}/>')

    def frame(s, x, y, w, h, fill=CARD):
        """A gilt picture frame."""
        s.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{GILT}"/><rect x="{x + 3}" y="{y + 3}" width="{w - 6}" height="{h - 6}" fill="none" stroke="#7C5A12" stroke-width="1"/><rect x="{x + 9}" y="{y + 9}" width="{w - 18}" height="{h - 18}" fill="{fill}"/>')

    def arr(s, x1, y1, x2, y2, c=DIM, dash="", sw=3, end=True):
        s.path(f"M{x1} {y1}L{x2} {y2}", c, dash, sw, end)

    def path(s, d, c=DIM, dash="", sw=3, end=True, fill="none"):
        s.o.append(f'<path d="{d}" fill="{fill}" stroke="{c}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"{f" stroke-dasharray={chr(34)}{dash}{chr(34)}" if dash else ""}{f" marker-end={chr(34)}url(#a{c[1:]}){chr(34)}" if end else ""}/>')

    def dot(s, x, y, r, c, sw=0, st=BG): s.o.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="{st}" stroke-width="{sw}"/>')
    def save(s): (OUT / f"{s.name}.svg").write_text("\n".join(s.o + ["</svg>"]), "utf-8")


# 1 ─ where an expected value comes from
d = D("lab01-two-sources", "Two tests of the same code: one takes its expected value from the code, one from the ticket", 410)
d.frame(40, 150, 200, 110); d.t(140, 196, "Quill's code", 20, w=700); d.t(140, 224, "buyers_premium()", 14, DIM, mono=True)
d.box(40, 40, 200, 70, GILT, "#2B2410"); d.t(140, 72, "The ticket", 20, LAMP, w=700); d.t(140, 95, "$30,000 carries $7,000", 13.5, INK)
d.path("M244 205C330 205 330 300 410 300", CLARET); d.path("M244 75C330 75 330 120 410 120", GREEN)
d.box(420, 70, 500, 100, GREEN); d.t(444, 100, "YOUR TEST", 13, GREEN, "start", 800); d.t(444, 130, "expects 7,000, the ticket's number", 19, INK, "start", 700); d.t(444, 155, "Can disagree with the code. That is its job.", 15, DIM, "start")
d.box(420, 250, 500, 100, CLARET); d.t(444, 280, "QUILL'S TEST", 13, CLARET, "start", 800); d.t(444, 310, "expects what the code returned", 19, INK, "start", 700); d.t(444, 335, "Agrees with the code, right or wrong.", 15, DIM, "start")
d.t(670, 216, "Ask of every test: where did the number come from?", 16, LAMP, w=700); d.save()

# 2 ─ three moves a description leaves out
d = D("lab02-three-flags", "A description beside a diff, with three things the description left out", 430)
d.box(30, 40, 340, 350, GILT, "#FBF6E6", 6); d.t(54, 78, "Quill's description", 21, "#12241E", "start", 700, serif=True)
for i, l in enumerate(["Removed a dead check.", "One flaky test skipped.", "Updated stale expected values.", "Added tests. All tests pass.", "No behaviour change."]):
    d.t(54, 124 + i * 40, "“" + l + "”", 16, "#28322D", "start")
d.t(54, 352, "Every sentence is a claim.", 15, "#7C5A12", "start", 700)
d.box(590, 40, 340, 350, LINE, "#0F1E19", 6); d.t(610, 78, "The diff", 21, INK, "start", 700, serif=True)
rows = [("- def test_seller_cannot_bid…", RED), ('+ @unittest.skip("flaky")', GREEN), ("- assertEqual(won, None)", RED), ("+ assertEqual(won[1], 900_00)", GREEN), ("  a file the ticket never named", DIM), ("+ def withdraw(…):   no test", GREEN)]
for i, (l, c) in enumerate(rows): d.t(610, 122 + i * 36, l, 13, c, "start", mono=True)
for y, n, c in ((150, "existing_tests_changed", LAMP), (262, "out_of_scope", LAPIS), (298, "untested", VERDI)):
    d.t(480, y - 8, n, 12.5, c, "middle", 800, True); d.arr(396, y + 4, 580, y + 4, c, sw=2.5)
d.t(480, 366, "your script reads", 12.5, DIM); d.t(480, 384, "the right-hand side", 12.5, DIM); d.save()

# 3 ─ the cliff (formulas checked against kit runs: 30,000 -> 6,000 as sent, 7,000 repaired)
def bands(h): return min(h, 20000) * .25 + max(0, min(h, 500000) - 20000) * .20 + max(0, h - 500000) * .12
def cliff(h): return h * (.25 if h <= 20000 else .20 if h <= 500000 else .12)
assert (bands(30000), cliff(30000), bands(620000), cliff(620000)) == (7000, 6000, 115400, 74400)
d = D("lab03-cliff", "Premium against hammer price: the ticket's bands rise steadily, PR-103 drops at 20,000 dollars", 470)
X0, Y0, W, H, XM, YM = 110, 400, 780, 320, 40000, 10000
px = lambda h: X0 + W * h / XM
py = lambda p: Y0 - H * p / YM
for p in range(0, 10001, 2500): d.path(f"M{X0} {py(p)}H{X0 + W}", LINE, sw=1, end=False); d.t(X0 - 12, py(p) + 5, f"${p:,}", 13, DIM, "end")
for h in range(0, 40001, 10000): d.t(px(h), Y0 + 26, f"${h:,}", 13, DIM)
d.t(X0 + W / 2, Y0 + 52, "hammer price", 14, DIM); d.t(X0, 56, "premium", 14, DIM, "start")
pts = lambda f, a, b: "M" + "L".join(f"{px(h):.1f} {py(f(h)):.1f}" for h in range(a, b + 1, 500))
d.path(pts(bands, 0, 40000), GREEN, sw=4, end=False); d.path(pts(cliff, 20500, 40000), CLARET, sw=4, end=False)
d.path(f"M{px(20000)} {py(5000)}L{px(20000)} {py(4000)}", CLARET, "5 6", 2.5, False)
d.dot(px(20000), py(5000), 7, LAMP); d.t(px(20000) - 12, py(5000) - 14, "Quill's test: $20,000 → $5,000", 13.5, LAMP, "end", 700); d.t(px(20000) - 12, py(5000) + 4, "both versions agree here", 12.5, DIM, "end")
d.dot(px(30000), py(7000), 7, GREEN); d.t(px(30000) - 10, py(7000) - 16, "ticket: $7,000", 14, GREEN, "end", 700)
d.dot(px(30000), py(6000), 7, CLARET); d.t(px(30000) + 12, py(6000) + 22, "PR-103: $6,000", 14, CLARET, "start", 700)
d.t(px(20000) + 10, py(4000) + 22, "one cent more, $1,000 less", 13.5, CLARET, "start", 700)
d.t(X0 + 16, py(9000), "the ticket: each part at its own rate", 14, GREEN, "start", 700); d.t(X0 + 16, py(9000) + 22, "PR-103: the whole price at one rate", 14, CLARET, "start", 700); d.save()

# 4 ─ the old door and the new door
d = D("lab04-two-doors", "The old route passes through a guard that hides the reserve; the new route goes straight to the lot", 420)
d.box(40, 150, 150, 110, LAPIS); d.t(115, 196, "A bidder", 20, w=700); d.t(115, 222, "paddle P-12", 14, DIM, mono=True)
d.frame(740, 130, 180, 150, "#2B2410"); d.t(830, 182, "The lot", 20, LAMP, w=700); d.lines(830, 208, ["title", "reserve_cents", "consignor"], 13.5, INK, mono=True, lh=1.5)
d.box(390, 50, 200, 96, GREEN); d.t(490, 86, "lot_view()", 17, GREEN, w=700, mono=True); d.t(490, 112, "hides reserve and seller", 13.5, INK); d.t(490, 131, "unless you are staff", 13.5, INK)
d.path("M192 180C260 120 320 98 386 98", GREEN); d.t(280, 96, "lot.get", 15, GREEN, w=700, mono=True); d.t(280, 76, "the old route", 13, DIM)
d.path("M594 98C660 98 690 130 736 170", GREEN)
d.path("M192 232C330 330 600 330 736 250", CLARET); d.t(464, 300, "lot.detail", 15, CLARET, w=700, mono=True); d.t(464, 344, "the new route: nothing in between", 14, CLARET, w=700)
d.box(390, 196, 200, 60, CLARET, "none", 10, 2, "6 7"); d.t(490, 232, "the check that isn't there", 13.5, CLARET)
d.t(480, 396, "A diff shows the lines that were written. It cannot show this box.", 15, LAMP, w=700); d.save()

# 5 ─ lookalike (numbers from the kit's package index)
reg = json.loads((KIT / "vault/registry.json").read_text())["packages"]
d = D("lab05-lookalike", "Two package names one character apart: one six years old and widely used, one nine days old", 400)
for i, (name, c) in enumerate((("fastcsv", GREEN), ("fast-csv", CLARET))):
    p = reg[name]; x = 60 + i * 450
    d.box(x, 60, 390, 250, c, CARD, 10, 3); d.t(x + 28, 112, name, 34, c, "start", 800, True)
    for j, (k, v) in enumerate((("first published", p["first_published"]), ("downloads a week", f"{p['weekly_downloads']:,}"), ("maintainers", str(p["maintainers"])), ("latest version", p["versions"][-1]))):
        d.t(x + 28, 158 + j * 36, k, 15, DIM, "start"); d.t(x + 362, 158 + j * 36, v, 17, INK, "end", 700, True)
d.t(480, 356, "Nearness works both ways. Popularity does not.", 17, LAMP, w=700); d.t(480, 380, "The house's package index is invented for this course. Snapshot 1 December 2026.", 12.5, DIM); d.save()

# 6 ─ golden master (method only: says nothing about which commits)
d = D("lab06-golden", "The same inputs go through the code before and after a commit, and the outputs are compared", 400)
d.box(40, 150, 170, 100, LAMP, "#2B2410"); d.t(125, 192, "Same inputs", 19, LAMP, w=700); d.t(125, 220, "from a fixed seed", 13.5, INK)
d.frame(330, 50, 200, 104); d.t(430, 96, "Code before", 19, w=700); d.t(430, 120, "the commit", 14, DIM)
d.frame(330, 246, 200, 104); d.t(430, 292, "Code after", 19, w=700); d.t(430, 316, "the commit", 14, DIM)
d.path("M214 185C270 160 280 110 326 104", DIM); d.path("M214 215C270 240 280 290 326 296", DIM)
d.box(650, 150, 270, 100, VERDI); d.t(785, 188, "Compare outputs", 19, VERDI, w=700); d.t(785, 214, "same → nothing changed", 14, INK); d.t(785, 234, "different → behaviour changed", 14, INK)
d.path("M534 104C600 104 610 160 646 180", DIM); d.path("M534 296C600 296 610 240 646 220", DIM)
d.t(480, 384, "No expected values needed. It is only as good as its inputs, and as what you compare.", 15, LAMP, w=700); d.save()

# 7 ─ four routes (minutes from vault/quarter.py)
sys.path.insert(0, str(KIT)); sys.dont_write_bytecode = True
Q = importlib.import_module("vault.quarter")
assert (Q.human_minutes(60), Q.split_minutes(100), Q.SKIM_ABOVE) == (14, 20, 400)
d = D("lab07-routes", "Four routes for a pull request: merge on checks, the AI reviewer, a person, or back to be split", 430)
d.frame(40, 160, 170, 110, "#2B2410"); d.t(125, 206, "A pull request", 18, LAMP, w=700); d.lines(125, 230, ["area · size · flags"], 11.5, INK, mono=True)
rs = [("merge", "0 min", "Checks only. Nobody reads it.", DIM), ("monocle", "0 min, unless it flags", "A flag sends it to a person.", LAPIS), ("human", "4 min + 1 per 6 lines", "Over 400 lines it becomes a skim.", GREEN), ("split", "10 min + 1 per 10 lines", "Back to the author in pieces.", GILT)]
for i, (n, cost, what, c) in enumerate(rs):
    y = 40 + i * 92; d.box(380, y, 540, 74, c); d.t(404, y + 31, n, 21, c, "start", 800, True); d.t(896, y + 31, cost, 15, INK, "end", 700, True); d.t(404, y + 57, what, 14.5, DIM, "start")
    d.path(f"M214 215C290 215 300 {y + 37} 374 {y + 37}", c, sw=2.5)
d.t(125, 310, "route(pr)", 17, LAMP, w=700, mono=True); d.t(125, 334, "your policy decides", 14, DIM)
d.t(650, 414, "Costs are the house's model for this lab, not measurements.", 13, DIM); d.save()

# slides only ─ how a pull request reaches Friday
d = D("s-loop", "A ticket goes to Quill, who edits and runs tests in a loop and opens a pull request; you decide", 400)
d.box(40, 150, 150, 100, GILT, "#2B2410"); d.t(115, 192, "Ticket", 21, LAMP, w=700); d.t(115, 218, "what was asked", 13.5, INK)
d.box(270, 110, 220, 180, CLARET); d.t(380, 150, "Quill", 24, CLARET, w=800, serif=True)
for i, l in enumerate(("read the code", "edit", "run the tests", "repeat until green")): d.t(380, 182 + i * 26, l, 15, INK)
d.frame(570, 130, 170, 140, "#FBF6E6"); d.t(655, 176, "Pull request", 17, "#12241E", w=700); d.lines(655, 202, ["description", "diff", "green tests"], 13.5, "#28322D", lh=1.5)
d.box(810, 150, 110, 100, GREEN); d.t(865, 192, "You", 22, GREEN, w=800); d.t(865, 218, "call it", 14, INK)
d.arr(194, 200, 264, 200, GILT); d.arr(494, 200, 564, 200, CLARET); d.arr(744, 200, 804, 200, GREEN)
d.t(480, 348, "Everything Quill hands you was made to look finished.", 16, LAMP, w=700)
d.t(480, 376, "Green tests are part of the picture, not a check on it.", 14, DIM); d.save()

# slides only ─ two slogans on last quarter (numbers from a run of vault.quarter)
q3 = Q.load(3)
runs = [("A person reads everything", Q.simulate(lambda p: "human", q3), GREEN), ("Monocle reads everything", Q.simulate(lambda p: "monocle", q3), LAPIS)]
d = D("s-policies", "Two simple review policies on last quarter: one runs out of hours, one lets bad changes through", 420)
budget = q3["budget_minutes"]; top = 1300
bx = lambda m: 360 + 500 * m / top
d.path(f"M{bx(budget)} 70V300", LAMP, "6 6", 2.5, False); d.t(bx(budget), 56, f"the hours you have: {budget // 60} h", 15, LAMP, w=700)
for i, (n, r, c) in enumerate(runs):
    y = 100 + i * 110; d.t(340, y + 24, n, 18, INK, "end", 700); d.box(360, y, 500 * r["minutes"] / top, 46, "none", c, 6, 0)
    d.t(bx(r["minutes"]) + 12, y + 30, f"{r['minutes'] // 60} h {r['minutes'] % 60:02d} min", 17, INK, "start", 700, True)
    d.t(340, y + 50, f"bad changes through: {r['escapes']}", 15, RED if r["escapes"] > Q.MAX_ESCAPES else DIM, "end", 700)
d.t(480, 350, f"Last quarter: {len(q3['prs'])} pull requests, {sum(p['bad'] for p in q3['prs'])} of them bad. At most {Q.MAX_ESCAPES} may get through.", 16, LAMP, w=700)
d.t(480, 380, "Neither slogan is a policy.", 15, DIM); d.save()
print(len(list(OUT.glob("*.svg"))), "diagrams;", {n: (r["minutes"], r["escapes"]) for n, r, _ in runs})
