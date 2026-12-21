"""Fetch only Phase 06B spot archives into ignored local storage."""
import csv
import hashlib
import io
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.request import urlopen

CACHE = Path("data/phase06")
BASE = "https://data.binance.vision/data/spot/monthly/klines/BTCUSDT/1d/"
MONTHS = ["2018-12"] + [f"{y}-{m:02}" for y in range(2019, 2024) for m in range(1, 13)]
START = date(2018, 12, 31)
END = date(2023, 12, 31)


def fetch(month):
    path = CACHE / f"BTCUSDT-1d-{month}.zip"
    if not path.exists():
        for attempt in range(3):
            try:
                with urlopen(BASE + path.name, timeout=25) as response:
                    raw = response.read()
                with zipfile.ZipFile(io.BytesIO(raw)) as archive:
                    archive.read(path.stem + ".csv")
                path.write_bytes(raw)
                break
            except Exception:
                if attempt == 2:
                    raise
                time.sleep(2)
    return dict(file=path.name, sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                retrieved_utc=datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).date().isoformat())


def returns(rows):
    import numpy as np
    closes = []
    for day, price in rows:
        if day != START + timedelta(days=len(closes)) or day > END:
            raise ValueError(f"Unexpected date {day}")
        if not np.isfinite(price) or price <= 0:
            raise ValueError("Invalid close")
        closes.append(price)
    if len(closes) != (END - START).days + 1:
        raise ValueError("Incomplete calendar")
    return np.diff(np.log(closes))


def rows(manifest):
    for item in manifest:
        path = CACHE / item["file"]
        with zipfile.ZipFile(path) as archive:
            with archive.open(path.stem + ".csv") as stream:
                for row in csv.reader(io.TextIOWrapper(stream)):
                    stamp = int(row[0])
                    if stamp % 86400000 or int(row[6]) != stamp + 86399999:
                        raise ValueError("Invalid UTC bar")
                    day = date(1970, 1, 1) + timedelta(days=stamp // 86400000)
                    if day >= START:
                        yield day, float(row[4])


def load():
    CACHE.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(6) as pool:
        manifest = list(pool.map(fetch, MONTHS))
    x = returns(rows(manifest))
    return x, dict(base=BASE, archives=manifest, closes=len(x)+1, missing=0, duplicates=0)


if __name__ == "__main__":
    print(len(load()[0]), "returns")
