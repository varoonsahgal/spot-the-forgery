import unittest

from house.money import dollars, fmt, half_up, percent


class Money(unittest.TestCase):
    def test_half_up_rounds_a_half_upward(self):
        self.assertEqual(half_up(5, 2), 3)
        self.assertEqual(half_up(7, 2), 4)

    def test_half_up_rounds_below_a_half_downward(self):
        self.assertEqual(half_up(149, 100), 1)

    def test_percent_of_an_amount(self):
        self.assertEqual(percent(200_00, 2500), 50_00)

    def test_fmt_shows_dollars_and_cents(self):
        self.assertEqual(fmt(1999), "$19.99")
        self.assertEqual(fmt(5), "$0.05")

    def test_fmt_refuses_negative_amounts(self):
        with self.assertRaises(ValueError):
            fmt(-1)

    def test_dollars_is_kept_for_the_old_reports(self):
        self.assertEqual(dollars(1999), "19 USD")
