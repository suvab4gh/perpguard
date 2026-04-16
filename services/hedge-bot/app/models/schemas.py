from pydantic import BaseModel


class PositionResponse(BaseModel):
    wallet: str
    lp_amount: float
    hedge_size: float
    delta: float
    entry_price: float
    current_price: float


class PnlResponse(BaseModel):
    wallet: str
    lp_pnl: float
    hedge_pnl: float
    net_pnl: float
    il_saved: float
    funding_paid: float


class HedgeRatioResponse(BaseModel):
    wallet: str
    ratio: float
    drift: float
    next_rebalance_est: str


class StatsResponse(BaseModel):
    total_tvl: float
    avg_il_protection: float
    num_users: int
    total_il_saved: float


class HistoryEvent(BaseModel):
    ts: str
    event: str
    delta_change: float
    tx_hash: str


class DepositRequest(BaseModel):
    wallet: str
    lp_amount: float


class PauseRequest(BaseModel):
    paused: bool
