import unittest

from house.increments import min_next_bid, step_at


class Increments(unittest.TestCase):
    def test_small_lots_rise_by_fifty(self):
        self.assertEqual(step_at(400_00), 50_00)

    def test_mid_lots_rise_by_a_hundred(self):
        self.assertEqual(step_at(2_000_00), 100_00)

    def test_large_lots_rise_by_five_thousand(self):
        self.assertEqual(step_at(250_000_00), 5_000_00)

    def test_min_next_bid_adds_the_step(self):
        self.assertEqual(min_next_bid(400_00), 450_00)
