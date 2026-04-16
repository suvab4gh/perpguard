export type PositionResponse = {
  wallet: string;
  lp_amount: number;
  hedge_size: number;
  delta: number;
  entry_price: number;
  current_price: number;
};

export type PnlResponse = {
  wallet: string;
  lp_pnl: number;
  hedge_pnl: number;
  net_pnl: number;
  il_saved: number;
  funding_paid: number;
};

export type HedgeRatioResponse = {
  wallet: string;
  ratio: number;
  drift: number;
  next_rebalance_est: string;
};

export type StatsResponse = {
  total_tvl: number;
  avg_il_protection: number;
  num_users: number;
  total_il_saved: number;
};

export type HistoryEvent = {
  ts: string;
  event: string;
  delta_change: number;
  tx_hash: string;
};

export type HealthResponse = {
  ok: boolean;
  service: string;
  paused: boolean;
  timestamp: string;
};

const API_BASE = process.env.NEXT_PUBLIC_BOT_API_URL ?? "http://localhost:8000";

async function getJson<T>(path: string): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, { cache: "no-store" });
  if (!response.ok) {
    throw new Error(`Request failed for ${path}: ${response.status}`);
  }
  return (await response.json()) as T;
}

async function postJson<T>(path: string, body: unknown): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    method: "POST",
    headers: {
      "content-type": "application/json",
    },
    body: JSON.stringify(body),
  });

  if (!response.ok) {
    throw new Error(`Request failed for ${path}: ${response.status}`);
  }

  return (await response.json()) as T;
}

export function fetchPosition(wallet: string) {
  return getJson<PositionResponse>(`/positions/${wallet}`);
}

export function fetchPnl(wallet: string) {
  return getJson<PnlResponse>(`/pnl/${wallet}`);
}

export function fetchHedgeRatio(wallet: string) {
  return getJson<HedgeRatioResponse>(`/hedge-ratio/${wallet}`);
}

export function fetchStats() {
  return getJson<StatsResponse>("/stats");
}

export function fetchHistory(wallet: string) {
  return getJson<HistoryEvent[]>(`/history/${wallet}`);
}

export function fetchHealth() {
  return getJson<HealthResponse>("/health");
}

export function simulateDeposit(wallet: string, lpAmount: number) {
  return postJson<{ status: string }>("/simulate/deposit", { wallet, lp_amount: lpAmount });
}

export function setPause(paused: boolean) {
  return postJson<{ paused: boolean }>("/admin/pause", { paused });
}
