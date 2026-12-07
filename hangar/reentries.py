"""Starlink satellites launched and re-entered, from CelesTrak's SATCAT.

The in-orbit count is net: launches minus re-entries. On its own it looks frozen
or falls whenever SpaceX is flying other customers' payloads, so the page shows
both sides.

"Re-entered" means SATCAT records a decay date. Satellites that are retired but
still on their way down are not counted. Debris is excluded.
"""

from __future__ import annotations

import csv
import io
from collections import Counter
from datetime import UTC, date, datetime, timedelta

import requests

from .orbits_history import HEADERS, SATCAT_URL, TIMEOUT

WINDOW_DAYS = 30


def build(satcat_csv: str, today: date) -> dict:
    """Summarise Starlink launches and re-entries from SATCAT text."""
    sats = [
        r
        for r in csv.DictReader(io.StringIO(satcat_csv))
        if r["OBJECT_NAME"].startswith("STARLINK") and r["OBJECT_TYPE"] == "PAY"
    ]
    if not sats:
        raise ValueError("SATCAT returned no Starlink payloads")

    launches = [r["LAUNCH_DATE"] for r in sats]
    decays = [r["DECAY_DATE"] for r in sats if r["DECAY_DATE"]]
    since = (today - timedelta(days=WINDOW_DAYS)).isoformat()

    per_year = Counter(int(d[:4]) for d in decays)
    years = list(range(int(min(launches)[:4]), today.year + 1))
    cumulative = []
    running = 0
    for y in years:
        running += per_year[y]
        cumulative.append(running)

    return {
        "launched": len(sats),
        "reentered": len(decays),
        "window_days": WINDOW_DAYS,
        "recent_launched": sum(d > since for d in launches),
        "recent_reentered": sum(d > since for d in decays),
        "last_launch": max(launches),
        "years": years,
        "cumulative": cumulative,
    }


def fetch() -> dict:
    resp = requests.get(SATCAT_URL, headers=HEADERS, timeout=TIMEOUT)
    resp.raise_for_status()
    out = build(resp.text, datetime.now(UTC).date())
    print(f"  [OK]   SATCAT: {out['reentered']} of {out['launched']} Starlinks re-entered")
    return out
