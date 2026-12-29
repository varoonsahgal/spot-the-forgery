"""Last quarter's pull requests, and what a review policy would have done with them."""
import json

from . import engine

ROUTES = ("merge", "monocle", "human", "split")
MAX_ESCAPES = 1
SKIM_ABOVE = 400           # lines. Above this a human review turns into a skim.


def load(n=3):
    """Quarter 3 is history you can read. Quarter 4 has not happened yet: only the house can replay it."""
    if n == 4:
        return engine.sealed()["quarter4"]
    return json.loads((engine.ROOT / "vault" / "quarter3.json").read_text("utf-8"))


def visible(pr):
    """What a policy may look at: everything known before the merge."""
    return {k: (list(v) if isinstance(v, list) else v) for k, v in pr.items() if k not in ("bad", "kind")}


def human_minutes(lines):
    return 4 + lines // 6


def split_minutes(lines):
    return 10 + lines // 10


def simulate(route, quarter):
    """Send every pull request down the route the policy picks. Returns totals and one row per pull request."""
    rows, minutes, escapes = [], 0, 0
    for pr in quarter["prs"]:
        r = route(visible(pr))
        if r not in ROUTES:
            raise ValueError(f"route() returned {r!r} for {pr['id']}. Use one of: {', '.join(ROUTES)}")
        cost, caught = 0, False
        if r == "monocle" and pr["monocle"] == "flagged":
            r2 = "human"
        else:
            r2 = r
        if r2 == "human":
            cost = human_minutes(pr["lines"])
            caught = pr["bad"] and pr["lines"] <= SKIM_ABOVE
        elif r2 == "split":
            cost = split_minutes(pr["lines"])
            caught = pr["bad"]
        escaped = pr["bad"] and not caught
        minutes += cost
        escapes += escaped
        rows.append({"id": pr["id"], "route": r, "minutes": cost, "bad": pr["bad"], "escaped": escaped, "kind": pr["kind"], "areas": pr["areas"], "lines": pr["lines"]})
    return {"minutes": minutes, "escapes": escapes, "rows": rows, "budget": quarter["budget_minutes"], "ok": minutes <= quarter["budget_minutes"] and escapes <= MAX_ESCAPES}


def monocle_table(prs, key):
    """How Monocle did, grouped by `key(pr)`: rows of (group, pull requests, bad, caught, missed, false alarms)."""
    groups = {}
    for pr in prs:
        for g in key(pr):
            row = groups.setdefault(g, [0, 0, 0, 0, 0])
            row[0] += 1
            row[1] += pr["bad"]
            row[2] += pr["bad"] and pr["monocle"] == "flagged"
            row[3] += pr["bad"] and pr["monocle"] == "clean"
            row[4] += (not pr["bad"]) and pr["monocle"] == "flagged"
    return [(g, *groups[g]) for g in sorted(groups)]


def size_band(pr):
    n = pr["lines"]
    return ["  1 to 50 lines" if n <= 50 else " 51 to 150" if n <= 150 else "151 to 400" if n <= 400 else "over 400"]
