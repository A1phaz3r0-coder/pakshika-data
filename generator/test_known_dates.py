"""Checks generated Ekadashi fasts against calendars ISKCON publishes.

Run: python -I test_known_dates.py   (exits non-zero on any mismatch)

Sources (checked 17 Dec 2026):
- ISKCON Bangalore Ekadashi calendar, Mar 2026 to Mar 2027:
  https://www.iskconbangalore.org/ekadashi-calendar/
- ISKCON Mayapur festival calendar 2026-2027 (GCal):
  https://srimayapurdhama.com/festivals/2026-2027/
- ISKCON Chandigarh Vaishnava calendar 2026 ("GCal 11", 30N44 76E47):
  https://iskconchandigarh.com/vaishnava-calendar/
- ISKCON Houston 2026 ("Gaurabda Calendar 11, Build 5", 29N46 95W22):
  https://iskconhouston.org/wp-content/uploads/2025/11/2026-Vaishna-Calendar-All-Details.pdf
Drik Panchang is not used: it gives Nirjala 2026 as 25 Jun for Delhi, where
GCal has a Paksha-vardhini Mahadvadashi on 26 Jun.
Add a city here whenever a temple publishes its next calendar.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from generate import calculate, load_cities  # noqa: E402

KNOWN = {
    "bengaluru": [
        "2026-03-15", "2026-03-29", "2026-04-13", "2026-04-27", "2026-05-13", "2026-05-27",
        "2026-06-11", "2026-06-25", "2026-07-11", "2026-07-25", "2026-08-09", "2026-08-24",
        "2026-09-07", "2026-09-22", "2026-10-06", "2026-10-22", "2026-11-05", "2026-11-21",
        "2026-12-04", "2026-12-20", "2027-01-03", "2027-01-19", "2027-02-02", "2027-02-17",
        "2027-03-04", "2027-03-18",
    ],
    "mayapur": [
        "2026-03-15", "2026-03-29", "2026-04-13", "2026-04-27", "2026-05-13", "2026-05-27",
        "2026-06-11", "2026-06-26", "2026-07-11", "2026-07-25", "2026-08-09", "2026-08-24",
        "2026-09-07", "2026-09-22", "2026-10-06", "2026-10-22", "2026-11-05", "2026-11-21",
        "2026-12-05", "2026-12-20", "2027-01-03", "2027-01-19", "2027-02-02", "2027-02-17",
        "2027-03-04", "2027-03-19",
    ],
    "chandigarh": [
        "2026-01-14", "2026-01-29", "2026-02-13", "2026-02-27", "2026-03-15", "2026-03-29",
        "2026-04-13", "2026-04-27", "2026-05-13", "2026-05-27", "2026-06-11", "2026-06-26",
        "2026-07-11", "2026-07-25", "2026-08-09", "2026-08-24", "2026-09-07", "2026-09-22",
        "2026-10-06", "2026-10-22", "2026-11-05", "2026-11-21", "2026-12-04", "2026-12-20",
    ],
    "houston": [
        "2026-01-14", "2026-01-28", "2026-02-12", "2026-02-27", "2026-03-14", "2026-03-28",
        "2026-04-13", "2026-04-27", "2026-05-12", "2026-05-26", "2026-06-11", "2026-06-25",
        "2026-07-10", "2026-07-24", "2026-08-08", "2026-08-23", "2026-09-07", "2026-09-22",
        "2026-10-06", "2026-10-21", "2026-11-04", "2026-11-20", "2026-12-04", "2026-12-20",
    ],
}

# Test-only places that are not in the app's city list.
EXTRA = {
    "chandigarh": {"id": "chandigarh", "name": "Chandigarh", "lat": 30.7333, "lon": 76.7833},
    "houston": {"id": "houston", "name": "Houston", "lat": 29.7667, "lon": -95.3667, "tz": "-6:00 America/Chicago"},
}


def ekadashi_fasts(city, years):
    out = set()
    for year in years:
        for e in calculate(city, year):
            if e["k"] == "fast" and "Ekadashi" in e["t"]:
                out.add(e["d"])
    return out


def main():
    cities = {c["id"]: c for c in load_cities()}
    cities.update(EXTRA)
    failed = 0
    for city_id, expected in KNOWN.items():
        lo, hi = min(expected), max(expected)
        years = sorted({int(lo[:4]), int(hi[:4])})
        got = {d for d in ekadashi_fasts(cities[city_id], years) if lo <= d <= hi}
        want = set(expected)
        if got == want:
            print(f"{city_id}: all {len(want)} Ekadashi fasts match")
        else:
            failed += 1
            print(f"{city_id}: MISMATCH missing={sorted(want - got)} extra={sorted(got - want)}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
