import unittest

from house.access import lot_view
from house.api import House, handle
from tests.helpers import people, vase


class Access(unittest.TestCase):
    def setUp(self):
        self.who = people()
        self.house = House([vase()], self.who.values())

    def test_staff_see_the_reserve(self):
        self.assertEqual(lot_view(vase(), self.who["staff"])["reserve_cents"], 900_00)

    def test_bidders_do_not_see_reserve_or_seller(self):
        view = handle(self.house, self.who["ana"], "lot.get", lot_id="L-01")
        self.assertNotIn("reserve_cents", view)
        self.assertNotIn("consignor", view)

    def test_search_finds_open_lots_by_title(self):
        self.assertEqual(handle(self.house, self.who["ana"], "lot.search", text="vase"), [("L-01", "Celadon vase")])
