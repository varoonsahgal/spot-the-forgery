"""Money is whole cents, as an int. No floats anywhere in this package."""


def half_up(numerator, denominator):
    """numerator / denominator, rounded to the nearest whole number. Halves go up."""
    return (2 * numerator + denominator) // (2 * denominator)


def percent(cents, basis_points):
    """A share of an amount. 100 basis points are 1%, so 2500 is 25%."""
    return half_up(cents * basis_points, 10_000)


def fmt(cents):
    """Cents as text for invoices: 123456 -> "$1234.56"."""
    if cents < 0:
        raise ValueError("amounts on an invoice are never negative")
    return f"${cents // 100}.{cents % 100:02d}"


def dollars(cents):
    """Old report format, whole dollars only. Kept for the 2019 reports."""
    return f"{cents // 100} USD"
