from datetime import datetime, timezone

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.models.schemas import (
    DepositRequest,
    HedgeRatioResponse,
    HistoryEvent,
    PauseRequest,
    PnlResponse,
    PositionResponse,
    StatsResponse,
)
from app.storage.state import state

app = FastAPI(title="PerpGuard Hedge Bot", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict:
    safety = state.safety()
    return {
        "ok": True,
        "service": "hedge-bot",
        "paused": safety["paused"],
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.get("/positions/{wallet}", response_model=PositionResponse)
def get_position(wallet: str) -> PositionResponse:
    return PositionResponse(**state.position(wallet))


@app.get("/pnl/{wallet}", response_model=PnlResponse)
def get_pnl(wallet: str) -> PnlResponse:
    return PnlResponse(**state.pnl(wallet))


@app.get("/hedge-ratio/{wallet}", response_model=HedgeRatioResponse)
def get_hedge_ratio(wallet: str) -> HedgeRatioResponse:
    return HedgeRatioResponse(**state.hedge_ratio(wallet))


@app.get("/stats", response_model=StatsResponse)
def get_stats() -> StatsResponse:
    return StatsResponse(**state.stats())


@app.get("/history/{wallet}", response_model=list[HistoryEvent])
def get_history(wallet: str) -> list[HistoryEvent]:
    return [HistoryEvent(**item) for item in state.history(wallet)]


@app.post("/simulate/deposit")
def simulate_deposit(request: DepositRequest) -> dict:
    return state.deposit(request.wallet, request.lp_amount)


@app.post("/admin/pause")
def admin_pause(request: PauseRequest) -> dict:
    return state.set_paused(request.paused)
