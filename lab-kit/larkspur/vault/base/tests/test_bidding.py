import unittest

from house.bidding import Rejected, close_lot, place_bid
from tests.helpers import people, vase


class Bidding(unittest.TestCase):
    def setUp(self):
        self.lot, self.bids, self.who = vase(), [], people()

    def reason(self, paddle, amount, at=10):
        with self.assertRaises(Rejected) as caught:
            place_bid(self.lot, self.bids, paddle, amount, at)
        return caught.exception.reason

    def test_first_bid_must_reach_the_opening_bid(self):
        self.assertEqual(self.reason(self.who["ana"], 399_00), "too_low")
        place_bid(self.lot, self.bids, self.who["ana"], 400_00, at=10)
        self.assertEqual(len(self.bids), 1)

    def test_next_bid_must_rise_by_a_step(self):
        place_bid(self.lot, self.bids, self.who["ana"], 400_00, at=10)
        self.assertEqual(self.reason(self.who["bo"], 449_00), "too_low")
        place_bid(self.lot, self.bids, self.who["bo"], 450_00, at=11)
        self.assertEqual(self.bids[-1].paddle, "P-12")

    def test_no_bids_after_the_close(self):
        self.assertEqual(self.reason(self.who["ana"], 400_00, at=600), "closed")

    def test_suspended_paddle_is_refused(self):
        self.who["bo"].suspended = True
        self.assertEqual(self.reason(self.who["bo"], 400_00), "paddle_suspended")

    def test_seller_cannot_bid_on_own_lot(self):
        self.assertEqual(self.reason(self.who["seller"], 400_00), "own_lot")

    def test_hammer_goes_to_the_last_bid_when_the_reserve_is_met(self):
        place_bid(self.lot, self.bids, self.who["ana"], 950_00, at=10)
        winner = close_lot(self.lot, self.bids)
        self.assertEqual(winner.paddle, "P-11")
        self.assertEqual(self.lot.status, "sold")

    def test_lot_passes_below_reserve(self):
        place_bid(self.lot, self.bids, self.who["ana"], 850_00, at=10)
        self.assertIsNone(close_lot(self.lot, self.bids))
        self.assertEqual(self.lot.status, "passed")
