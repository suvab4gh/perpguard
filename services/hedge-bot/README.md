# Hedge Bot Service

FastAPI scaffold for simulated hedge telemetry. This service currently exposes mocked endpoints for frontend integration.

Implemented now:

- In-memory position state with periodic simulation tick
- Delta and drift computation module
- Rebalance threshold behavior in simulation
- Read-only REST endpoints consumed by `apps/web`

Project modules:

- `app/models`
- `app/storage`

## Endpoints

- `GET /health`
- `GET /positions/{wallet}`
- `GET /pnl/{wallet}`
- `GET /hedge-ratio/{wallet}`
- `GET /stats`
- `GET /history/{wallet}`
- `POST /simulate/deposit`
- `POST /admin/pause`

Safety and demo controls:

- `POST /admin/pause` toggles a global pause switch.
- While paused, deposits are accepted but rebalance orders are blocked.
- `GET /health` reports pause state used by the frontend safety banner.

## Run locally

1. Create/activate venv (already scaffolded as `.venv`):
	`.\.venv\Scripts\Activate.ps1`
2. Install dependencies if needed:
	`pip install -r requirements.txt`
3. Start API server:
	`uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`

Default API URL: `http://localhost:8000`

