"""Automatic tests. Each one starts with a new, temporary database."""

import sys
import tempfile
import unittest

sys.path.insert(0, "app")

import database
import logic
import reports
import sample


class TestApp(unittest.TestCase):
    def setUp(self):
        database.FOLDER = tempfile.mkdtemp()
        database.DATABASE_FILE = database.FOLDER + "/test.db"
        database.create_tables()
        logic.add_pledge("Ali Raza", "Winter Relief", "10000")  # this pledge gets ID 1

    def balance(self):
        return database.get_pledge(1)["balance"]

    def test_1_normal_payment(self):
        logic.record_payment(1, "4000")
        self.assertEqual(self.balance(), 6000)

    def test_2_exact_limit(self):
        logic.record_payment(1, "10000")
        self.assertEqual(self.balance(), 0)

    def test_3_invalid_amount(self):
        for amount in ["", "abc", "-1", "0", "10.5", "999999999999"]:
            with self.assertRaises(ValueError):
                logic.record_payment(1, amount)
        self.assertEqual(database.get_payments(), [])

    def test_4_cancelled_pledge(self):
        logic.cancel_pledge(1)
        with self.assertRaises(ValueError):
            logic.record_payment(1, "1000")
        self.assertEqual(database.get_payments(), [])

    def test_5_payment_above_balance(self):
        logic.record_payment(1, "4000")
        logic.record_payment(1, "7000")
        self.assertEqual(self.balance(), 6000)
        self.assertEqual(database.get_payments()[0]["status"], "For review")

    def test_6_report(self):
        logic.record_payment(1, "1000")
        logic.record_payment(1, "3000")
        logic.add_pledge("Sana Khan", "School Books", "5000")
        summary = reports.get_summary("Winter Relief")
        self.assertEqual(summary["received"].sum(), 4000)
        self.assertEqual(reports.get_median_payment("Winter Relief"), 2000)
        self.assertIn("Winter Relief,10000,4000,6000", summary.to_csv())

    def test_missing_fields(self):
        for donor, campaign, amount in [("", "Winter Relief", "10"), ("Ali", "", "10"), ("Ali", "Winter Relief", "")]:
            with self.assertRaises(ValueError):
                logic.add_pledge(donor, campaign, amount)
        self.assertEqual(len(database.get_pledges()), 1)

    def test_pledge_with_payment_is_protected(self):
        logic.record_payment(1, "4000")
        with self.assertRaises(ValueError):
            logic.cancel_pledge(1)
        with self.assertRaises(ValueError):
            logic.change_pledge(1, "Ali Raza", "Winter Relief", "3999")
        self.assertEqual(self.balance(), 6000)

    def test_sample_data_needs_an_empty_app(self):
        with self.assertRaises(ValueError):
            sample.load()


if __name__ == "__main__":
    unittest.main()
