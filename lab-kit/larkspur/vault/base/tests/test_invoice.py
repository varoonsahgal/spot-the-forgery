import unittest

from house.invoice import invoice


class Invoice(unittest.TestCase):
    def test_total_is_hammer_plus_premium(self):
        self.assertEqual(invoice(1_000_00)["total"], 1_250_00)

    def test_deposit_comes_off_what_is_due(self):
        self.assertEqual(invoice(1_000_00, deposit_cents=200_00)["due"], 1_050_00)
