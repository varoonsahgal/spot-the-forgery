"""Buyer's premium: the fee the winner pays the house on top of the hammer price."""
from .money import percent

RATE_BP = 2500  # 25%


def buyers_premium(hammer_cents):
    if hammer_cents < 0:
        raise ValueError("a hammer price can't be negative")
    return percent(hammer_cents, RATE_BP)
