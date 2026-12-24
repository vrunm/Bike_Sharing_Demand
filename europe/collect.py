"""Snapshot every city twice, a few minutes apart, and append one row per city to a CSV."""
import csv
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

from feeds import CITIES, pickups, snapshot

FIELDS = ["time", "city", "stations", "bikes", "pickups", "minutes"]
WAIT = 300  # seconds between the two snapshots
KEEP_DAYS = 30


def try_snapshot(city):
    try:
        return time.monotonic(), snapshot(city)
    except Exception as error:  # one broken feed must not stop the others
        print(f"{city}: {type(error).__name__}: {error}", file=sys.stderr)
        return None


def snapshots():
    with ThreadPoolExecutor(8) as pool:
        return dict(zip(CITIES, pool.map(try_snapshot, CITIES)))


def main(path):
    first = snapshots()
    time.sleep(WAIT)
    second = snapshots()
    now = datetime.now(timezone.utc)
    rows = []
    for city in CITIES:
        if first[city] and second[city]:
            (t0, before), (t1, after) = first[city], second[city]
            rows.append(dict(time=now.isoformat(timespec="seconds"), city=city, stations=len(after),
                             bikes=sum(s[3] for s in after.values()), pickups=pickups(before, after),
                             minutes=round((t1 - t0) / 60, 2)))
    if not rows:
        sys.exit("every feed failed")

    old = list(csv.DictReader(path.open())) if path.exists() else []
    oldest = (now - timedelta(days=KEEP_DAYS)).isoformat()
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, FIELDS)
        writer.writeheader()
        writer.writerows([r for r in old if r["time"] >= oldest] + rows)
    print(f"added {len(rows)} of {len(CITIES)} cities")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
