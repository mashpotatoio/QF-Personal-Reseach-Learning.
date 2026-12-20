"""Render aligned hourly spreads and check settlement against the spot close proxy."""
import csv
import io
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from experiments.btc_dated_futures import EXPIRY, ROOT


def main():
    with (ROOT / "aligned.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    dates = [datetime.fromisoformat(row["utc"]) for row in rows]
    fig, axes = plt.subplots(2, 1, sharex=True, figsize=(9, 6), layout="constrained")
    for ax, columns in zip(axes, (("basis",), ("gross", "net25"))):
        for column in columns:
            ax.plot(dates, [float(r[column]) for r in rows], lw=0.75, label=column)
        ax.axhline(0, color="black", lw=0.7)
        ax.set_ylabel("USDT per BTC")
        ax.legend()
    axes[0].set_title("BTCUSDT June 2025 delivery | hourly close comparison")
    axes[1].set_xlabel("2025 (UTC) | 5% financing, net25 includes 25 bp costs")
    dest = Path("01_Forward_Pricing_and_Arbitrage/figures")
    dest.mkdir(exist_ok=True)
    fig.savefig(dest / "basis_and_carry.png", dpi=150)
    plt.close(fig)
    url = "https://fapi.binance.com/futures/data/delivery-price?pair=BTCUSDT"
    with urlopen(url, timeout=20) as response:
        settlements = json.load(response)
    price = float(next(x["deliveryPrice"] for x in settlements if datetime.fromtimestamp(x["deliveryTime"] / 1000, timezone.utc).date() == datetime.fromtimestamp(EXPIRY, timezone.utc).date()))
    with ZipFile(ROOT / "BTCUSDT-1h-2025-06.zip") as archive:
        with archive.open(archive.namelist()[0]) as stream:
            spot = next(float(r[4]) for r in csv.reader(io.TextIOWrapper(stream))
                        if int(r[0]) // 1000000 + 3600 == EXPIRY)
    print(f"Official settlement {price:.2f}, spot close proxy {spot:.2f}, residual {spot-price:.2f}")


if __name__ == "__main__":
    main()

