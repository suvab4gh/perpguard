# PerpGuard Architecture

## Goal

Build an automated vault that turns LP exposure into a managed strategy:

- Keep LP capital in the AMM to earn fees.
- Neutralize directional exposure with Pacifica perpetuals.
- Rebalance automatically when exposure drifts.
- Expose state clearly to users and judges.

## Components

### 1. Vault Program

Responsibilities:

- Accept LP token deposits.
- Mint and burn vault shares.
- Track total assets, total shares, and user positions.
- Emit events that external services can observe.

Suggested state:

- `Vault`
  - `authority`
  - `lp_mint`
  - `vault_lp_token_account`
  - `total_shares`
  - `total_lp_amount`
  - `hedge_market`
  - `rebalance_threshold_bps`
  - `max_leverage_bps`
  - `paused`
- `UserPosition`
  - `owner`
  - `vault`
  - `shares`
  - `deposited_lp_amount`
  - `cost_basis_quote`
  - `last_action_ts`

### 2. Hedge Bot

Responsibilities:

- Listen for vault deposits, withdrawals, and price changes.
- Estimate vault delta in base units and quote notional.
- Compare target hedge to current Pacifica position.
- Place, reduce, or close perp orders.
- Enforce leverage and health limits.

Suggested modules:

- `ingestors/`: vault events, oracle prices
- `risk/`: delta engine, rebalance policy, leverage guardrails
- `execution/`: Pacifica order adapter
- `api/`: FastAPI endpoints for dashboard data
- `storage/`: lightweight database or durable state snapshots

### 3. Oracle Layer

Responsibilities:

- Provide reliable spot prices for the LP pair.
- Trigger hedge recalculation when price moves are material.
- Feed simulation and historical analytics.

### 4. Frontend

Responsibilities:

- Show vault TVL, hedge ratio, PnL, and protection metrics.
- Support wallet connection and vault actions.
- Explain risk, automation status, and tradeoffs clearly.

## Data Flow

```mermaid
sequenceDiagram
    participant User
    participant Web
    participant Vault
    participant Bot
    participant Pacifica
    participant Oracle

    User->>Web: Deposit LP tokens
    Web->>Vault: deposit()
    Vault-->>Bot: Deposit event
    Oracle-->>Bot: Latest prices
    Bot->>Bot: Compute target delta
    Bot->>Pacifica: Open / adjust hedge
    Bot-->>Web: Updated position metrics
```

## Deployment Topology

### Solana

- Vault program deployed to devnet first.
- Program-derived addresses manage vault token custody.

### Backend

- FastAPI service runs on Railway or Render.
- Background workers monitor oracle prices and vault events.
- Optional Redis or Postgres stores snapshots and execution history.

### Frontend

- Next.js app deployed on Vercel.
- Reads wallet state client-side and position data from backend APIs.

## API Surface

Suggested REST endpoints:

- `GET /health`
- `GET /vault`
- `GET /vault/positions`
- `GET /vault/metrics`
- `GET /vault/users/{wallet}`
- `POST /rebalance/simulate`

## Operational Risks

### Hedge Drift

Cause:
LP exposure changes faster than the rebalance loop.

Mitigations:

- Price-based rebalance triggers.
- Maximum drift threshold.
- Emergency pause.

### Execution Slippage

Cause:
Market orders during fast moves can overshoot target size.

Mitigations:

- Slippage cap.
- Partial fills with retry logic.
- Market-liquidity checks before execution.

### Funding Costs

Cause:
Holding a perfect hedge can reduce net yield if funding turns against the position.

Mitigations:

- Surface funding cost transparently in UI.
- Add optional funding-aware rebalance policy in later versions.

### Oracle Risk

Cause:
Bad or stale prices can produce wrong hedge sizes.

Mitigations:

- Validate staleness.
- Require confidence thresholds.
- Fallback to pause on invalid data.

## MVP Scope

Keep the first version narrow:

- One LP pair, ideally a liquid 50/50 pool such as SOL/USDC.
- One perp market for hedge execution.
- Delta-neutral hedge only.
- Threshold-based rebalance, not continuous optimization.

This keeps the demo focused and makes success easier to prove.

