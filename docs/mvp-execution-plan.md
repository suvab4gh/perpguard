# PerpGuard MVP Execution Plan

Date: 2026-04-11

This document turns the whitepaper into execution steps based on the current repository state.

## 1) Implementation Checklist Mapped To Repository Folders

### Root
- [ ] Add workspace task runners for local development.
- [ ] Add environment variable templates for all services.
- [ ] Add monorepo contribution and local run instructions.

### apps/web
- [ ] Initialize Next.js + TypeScript + Tailwind project.
- [ ] Add Solana wallet adapter setup (Phantom and Solflare).
- [ ] Build pages:
  - [ ] Landing page
  - [ ] App dashboard
  - [ ] Deposit/withdraw form
  - [ ] History page
- [ ] Add API client for hedge-bot endpoints.
- [ ] Add polling hooks for positions, pnl, and hedge ratio.
- [ ] Add risk status components (oracle health, hedge drift, margin warning).

### programs/perpguard
- [ ] Initialize Anchor program scaffold.
- [ ] Define state accounts:
  - [ ] VaultState
  - [ ] UserPosition
- [ ] Implement instructions:
  - [ ] initialize
  - [ ] deposit
  - [ ] withdraw
  - [ ] update_delta (keeper authority only)
  - [ ] set_pause
- [ ] Implement SPL LP token custody account handling.
- [ ] Add events:
  - [ ] DepositEvent
  - [ ] WithdrawEvent
  - [ ] DeltaUpdatedEvent
- [ ] Add unit tests for happy path and paused-state failures.

### services/hedge-bot
- [ ] Initialize Python 3.12 project with FastAPI.
- [ ] Add modules:
  - [ ] ingestors (vault events, oracle prices)
  - [ ] risk (delta engine, drift checks, risk guard)
  - [ ] execution (Pacifica adapter)
  - [ ] api (read-only endpoints)
  - [ ] storage (lightweight persistent state)
- [ ] Implement delta calculation for 50/50 constant product pool.
- [ ] Implement threshold rebalance logic.
- [ ] Implement Pacifica execution adapter with retries and error handling.
- [ ] Add risk controls:
  - [ ] leverage cap
  - [ ] stale/confidence oracle checks
  - [ ] daily funding/loss guard
- [ ] Expose endpoints:
  - [ ] GET /health
  - [ ] GET /positions/{wallet}
  - [ ] GET /pnl/{wallet}
  - [ ] GET /hedge-ratio/{wallet}
  - [ ] GET /stats
  - [ ] GET /history/{wallet}

### shared/schemas
- [ ] Create canonical JSON schemas for API responses.
- [ ] Create event payload schemas consumed by web and bot.
- [ ] Add versioning strategy for schema changes.

### docs
- [ ] Keep architecture and hedging docs as source-of-truth references.
- [ ] Add API contract doc synchronized with shared/schemas.
- [ ] Add operations runbook for incidents and pause procedures.

## 2) Concrete MVP Build Plan With Exact Tasks For Today

Goal for today: create a running end-to-end vertical slice that can be demoed with mocked trading execution and real frontend/backend integration.

### Today Sprint (8-10 hours)

1. Foundation setup (1.5h)
- Create web project scaffold in apps/web.
- Create hedge-bot FastAPI scaffold in services/hedge-bot.
- Create shared schema files in shared/schemas.
- Define local env files and defaults.

2. Backend first usable API (2h)
- Implement GET /health.
- Implement GET /positions/{wallet}, GET /pnl/{wallet}, GET /hedge-ratio/{wallet}, GET /stats using mock in-memory state.
- Add deterministic sample position data for one wallet.

3. Frontend integration (2h)
- Build dashboard shell and wallet connect.
- Render position cards and pnl widgets from backend APIs.
- Add auto-refresh polling every 10s.

4. Delta/rebalance simulation engine (1.5h)
- Add delta math module from hedging design assumptions.
- Add drift threshold logic and simulated rebalance events.
- Feed simulated updates into API responses.

5. Program interface stub (1h)
- Add Anchor IDL placeholder and client interface contracts.
- Define expected instruction and account shapes so web and bot are aligned.

6. Demo hardening (1h)
- Add error states in frontend.
- Add backend logging and input validation.
- Smoke test full flow: dashboard loads, wallet connects, metrics update over time.

### End-of-day acceptance criteria
- Web app runs locally and shows live-updating metrics.
- Hedge-bot API runs locally and serves all MVP read endpoints.
- Shared schemas exist and are consumed by both services.
- Rebalance simulation visibly changes hedge ratio and pnl values over time.
- A single command sequence for local demo is documented.

## 3) Gap Analysis: Whitepaper vs Current Codebase

Current repository status is documentation-only plus skill configuration. No executable product modules are implemented yet.

### Architecture coverage
- Whitepaper: Full 4-layer architecture (vault program, keeper, perps exchange integration, dashboard).
- Current: Architecture documented but no implementation files for those layers.
- Gap level: Critical.

### Smart contract layer
- Whitepaper: Account model, instructions, event-driven keeper integration, pause controls.
- Current: programs/perpguard contains only a README.
- Gap level: Critical.

### Keeper and Pacifica integration
- Whitepaper: Position monitor, oracle subscription, delta engine, scheduler, risk guard, Pacifica client.
- Current: services/hedge-bot contains only a README.
- Gap level: Critical.

### Frontend and wallet UX
- Whitepaper: Landing, dashboard, history, wallet flow, API polling.
- Current: apps/web contains only a README.
- Gap level: Critical.

### Shared contracts and interoperability
- Whitepaper: Clear event and API payload contracts implied across layers.
- Current: shared/schemas contains only a README and no schemas.
- Gap level: High.

### Risk management implementation
- Whitepaper: Leverage caps, oracle confidence filters, stale feed checks, failure handling.
- Current: No code-level risk controls exist yet.
- Gap level: Critical.

### AI-assisted rebalancing
- Whitepaper: Optional, bounded token-cost decision layer in ambiguous drift zone.
- Current: No implementation.
- Gap level: Medium for MVP, High for full whitepaper parity.

### Testing and observability
- Whitepaper: Implies anchor tests, backend reliability guards, latency and drift metrics.
- Current: No test suites, no monitoring, no logs framework.
- Gap level: High.

## Recommended Sequencing

1. Build a mock end-to-end vertical slice first (web + backend + schemas).
2. Implement real keeper math and risk guard next.
3. Add Anchor vault interfaces and local test flows.
4. Integrate Pacifica testnet execution behind feature flags.
5. Add production-grade observability and hardening.

## Definition of MVP Done

- User can connect wallet and view strategy metrics.
- User can simulate deposit/withdraw effects in UI.
- Keeper computes target hedge and applies threshold rebalance in simulation.
- API and UI remain synchronized through shared schemas.
- Demo is stable enough for judges to understand value, safety, and architecture.
