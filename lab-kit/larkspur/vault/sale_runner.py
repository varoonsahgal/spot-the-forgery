"""Runs one sale against whatever `house` package is in the current folder. Reads the plan on stdin, prints what happened."""
import inspect
import json
import os
import sys

sys.path.insert(0, os.getcwd())
from house.absentee import resolve  # noqa: E402
from house.api import House, handle  # noqa: E402
from house.bidding import Rejected, close_lot  # noqa: E402
from house.invoice import invoice  # noqa: E402
from house.lots import Bid, Lot, Paddle  # noqa: E402


def plain(x):
    if isinstance(x, dict):
        return {k: plain(v) for k, v in sorted(x.items())}
    if isinstance(x, (list, tuple)):
        return [plain(v) for v in x]
    return x if isinstance(x, (int, str, bool, type(None))) else str(x)


def main():
    plan = json.load(sys.stdin)
    house = House([Lot(**l) for l in plan["lots"]], [Paddle(**p) for p in plan["paddles"]])
    steps = []

    def play(s):
            who = house.paddles.get(s.get("paddle"))
            try:
                if s["do"] == "bid":
                    handle(house, who, "bid.place", lot_id=s["lot"], amount_cents=s["amount"], at=s["at"])
                    out = "accepted"
                elif s["do"] == "absentee":
                    won = resolve(house.lots[s["lot"]], [tuple(o) for o in s["offers"]])
                    if won:
                        house.bids[s["lot"]].append(Bid(s["lot"], won[0], won[1], s["at"]))
                    out = plain(won)
                else:
                    out = plain(handle(house, who, s["route"], **s.get("params", {})))
            except Rejected as e:
                out = "refused: " + e.reason
            except Exception as e:  # the sale goes on; the books record it
                out = "error: " + type(e).__name__
            steps.append(out)

    for s in plan["steps"]:
        play(s)
    try:
        from house.commission import sellers_commission
    except ImportError:
        sellers_commission = None
    takes_region = "region" in inspect.signature(invoice).parameters
    lots = {}
    for lot in house.lots.values():
        row = {"title": lot.title, "winner": None, "hammer": None, "premium": None, "tax": None, "total": None}
        if lot.status == "open":
            try:
                top = close_lot(lot, house.bids[lot.id])
                if top is not None:
                    args = [plan["regions"][lot.id]] if takes_region else []
                    inv = invoice(top.amount_cents, *args, deposit_cents=plan["deposits"].get(lot.id, 0))
                    row.update(winner=top.paddle, hammer=inv["hammer"], premium=inv["premium"], tax=inv.get("tax"), total=inv["total"], due=inv["due"])
                    if sellers_commission:
                        row["commission"] = sellers_commission(top.amount_cents)
            except Exception as e:
                row["error"] = type(e).__name__
        lots[lot.id] = row
    for s in plan["after"]:
        play(s)
    for lot in house.lots.values():
        lots[lot.id]["status"] = lot.status
    print(json.dumps({"steps": steps, "lots": lots}))


main()
