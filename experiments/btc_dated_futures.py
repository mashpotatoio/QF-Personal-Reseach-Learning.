"""Historical hourly pilot. Raw public archives and derived rows stay local."""
import csv
import hashlib
import io
import json
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean
from urllib.request import urlopen
from zipfile import ZipFile

from experiments.forward import fair_forward

ROOT = Path("data")
EXPIRY = datetime(2025, 6, 27, 8, tzinfo=timezone.utc).timestamp()


def closes(market, symbol, scale, months=("04", "05", "06"), cutoff=EXPIRY):
    prices = {}
    for month in months:
        filename = f"{symbol}-1h-2025-{month}.zip"
        url = f"https://data.binance.vision/data/{market}/monthly/klines/{symbol}/1h/{filename}"
        archive = ROOT / filename
        if not archive.exists():
            with urlopen(url, timeout=30) as response:
                body = response.read()
            with urlopen(url + ".CHECKSUM", timeout=30) as response:
                expected = response.read().decode().split()[0]
            if hashlib.sha256(body).hexdigest() != expected:
                raise ValueError(filename)
            archive.write_bytes(body)
            archive.with_suffix(".json").write_text(json.dumps(dict(url=url, sha256=expected,
                retrieved=datetime.now(timezone.utc).isoformat(), timestamp_units_per_second=scale)))
        with ZipFile(archive) as bundle:
            with bundle.open(bundle.namelist()[0]) as stream:
                for row in csv.reader(io.TextIOWrapper(stream)):
                    if row[0] == "open_time":
                        continue
                    end = int(row[0]) // scale + 3600
                    if end < cutoff:
                        if end in prices:
                            raise ValueError("Duplicate hourly observation")
                        prices[end] = (float(row[4]), float(row[5]))
    return prices


def main():
    ROOT.mkdir(exist_ok=True)
    spot = closes("spot", "BTCUSDT", 1000000)
    future = closes("futures/um", "BTCUSDT_250627", 1000)
    rows = []
    for end in sorted(spot.keys() & future.keys()):
        s, sv = spot[end]
        f, fv = future[end]
        if min(sv, fv) <= 0:
            continue
        days = (EXPIRY - end) / 86400
        gross = f - fair_forward(s, 0.05, days)
        rows.append((datetime.fromtimestamp(end, timezone.utc).isoformat(), s, f, days,
                     f - s, gross, gross - 0.0025 * s))
    with (ROOT / "aligned.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("utc", "spot", "futures", "days", "basis", "gross", "net25"))
        writer.writerows(rows)
    print("spot, futures, aligned positive-volume hours", len(spot), len(future), len(rows))
    for row in rows[:5]:
        print(row)
    for rate in (0, 0.025, 0.05, 0.1, 0.2):
        spreads = [r[2] - fair_forward(r[1], rate, r[3]) for r in rows]
        print(rate, "mean gross", round(mean(spreads), 2), "positive shares by cost bps 0/10/25/50",
              [round(mean(g > r[1] * b / 10000 for g, r in zip(spreads, rows)), 4)
               for b in (0, 10, 25, 50)])


if __name__ == "__main__":
    main()

