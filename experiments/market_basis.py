"""Indicative Deribit index versus dated future; private local snapshot only."""
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen

from experiments.forward import fair_forward

BASE = "https://www.deribit.com/api/v2/public/"


def fetch(endpoint):
    with urlopen(BASE + endpoint, timeout=20) as response:
        return json.load(response)["result"]


def main():
    metadata = fetch("get_instruments?currency=BTC&kind=future&expired=false")
    now = datetime.now(timezone.utc).timestamp() * 1000
    candidates = [c for c in metadata if c["expiration_timestamp"] > now + 7 * 86400000
                  and c["settlement_period"] != "perpetual" and c["instrument_name"].startswith("BTC-")]
    contract = min(candidates, key=lambda c: c["expiration_timestamp"])
    name = contract["instrument_name"]
    quote = fetch("ticker?instrument_name=" + name)
    days = (contract["expiration_timestamp"] - quote["timestamp"]) / 86400000
    if days <= 0 or quote["best_bid_price"] <= 0:
        raise ValueError("Expected live bid and positive remaining maturity")
    index = quote["index_price"]
    fair = fair_forward(index, 0.05, days)
    snapshot = dict(source=BASE, retrieved_utc=datetime.now(timezone.utc).isoformat(),
                    contract=contract, ticker=quote)
    path = Path("data") / f"{name}-{quote['timestamp']}.json"
    path.write_text(json.dumps(snapshot, indent=2), encoding="utf-8")
    print(f"{name} timestamp_ms={quote['timestamp']} days={days:.4f} "
          f"index={index:.2f} bid={quote['best_bid_price']:.2f} fair={fair:.2f} "
          f"bid_minus_model={quote['best_bid_price'] - fair:.2f} USD/BTC")


if __name__ == "__main__":
    main()
