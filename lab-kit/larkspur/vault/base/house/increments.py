"""The bid ladder: how far the next bid must rise above the current one."""

LADDER = [  # (current bid from, step)
    (0, 50_00),
    (1_000_00, 100_00),
    (5_000_00, 500_00),
    (20_000_00, 1_000_00),
    (100_000_00, 5_000_00),
]


def step_at(current_cents):
    """The step for a lot standing at `current_cents`. At $1,000 exactly, the $100 step applies."""
    step = LADDER[0][1]
    for start, size in LADDER:
        if current_cents >= start:
            step = size
    return step


def min_next_bid(current_cents):
    return current_cents + step_at(current_cents)
