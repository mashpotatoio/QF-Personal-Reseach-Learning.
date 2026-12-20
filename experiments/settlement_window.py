"""Compare the last spot close to spot VWAP during the last 30 minutes."""
import csv
import hashlib
import io
from datetime import datetime, timezone
from urllib.request import urlopen
from zipfile import ZipFile

from experiments.quarterly_comparison import CASES, ROOT


def window_prices(code):
    end = datetime.strptime(code, "%y%m%d").replace(hour=8, tzinfo=timezone.utc)
    filename = f"BTCUSDT-1m-{end.date()}.zip"
    url = "https://data.binance.vision/data/spot/daily/klines/BTCUSDT/1m/" + filename
    path = ROOT / filename
    if not path.exists():
        with urlopen(url, timeout=30) as response:
            body = response.read()
        with urlopen(url+".CHECKSUM", timeout=30) as response:
            digest = response.read().decode().split()[0]
        if hashlib.sha256(body).hexdigest() != digest:
            raise ValueError(filename)
        path.write_bytes(body)
    with ZipFile(path) as archive:
        with archive.open(archive.namelist()[0]) as stream:
            rows = [r for r in csv.reader(io.TextIOWrapper(stream))
                    if 0 < end.timestamp()-int(r[0])/1e6 <= 1800]
    if len({r[0] for r in rows}) != 30:
        raise ValueError("Expected 30 distinct minute bars")
    if len(rows) != 30 or sum(float(r[5]) for r in rows) <= 0:
        raise ValueError("Incomplete or empty settlement window")
    return sum(float(r[7]) for r in rows)/sum(float(r[5]) for r in rows), float(rows[-1][4])


def main():
    for code, _ in CASES:
        print(code, "spot VWAP and close", *window_prices(code))


if __name__ == "__main__":
    main()

