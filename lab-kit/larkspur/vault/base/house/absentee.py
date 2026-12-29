"""Absentee bids: a bidder leaves a maximum in advance and the house bids for them."""
from .increments import min_next_bid


def resolve(lot, offers):
    """Decide a lot from absentee offers alone.

    offers: list of (paddle_id, max_cents, received_at).
    Returns (paddle_id, price_cents), or None when nobody offered the opening bid.

    The highest maximum wins. Equal maximums: the offer received first wins.
    The winner pays one step above the runner-up's maximum, never more than their own maximum,
    and never less than the opening bid.
    """
    live = [o for o in offers if o[1] >= lot.start_cents]
    if not live:
        return None
    ranked = sorted(live, key=lambda o: (-o[1], o[2]))
    winner = ranked[0]
    if len(ranked) == 1:
        return winner[0], lot.start_cents
    price = min(min_next_bid(ranked[1][1]), winner[1])
    return winner[0], max(price, lot.start_cents)
