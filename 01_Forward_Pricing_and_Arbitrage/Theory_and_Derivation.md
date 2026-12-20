# Financed replication

Buying one BTC for 60,000 borrowed USD incurs a maturity debt of 60,000 exp(0.05 × 90/365). Selling it under a forward for 62,000 USD leaves the delivery price less the debt. Under cash settlement the spot sale and short contract payoff sum to the delivery price if both use the same terminal price. Each maturity in the experiment represents a separate synthetic contract.

## Replication and terminal accounting

Let S be the initial spot, F the quoted delivery price, r the continuously compounded annual funding rate and t the ACT/365 time to delivery. A long spot funded by borrowing S has terminal debt S exp(rt). Adding a short physically delivered forward fixes the liquidation proceeds at F. Entry is self-financing, so frictionless replication at a common borrowing and lending rate requires F = S exp(rt). A positive excess can be locked by buying spot and selling the forward under these assumptions. Reversing the trade for a negative excess additionally requires asset borrowing and short-sale feasibility.

With linear cash settlement against I, the short receives F − I. Liquidating spot at L yields terminal wealth F − S exp(rt) + L − I before fees. Subtract financed entry commissions and terminal commissions exactly once. Changing the spot sale proxy from L to V changes net wealth by (V − L)(1 − spot exit fee rate). This identity reconciles the final-close and VWAP calculations across all entry dates sharing a delivery. Futures margin cash flows, borrowing constraints, quote latency and market impact can break the simplified replication.
