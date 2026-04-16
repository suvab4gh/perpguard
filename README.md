# PerpGuard

PerpGuard is an auto-hedging vault for AMM liquidity providers. Users deposit LP exposure, and the system opens offsetting perpetual positions to reduce directional risk and soften impermanent loss.

## Problem

LPs on Solana AMMs like Raydium and Orca earn fees, but they are exposed to impermanent loss when asset prices move apart. In practice that means LP returns can lag a simple buy-and-hold strategy during volatile markets.

## Solution

PerpGuard combines three layers:

1. A Solana vault program that accepts LP deposits and tracks each user's share.
2. A hedge bot that estimates the vault's net delta and opens opposite perpetual positions on Pacifica.
3. A frontend dashboard that makes the system understandable, auditable, and easy to use.

## Repository Layout

```text
apps/
  web/                Next.js frontend
docs/
  architecture.md     System architecture and request flows
  hedging-design.md   LP math, delta estimation, and rebalance logic
programs/
  perpguard/          Solana / Anchor vault program
services/
  hedge-bot/          Python service for Pacifica integration
shared/
  schemas/            Shared API and event contracts
```

## System Overview

```mermaid
flowchart LR
    U["User"] --> W["Next.js App"]
    W --> V["Vault Program (Solana / Anchor)"]
    V --> E["Vault Events"]
    E --> B["Hedge Bot (FastAPI + Pacifica SDK)"]
    B --> P["Pacifica Perps"]
    B --> O["Oracle Prices (Pyth / Switchboard)"]
    B --> A["Position API"]
    A --> W
```

## Core Product Flows

### Deposit

1. User connects wallet in the web app.
2. User deposits LP tokens into the vault program.
3. The vault mints vault shares and emits a position update event.
4. The hedge bot recalculates exposure and opens or adjusts the Pacifica hedge.

### Rebalance

1. Oracle price or vault balance changes are detected.
2. The hedge bot computes target delta.
3. If the deviation from the current hedge is above threshold, the bot submits hedge orders.
4. The API stores updated hedge state for the dashboard.

### Withdraw

1. User burns vault shares to withdraw LP exposure.
2. The hedge bot reduces hedge notional to match the smaller vault exposure.
3. The dashboard updates realized PnL and protection metrics.

## Suggested Build Order

1. Implement the vault program state model and deposit / withdraw instructions.
2. Finalize LP exposure math for the first supported pool type.
3. Build the hedge bot with a simulator first, then wire in Pacifica testnet.
4. Expose position and health endpoints for the frontend.
5. Build the dashboard once the API contract is stable.

## Immediate Milestones

- Foundation: repo scaffold, architecture docs, and initial APIs.
- On-chain: vault deposit / withdraw and position state.
- Off-chain: delta engine, rebalance policy, and Pacifica execution.
- UX: wallet connect, vault actions, and IL-protection dashboard.

## Assumptions

- The first version targets standard 50/50 LP exposure before concentrated liquidity.
- Pacifica integration details follow the hackathon docs and testnet access described in the project brief.
- The hedge engine optimizes for delta neutrality first, with funding-rate optimization added later.

## Next Recommended Tasks

- Define Anchor accounts and instruction interfaces in `programs/perpguard`.
- Create the hedge bot service skeleton and API schema in `services/hedge-bot`.
- Start the frontend with a dashboard shell in `apps/web`.

