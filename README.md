# Pakshika data

Calendar files for the Pakshika Android
calendar, served free with GitHub Pages. This repository holds only data and
the script that makes it; the app's code is elsewhere.

## ISKCON (Gaudiya Vaishnava) calendar

For each city in [`generator/cities.json`](generator/cities.json) (the app's
15 cities), for this year and next:

```
https://a1phaz3r0-coder.github.io/pakshika-data/iskcon/v1/index.json
https://a1phaz3r0-coder.github.io/pakshika-data/iskcon/v1/<city>/<year>.json
```

`index.json` lists a short hash of every file. The app fetches it about once a
week and downloads only files whose hash changed (each is about 14 KB).

A year file looks like this:

```json
{"schema": 1, "city": "delhi", "year": 2026, "events": [
  {"d": "2026-08-24", "t": "Pavitraropana Ekadashi", "k": "fast",
   "n": "Vyanjuli Mahadvadasi · Break fast tomorrow 05:55–06:22"},
  {"d": "2026-08-24", "t": "Srila Rupa Gosvami · Disappearance", "k": "festival"}
]}
```

`k` is `fast` (Ekadashi fasts and festivals with a fast) or `festival`; `n` is
an optional note; `"m": 1` marks a minor entry (other Vaishnavas' appearance
and disappearance days, ISKCON history, Bengal pujas), which the app leaves out.

### How the dates are made

[`generator/generate.py`](generator/generate.py) uses
[gaurabda](https://github.com/gopa810/gaurabda-calendar) 0.8.4, the
MIT-licensed Python port of GCal, the GBC Vaishnava calendar software, with
one fix in [`generator/gcal_fix.py`](generator/gcal_fix.py): gaurabda skipped
Vyanjuli and Paksha-vardhini Mahadvadashis after Shukla Ekadashi, which moved
fasts such as Pavitropana 2026 (24 Aug) and, in North India, Nirjala 2026
(26 Jun) a day early. The fix matches the original GCal C++ code.

[`generator/test_known_dates.py`](generator/test_known_dates.py) checks the
Ekadashi fasts against calendars that ISKCON temples publish from GCal
(Bengaluru, Mayapur, Chandigarh, Houston: 100 of 100 match). The workflow
runs it before every publish, so a wrong date stops the release.

### Publishing

[`.github/workflows/publish.yml`](.github/workflows/publish.yml) runs on every
push, on the 1st of each month and by hand (Actions > Publish calendar files >
Run workflow). Public repositories get Actions and Pages free.

To fix a date or rule: change the generator, add the published date to the
test, and push. Phones pick it up at their next weekly check.

To run it locally:

```
pip install -r generator/requirements.txt
python -I generator/test_known_dates.py
python -I generator/generate.py out
```

## Licence

MIT (see [LICENSE](LICENSE)). Event names and calculations come from gaurabda,
copyright Gopal (gopa810), MIT licence.
