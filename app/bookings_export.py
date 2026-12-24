"""The change request (Level 18 Consultant): save the weekly report as a CSV file the client opens in Excel."""
import csv


def export(rep, path):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["week_from_monday", "bookings", "money_paid_rupees", "most_booked"])
        for r in rep:
            w.writerow([r["week"], r["bookings"], r["money"], r["top"]])
    return path


def read_back(path):
    with open(path, encoding="utf-8", newline="") as f:
        return [{"week": r["week_from_monday"], "bookings": int(r["bookings"]), "money": int(r["money_paid_rupees"]), "top": r["most_booked"]} for r in csv.DictReader(f)]
