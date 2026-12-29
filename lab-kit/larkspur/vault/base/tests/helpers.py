"""Shared fixtures: one lot, three people."""
from house.lots import Lot, Paddle


def vase():
    return Lot("L-01", "Celadon vase", consignor="P-90", start_cents=400_00, reserve_cents=900_00, closes_at=600)


def people():
    return {
        "ana": Paddle("P-11", "Ana"),
        "bo": Paddle("P-12", "Bo"),
        "seller": Paddle("P-90", "Seller"),
        "staff": Paddle("S-01", "Imara", role="staff"),
    }
