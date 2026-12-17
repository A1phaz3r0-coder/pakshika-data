"""Fix for gaurabda 0.8.4, applied on import.

TCalendar.IsMhd58 returns EV_NULL (0x100) when a Shukla Dvadashi is not a
nakshatra Mahadvadashi, but MahadvadasiCalc tests the result with `!= 0`, so
every Shukla Dvadashi whose tithi lasts until sunset is taken as a nakshatra
Mahadvadashi with no type. That skips the Vyanjuli check, and the fast stays
on Ekadashi. Example: Pavitropana Ekadashi 2026 falls on 23 Aug in gaurabda,
but GCal and ISKCON fast on Mon 24 Aug (Vyanjuli Mahadvadashi).

The fix maps EV_NULL to 0, which is what MahadvadasiCalc expects.
"""
import sys
from importlib.metadata import version

import gaurabda  # noqa: F401
from gaurabda.GCEnums.MahadvadasiType import EV_NULL

GAURABDA_VERSION = version("gaurabda")
if GAURABDA_VERSION != "0.8.4":
    raise SystemExit(f"gcal_fix was written for gaurabda 0.8.4, found {GAURABDA_VERSION}; check the fix still applies")

_tcal = sys.modules["gaurabda.TCalendar"]
_original = _tcal.TCalendar.IsMhd58


def _is_mhd58(self, index):
    result = _original(self, index)
    return 0 if result == EV_NULL else result


_tcal.TCalendar.IsMhd58 = _is_mhd58
