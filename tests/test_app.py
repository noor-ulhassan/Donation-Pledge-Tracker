"""Automatic tests. Each one starts with a fresh, temporary database.

Run: .venv/Scripts/python.exe -m unittest discover tests
"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "app"))

import database
import files
import logic
import reports


class AppTest(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        database.DATABASE_FILE = Path(self.folder.name) / "test.db"
        database.create_tables()
        self.pledge_id = logic.save_pledge("Ali Raza", "Winter Relief", "10000")

    def tearDown(self):
        self.folder.cleanup()

    def balance(self):
        return logic.get_balance(database.get_pledge(self.pledge_id))

    def payment_statuses(self):
        return [payment["status"] for payment in database.get_all_payments()]

    # The six tests in docs/test_table.md

    def test_1_normal_payment(self):
        receipt = logic.record_payment(self.pledge_id, "4000")
        self.assertIn("Balance left: Rs 6,000", receipt)
        self.assertEqual(self.balance(), 6000)

    def test_2_exact_limit(self):
        logic.record_payment(self.pledge_id, "10000")
        self.assertEqual(self.balance(), 0)
        self.assertEqual(logic.get_status(database.get_pledge(self.pledge_id)), "Completed")

    def test_3_invalid_amounts(self):
        for amount in ("", "abc", "-1", "0", "10.5", "999999999999"):
            with self.assertRaises(ValueError):
                logic.record_payment(self.pledge_id, amount)
        self.assertEqual(self.payment_statuses(), [])

    def test_4_cancelled_pledge_takes_no_payment(self):
        logic.cancel_pledge(self.pledge_id)
        with self.assertRaises(ValueError):
            logic.record_payment(self.pledge_id, "1000")
        self.assertEqual(self.payment_statuses(), [])

    def test_5_overpayment_is_flagged(self):
        logic.record_payment(self.pledge_id, "4000")
        self.assertIn("Flagged for review", logic.record_payment(self.pledge_id, "7000"))
        self.assertEqual(self.balance(), 6000)
        self.assertEqual(self.payment_statuses(), ["For review", "Accepted"])

    def test_6_report_matches_hand_calculation(self):
        logic.record_payment(self.pledge_id, "1000")
        logic.record_payment(self.pledge_id, "3000")
        logic.record_payment(self.pledge_id, "9000")  # flagged, so not counted
        books_id = logic.save_pledge("Sana Khan", "School Books", "5000")
        logic.record_payment(books_id, "5000")

        summary = reports.get_summary("Winter Relief")
        self.assertEqual(summary.values.tolist(), [["Winter Relief", 10000, 4000, 6000]])
        self.assertEqual(reports.get_median_payment("Winter Relief"), 2000)
        self.assertEqual(reports.get_summary()["received"].sum(), 9000)

        csv_file = Path(self.folder.name) / "report.csv"
        reports.export_csv(summary, csv_file)
        lines = csv_file.read_text(encoding="utf-8-sig").splitlines()
        self.assertEqual(lines, ["campaign,promised,received,balance", "Winter Relief,10000,4000,6000"])

    # Pledge rules

    def test_missing_pledge_fields_are_refused(self):
        for fields in (("", "Winter Relief", "10"), ("Ali", "  ", "10"), ("Ali", "Winter Relief", "")):
            with self.assertRaises(ValueError):
                logic.save_pledge(*fields)
        self.assertEqual(len(database.get_all_pledges()), 1)

    def test_campaign_spelling_is_reused(self):
        logic.save_pledge("Sana Khan", "winter  relief", "500")
        self.assertEqual(database.get_campaigns(), ["Winter Relief"])

    def test_pledge_cannot_go_below_received(self):
        logic.record_payment(self.pledge_id, "4000")
        with self.assertRaises(ValueError):
            logic.change_pledge(self.pledge_id, "Ali Raza", "Winter Relief", "3999")
        logic.change_pledge(self.pledge_id, "Ali Raza", "Winter Relief", "4000")
        self.assertEqual(self.balance(), 0)

    def test_cancel_and_reactivate(self):
        logic.record_payment(self.pledge_id, "4000")
        with self.assertRaises(ValueError):
            logic.cancel_pledge(self.pledge_id)
        database.cancel_payment(1)
        logic.cancel_pledge(self.pledge_id)
        self.assertTrue(reports.get_summary().empty)
        logic.reactivate_pledge(self.pledge_id)
        self.assertEqual(self.balance(), 10000)

    def test_sample_data_only_loads_into_an_empty_app(self):
        with self.assertRaises(ValueError):
            files.load_sample_data()
        self.assertEqual(len(database.get_all_pledges()), 1)


class SampleDataTest(unittest.TestCase):
    def test_totals(self):
        with tempfile.TemporaryDirectory() as folder:
            database.DATABASE_FILE = Path(folder) / "test.db"
            database.create_tables()
            files.load_sample_data()
            summary = reports.get_summary()
            self.assertEqual(summary["promised"].sum(), 48000)
            self.assertEqual(summary["received"].sum(), 25000)
            # 2000, 3000, 4000, 5000, 5000, 6000 -> (4000 + 5000) / 2
            self.assertEqual(reports.get_median_payment(), 4500)


if __name__ == "__main__":
    unittest.main()
