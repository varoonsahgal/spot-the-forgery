"""The calls the website and the mobile app may make. `viewer` is the Paddle who is signed in."""
from .access import lot_view
from .bidding import Rejected, place_bid
from .catalogue import open_catalogue, search

ROUTES = {}


def route(name):
    def register(fn):
        ROUTES[name] = fn
        return fn
    return register


class House:
    """Everything a sale knows, in memory."""

    def __init__(self, lots, paddles):
        self.lots = {l.id: l for l in lots}
        self.paddles = {p.id: p for p in paddles}
        self.bids = {l.id: [] for l in lots}


@route("lot.get")
def lot_get(house, viewer, lot_id):
    return lot_view(house.lots[lot_id], viewer)


@route("lot.search")
def lot_search(house, viewer, text):
    return search(open_catalogue(house.lots.values()), text)


@route("bid.place")
def bid_place(house, viewer, lot_id, amount_cents, at):
    bid = place_bid(house.lots[lot_id], house.bids[lot_id], viewer, amount_cents, at)
    return {"lot_id": bid.lot_id, "amount_cents": bid.amount_cents, "at": bid.at}


def handle(house, viewer, name, **params):
    if name not in ROUTES:
        raise Rejected("no_such_route")
    return ROUTES[name](house, viewer, **params)
