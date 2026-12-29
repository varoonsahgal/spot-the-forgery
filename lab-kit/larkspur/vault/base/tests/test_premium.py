import unittest

from house.premium import buyers_premium


class Premium(unittest.TestCase):
    def test_premium_on_a_small_lot(self):
        self.assertEqual(buyers_premium(1_000_00), 250_00)

    def test_premium_on_nothing_is_nothing(self):
        self.assertEqual(buyers_premium(0), 0)

    def test_negative_hammer_is_refused(self):
        with self.assertRaises(ValueError):
            buyers_premium(-1)
