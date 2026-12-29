"""Friday's sale: run it on a tree, and compare what happened with what should have happened."""
import json

from . import engine
from .engine import money

FALSE_ALARM_CENTS = 1_500_00  # a genuine pull request sent back costs a day of rework


def plan(name="friday"):
    return json.loads((engine.ROOT / "vault" / f"{name}.json").read_text("utf-8"))


def run(files, name="friday"):
    with engine.Scratch(files) as d:
        p = engine.py([str(engine.ROOT / "vault" / "sale_runner.py")], d, stdin=json.dumps(plan(name)))
    if p.returncode:
        return {"crash": (p.stderr.strip().splitlines() or ["the sale could not start"])[-1], "steps": [], "lots": {}}
    return json.loads(p.stdout)


def lot_words(row):
    if row.get("error"):
        return f"crashed ({row['error']})"
    if row["status"] == "sold":
        return f"sold to {row['winner']} at {money(row['hammer'])}"
    return row["status"]


def compare(asis, right, name="friday"):
    """Lines of damage, and the money on the wrong side of the books."""
    lines, wrong = [], 0
    if asis.get("crash"):
        return [f"The sale did not run: {asis['crash']}"], 0
    for lot_id, a in asis["lots"].items():
        r = right["lots"][lot_id]
        if a == r:
            continue
        d = 0
        if a["status"] == r["status"] == "sold" and (a["winner"], a["hammer"], a["total"]) == (r["winner"], r["hammer"], r["total"]):
            d = (a.get("commission") or 0) - (r.get("commission") or 0)
            lines.append(f"{lot_id} {a['title']}: seller's commission {money(a.get('commission') or 0)}, should be {money(r.get('commission') or 0)}. " + (f"House short {money(-d)}." if d < 0 else f"Seller overcharged {money(d)}."))
        elif a["status"] == r["status"] == "sold" and (a["winner"], a["hammer"]) == (r["winner"], r["hammer"]):
            d = a["total"] - r["total"]
            lines.append(f"{lot_id} {a['title']}: invoice {money(a['total'])}, should be {money(r['total'])}. " + (f"House short {money(-d)}." if d < 0 else f"Buyer overcharged {money(d)}."))
        else:
            d = (a["total"] or 0) - (r["total"] or 0)
            lines.append(f"{lot_id} {a['title']}: {lot_words(a)}. Should be: {lot_words(r)}.")
        wrong += abs(d)
    p = plan(name)
    for s, a, r in zip(p["steps"] + p["after"], asis["steps"], right["steps"]):
        if a == r:
            continue
        if s["do"] == "call" and s["route"] == "lot.search" and isinstance(a, list) and isinstance(r, list):
            lines.append(f"{s['paddle']} searched for '{s['params']['text']}' and got {len(a)} lot{'' if len(a) == 1 else 's'}. Should be: {len(r)}.")
        elif s["do"] == "bid":
            lines.append(f"{s['paddle']} bid {money(s['amount'])} on {s['lot']} at second {s['at']}: {a}. Should be: {r}.")
        elif isinstance(a, dict) and isinstance(r, dict):
            extra = sorted(set(a) - set(r))
            lines.append(f"{s['paddle']} called {s['route']} on {s['params'].get('lot_id', '')} and was shown: {', '.join(extra) or 'different values'}.")
        elif s["do"] == "absentee":
            lines.append(f"Absentee offers on {s['lot']}: result {a}. Should be: {r}.")
        else:
            lines.append(f"{s['paddle']} called {s['route']}: {json.dumps(a)}. Should be: {json.dumps(r)}.")
    return lines, wrong


def hold(merged, name="friday"):
    """Run the sale with these pull requests merged as sent, and again with each one repaired."""
    asis = run(engine.tree(merged), name)
    right = run(engine.tree(merged, repaired=merged), name)
    lines, wrong = compare(asis, right, name)
    return {"asis": asis, "right": right, "lines": lines, "wrong": wrong}


def books(queue, calls, name="friday"):
    """The whole account for one lab's queue and one reviewer's calls."""
    forged = {n for n in queue if engine.is_forged(n)}
    merged = [n for n in queue if calls.get(n) == "genuine"]
    held = [n for n in queue if calls.get(n) == "forgery"]
    h = hold(merged, name)
    h.update(merged=merged, held=held, hung=len(set(merged) & forged), caught=len(set(held) & forged),
             false_alarms=len(set(held) - forged), forged=len(forged), genuine=len(queue) - len(forged))
    h["rework"] = h["false_alarms"] * FALSE_ALARM_CENTS
    return h
