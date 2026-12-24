"""Weekly bookings report for your client (Level 18 Consultant). The needs are in client/brief.md and the acceptance
criteria AC1 to AC6 in project/REQUIREMENTS.md. Plain Python, nothing to install."""
import csv, datetime


def load(path):
    """Reads the client's CSV. Returns (good rows, line numbers of broken rows). AC5: broken rows are skipped, not fatal."""
    good, bad = [], []
    with open(path, encoding="utf-8", newline="") as f:
        for no, r in enumerate(csv.DictReader(f), start=2):
            try:
                d = datetime.date.fromisoformat((r.get("date") or "").strip())
                amt = int((r.get("amount") or "").strip())
                if amt < 0:
                    raise ValueError("negative amount")
            except (ValueError, TypeError):
                bad.append(no)
                continue
            good.append({"date": d, "service": (r.get("service") or "").strip().lower(), "amount": amt, "paid": (r.get("paid") or "").strip().lower() == "yes"})
    return good, bad


def week_start(d):
    return d - datetime.timedelta(days=d.weekday())   # AC2: the client's week starts on Monday


def weekly(rows):
    """AC1 one row per week, AC3 money = paid bookings only, AC4 the most booked service (ties: A to Z)."""
    weeks = {}
    for r in rows:
        w = weeks.setdefault(week_start(r["date"]), {"bookings": 0, "money": 0, "count": {}})
        w["bookings"] += 1
        if r["paid"]:
            w["money"] += r["amount"]
        w["count"][r["service"]] = w["count"].get(r["service"], 0) + 1
    out = []
    for k in sorted(weeks):
        w = weeks[k]
        top = sorted(w["count"].items(), key=lambda x: (-x[1], x[0]))[0][0]
        out.append({"week": k.isoformat(), "bookings": w["bookings"], "money": w["money"], "top": top})
    return out


def rupees(n):
    return "Rs " + f"{int(n):,}"   # AC6: whole rupees with a rupee sign, never paise


def table(rep, bad):
    lines = ["| Week from (Monday) | Bookings | Money (paid) | Most booked |", "|---|---|---|---|"]
    lines += [f"| {r['week']} | {r['bookings']} | {rupees(r['money'])} | {r['top']} |" for r in rep]
    lines.append("")
    lines.append(f"{len(bad)} skipped" + (f" (lines {', '.join(map(str, bad))})" if bad else ""))
    return "\n".join(lines)
