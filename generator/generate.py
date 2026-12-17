"""Generate ISKCON (Gaudiya Vaishnava) calendar files for Pakshika.

Dates are calculated with gaurabda, the MIT-licensed Python port of GCal (the
GBC calendar software), for each city in cities.json, with one fix applied
(see gcal_fix.py). Output, under the folder given as the first argument:

    iskcon/v1/<city>/<year>.json   events for one city and calendar year
    iskcon/v1/index.json           short content hash of every file

The app downloads index.json about once a week and fetches only the files
whose hash changed, so regenerating identical data costs users nothing.

Usage: python -I generate.py OUT_DIR [YEAR ...]   (default: this year and next)
"""
import datetime
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import gaurabda as gcal  # noqa: E402
import gcal_fix  # noqa: E402,F401  (patches gaurabda on import)

SCHEMA = 1
TZ_INDIA = "+5:30 Asia/Calcutta"

# gaurabda display categories (GCEnums/GCDS.py) that become events.
CAL_EKADASI_PARANA = 17
FESTIVAL_CATEGORIES = {-1, 22, 23, 24, 25, 26, 27, 28}
# Other Vaishnavas' appearance and disappearance days, ISKCON history and
# Bengal pujas: kept in the files as "m": 1 (minor), so the app can leave
# them out of busy views.
MINOR_CATEGORIES = {25, 26, 27, 28}

BREAK_RANGE = re.compile(r"Break fast (\d\d:\d\d) - (\d\d:\d\d)")
BREAK_AFTER = re.compile(r"Break fast after (\d\d:\d\d)")


def load_cities():
    with open(os.path.join(HERE, "cities.json"), encoding="utf-8") as f:
        return json.load(f)


def ekadashi(text):
    """GCal spells it Ekadasi; the app says Ekadashi everywhere else."""
    return re.sub(r"\bEkadasi\b", "Ekadashi", text)


def parana_text(texts):
    for t in texts:
        m = BREAK_RANGE.search(t)
        if m:
            return f"Break fast tomorrow {m.group(1)}\u2013{m.group(2)}"
        m = BREAK_AFTER.search(t)
        if m:
            return f"Break fast tomorrow after {m.group(1)}"
    return None


def calculate(city, year):
    """Returns a list of {d, t, k, n?} dicts for one city and year."""
    loc = gcal.GCLocation(data={
        "latitude": city["lat"],
        "longitude": city["lon"],
        "tzname": city.get("tz", TZ_INDIA),
        "name": city["name"],
    })
    start = datetime.date(year, 1, 1) - datetime.timedelta(days=3)
    end = datetime.date(year, 12, 31) + datetime.timedelta(days=3)
    count = (end - start).days + 1
    tc = gcal.TCalendar()
    tc.CalculateCalendar(loc, gcal.GCGregorianDate(year=start.year, month=start.month, day=start.day), count)

    days = []
    for i in range(count):
        t = tc.GetDay(i)
        if t is None:
            break
        days.append((start + datetime.timedelta(days=i), t.dayEvents))

    out = []
    for i, (date, events) in enumerate(days):
        if date.year != year:
            continue
        next_texts = [e["text"] for e in days[i + 1][1]] if i + 1 < len(days) else []
        mahadvadasi = None
        current = None  # last event added for this day, for "(...)" notes
        for e in events:
            text = e["text"].strip()
            disp = e["disp"]
            if disp == CAL_EKADASI_PARANA:
                if text.startswith("Fasting for "):
                    notes = [n for n in (mahadvadasi, parana_text(next_texts)) if n]
                    current = {"d": date.isoformat(), "t": ekadashi(text[len("Fasting for "):]), "k": "fast"}
                    if notes:
                        current["n"] = " \u00b7 ".join(notes)
                    out.append(current)
                elif "Mahadvadasi" in text:
                    mahadvadasi = text
                continue
            if disp not in FESTIVAL_CATEGORIES:
                continue
            if text.startswith("(") and text.endswith(")"):
                note = text[1:-1]
                if current is not None:
                    current["n"] = f"{current['n']} \u00b7 {note}" if current.get("n") else note
                    if note.lower().startswith(("fast till", "fast today")):
                        current["k"] = "fast"
                continue
            current = {"d": date.isoformat(), "t": text.replace(" -- ", " \u00b7 "), "k": "festival"}
            if disp in MINOR_CATEGORIES:
                current["m"] = 1
            out.append(current)
    return out


def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    out_dir = argv[1]
    this_year = datetime.date.today().year
    years = [int(y) for y in argv[2:]] or [this_year, this_year + 1]
    files = {}
    for city in load_cities():
        for year in years:
            events = calculate(city, year)
            data = {"schema": SCHEMA, "city": city["id"], "year": year, "events": events}
            key = f"{city['id']}/{year}"
            files[key] = write_json(os.path.join(out_dir, "iskcon", "v1", city["id"], f"{year}.json"), data)
            print(f"{key}: {len(events)} events", flush=True)
    write_json(os.path.join(out_dir, "iskcon", "v1", "index.json"),
               {"schema": SCHEMA, "source": "gaurabda " + gcal_fix.GAURABDA_VERSION, "files": files})


if __name__ == "__main__":
    main(sys.argv)
