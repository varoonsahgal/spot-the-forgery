"""Taking bids in the room and bringing the hammer down."""
from .increments import min_next_bid
from .lots import Bid


class Rejected(Exception):
    """A bid or request the house refuses. `reason` is a short machine-readable word."""

    def __init__(self, reason):
        super().__init__(reason)
        self.reason = reason


def place_bid(lot, bids, paddle, amount_cents, at):
    """Add a bid to `bids` (this lot's accepted bids, oldest first), or raise Rejected."""
    if lot.status != "open":
        raise Rejected("lot_not_open")
    if at >= lot.closes_at:
        raise Rejected("closed")
    if paddle.suspended:
        raise Rejected("paddle_suspended")
    if paddle.id == lot.consignor:
        raise Rejected("own_lot")  # a seller may not bid up their own lot
    least = min_next_bid(bids[-1].amount_cents) if bids else lot.start_cents
    if amount_cents < least:
        raise Rejected("too_low")
    bid = Bid(lot.id, paddle.id, amount_cents, at)
    bids.append(bid)
    return bid


def close_lot(lot, bids):
    """Hammer down. The last accepted bid wins if it meets the reserve. Returns the winning Bid or None."""
    if lot.status != "open":
        raise Rejected("lot_not_open")
    top = bids[-1] if bids else None
    if top is not None and top.amount_cents >= lot.reserve_cents:
        lot.status = "sold"
        return top
    lot.status = "passed"
    return None
