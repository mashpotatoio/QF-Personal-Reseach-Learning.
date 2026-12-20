from math import exp, isfinite


def fair_forward(spot, rate, days):
    """USD/BTC under continuous annual financing and ACT/365."""
    if not all(map(isfinite, (spot, rate, days))) or spot <= 0 or days < 0:
        raise ValueError("Expected finite inputs, positive spot and nonnegative days")
    return spot * exp(rate * days / 365)


if __name__ == "__main__":
    print("Synthetic one-BTC position, spot 60000 USD, delivery 62000 USD, rate 5%")
    print("days,fair_usd_per_btc,gross_expiry_spread_usd")
    for days in (0, 30, 90, 180):
        fair = fair_forward(60000, 0.05, days)
        print(f"{days},{fair:.2f},{62000 - fair:.2f}")
