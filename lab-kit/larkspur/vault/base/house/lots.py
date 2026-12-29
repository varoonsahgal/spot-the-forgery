"""The three records a sale is made of. Times are whole seconds since the sale opened."""
from dataclasses import dataclass


@dataclass
class Lot:
    id: str
    title: str
    consignor: str        # paddle id of the seller. Confidential.
    start_cents: int      # the opening bid
    reserve_cents: int    # the lowest price the seller accepts. Confidential.
    closes_at: int
    status: str = "open"  # open, sold, passed, withdrawn


@dataclass
class Paddle:
    id: str
    name: str
    role: str = "bidder"  # bidder or staff
    suspended: bool = False


@dataclass
class Bid:
    lot_id: str
    paddle: str
    amount_cents: int
    at: int
