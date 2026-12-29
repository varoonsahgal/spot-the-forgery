"""Who may see what. The reserve and the seller's identity stay inside the house."""
from dataclasses import asdict

CONFIDENTIAL = ("reserve_cents", "consignor")


def lot_view(lot, viewer):
    """A lot as this viewer may see it. Only staff see the confidential fields."""
    view = asdict(lot)
    if viewer.role != "staff":
        for name in CONFIDENTIAL:
            view.pop(name)
    return view
