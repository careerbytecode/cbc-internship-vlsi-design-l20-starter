"""The client's 6 acceptance criteria as tests (Level 18 Consultant). Run: python -m unittest tests.test_bookings"""
import os, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app.bookings import load, weekly, table, rupees


def csv_file(lines):
    p = os.path.join(tempfile.mkdtemp(), "b.csv")
    open(p, "w", encoding="utf-8").write("date,service,amount,paid\n" + "\n".join(lines) + "\n")
    return p


class Acceptance(unittest.TestCase):
    def test_ac1_one_row_per_week(self):
        rows, _ = load(csv_file(["2025-01-06,standard,400,yes", "2025-01-08,premium,600,yes", "2025-01-14,standard,400,yes"]))
        self.assertEqual([r["week"] for r in weekly(rows)], ["2025-01-06", "2025-01-13"])

    def test_ac2_sunday_is_the_end_of_the_week(self):
        rows, _ = load(csv_file(["2025-01-12,standard,400,yes"]))
        self.assertEqual(weekly(rows)[0]["week"], "2025-01-06")

    def test_ac3_unpaid_is_not_money(self):
        rows, _ = load(csv_file(["2025-01-06,standard,400,yes", "2025-01-07,standard,900,no"]))
        self.assertEqual(weekly(rows)[0]["money"], 400)

    def test_ac4_most_booked_ties_a_to_z(self):
        rows, _ = load(csv_file(["2025-01-06,premium,400,yes", "2025-01-07,express,400,yes"]))
        self.assertEqual(weekly(rows)[0]["top"], "express")

    def test_ac5_broken_rows_skipped_and_counted(self):
        rows, bad = load(csv_file(["2025-01-06,standard,400,yes", ",standard,400,yes", "2025-01-07,premium,four,yes", "2025-13-01,express,1,yes", "2025-01-08,family,,no"]))
        self.assertEqual((len(rows), bad), (1, [3, 4, 5, 6]))
        self.assertIn("4 skipped (lines 3, 4, 5, 6)", table(weekly(rows), bad))

    def test_ac6_whole_rupees(self):
        self.assertEqual(rupees(1250), "Rs 1,250")


if __name__ == "__main__":
    unittest.main()
