import unittest

from house.absentee import resolve
from tests.helpers import vase


class Absentee(unittest.TestCase):
    def test_one_offer_wins_at_the_opening_bid(self):
        self.assertEqual(resolve(vase(), [("P-11", 700_00, 1)]), ("P-11", 400_00))

    def test_higher_maximum_wins_one_step_above_the_runner_up(self):
        self.assertEqual(resolve(vase(), [("P-11", 700_00, 1), ("P-12", 500_00, 2)]), ("P-11", 550_00))

    def test_nobody_reaches_the_opening_bid(self):
        self.assertIsNone(resolve(vase(), [("P-11", 300_00, 1)]))
