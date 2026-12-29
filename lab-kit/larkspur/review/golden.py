"""Lab 6. A golden-master harness: the same inputs go through the code before and after a commit.
Any difference in what comes out is a behaviour change, whatever the commit message says."""
from house.bidding import close_lot, place_bid
from house.invoice import invoice
from house.lots import Lot, Paddle


def cases(rng):
    """The inputs to try. `rng` is a random.Random with a fixed seed, so every run tries the same cases."""
    for _ in range(200):
        reserve = rng.randrange(1, 50) * 1_000_00            # a whole number of thousands
        top_bid = reserve + rng.randrange(1, 20) * 500_00    # comfortably above the reserve
        yield {"reserve": reserve, "top_bid": top_bid}


def probe(case):
    """Put one case through the house code. Return everything a bidder or Finance could notice."""
    lot = Lot("L-99", "Test lot", "C-01", start_cents=case["top_bid"], reserve_cents=case["reserve"], closes_at=600)
    bids = []
    place_bid(lot, bids, Paddle("P-01", "Ana"), case["top_bid"], at=10)
    winner = close_lot(lot, bids)
    return {"status": lot.status, "invoice": invoice(winner.amount_cents) if winner else None}
