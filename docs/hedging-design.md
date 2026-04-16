# Hedging Design

## Objective

PerpGuard aims to reduce the directional risk of an LP position by shorting the LP's effective base-asset exposure on Pacifica perpetuals.

For the first MVP, assume:

- A standard constant-product 50/50 pool.
- Base asset `X` and quote asset `Y`.
- Quote asset is the accounting unit, such as USDC.

## Impermanent Loss

Let:

- `P0` be the initial base price in quote terms.
- `P1` be the current base price.
- `r = P1 / P0`.

For a 50/50 constant-product pool, the LP portfolio's value relative to holding the assets outside the pool is:

`LP_vs_HODL(r) = 2 * sqrt(r) / (1 + r)`

Impermanent loss is:

`IL(r) = LP_vs_HODL(r) - 1`

Loss magnitude is often shown as:

`IL_loss_pct(r) = 1 - 2 * sqrt(r) / (1 + r)`

Examples:

- If price doubles, `r = 2`, loss magnitude is about `5.72%`.
- If price halves, `r = 0.5`, loss magnitude is also about `5.72%`.

## LP Delta

In a constant-product pool:

- `x * y = k`
- `y = x * P`

Solving for reserves at price `P`:

- `x = sqrt(k / P)`
- `y = sqrt(k * P)`

The LP position value in quote terms is:

`V(P) = xP + y = 2 * sqrt(kP)`

Differentiate with respect to `P`:

`dV/dP = sqrt(k / P) = x`

That means the LP's delta in base units equals the current base reserve amount:

`delta_base = x`

Equivalently:

`delta_base = V / (2P)`

## Hedge Rule

To neutralize directional exposure:

- If the vault holds `delta_base > 0`, short `delta_base` units on Pacifica.
- If users withdraw and `delta_base` falls, reduce the short.
- If the vault is paused or exposure falls near zero, close the hedge.

Target hedge:

`target_perp_base = -delta_base * hedge_ratio`

Where:

- `hedge_ratio = 1.0` for full delta hedge.
- `hedge_ratio < 1.0` if partial hedging is desired later.

## Rebalance Logic

Rebalance when one of these conditions is met:

1. Absolute drift exceeds threshold:
   `abs(target_perp_base - current_perp_base) / max(abs(target_perp_base), epsilon) > threshold`
2. A deposit or withdrawal changes vault exposure materially.
3. Oracle price moves by more than a configured percentage.
4. Risk checks indicate leverage or health has moved outside limits.

Suggested MVP defaults:

- `hedge_ratio = 1.0`
- `rebalance_threshold = 10%`
- `max_leverage = 3x`
- `price_trigger = 2%`

## Risk Controls

### Leverage Cap

Keep total perp notional under:

`max_perp_notional <= vault_equity * max_leverage`

### Order Sizing

- Prefer smaller corrective orders over a single oversized adjustment in thin markets.
- Enforce slippage limits and reject orders when market conditions are poor.

### Health Monitoring

Pause new hedges if:

- Oracle data is stale.
- Margin health breaches threshold.
- Pacifica execution returns repeated failures.

## Metrics to Show in the Dashboard

- LP spot value
- Current hedge size
- Net delta after hedging
- Estimated IL saved versus unhedged LP
- Funding paid or received
- Strategy PnL

## Notes for Later Versions

The delta formula above is exact for a basic constant-product 50/50 LP. Later versions may support:

- Concentrated liquidity positions
- Multi-asset vaults
- Funding-aware hedge optimization
- Dynamic hedge ratios based on volatility or user risk appetite

Each of those requires a more detailed exposure model than the MVP.

