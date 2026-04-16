from datetime import datetime, timedelta, timezone
from typing import Any

from app.risk.delta_engine import compute_delta, compute_drift


class InMemoryState:
    def __init__(self) -> None:
        now = datetime.now(timezone.utc)
        self.rebalance_threshold = 0.10
        self.paused = False
        self.wallets: dict[str, dict[str, float]] = {
            "DemoWallet1111111111111111111111111111111": {
                "lp_amount": 1200.0,
                "entry_price": 172.0,
                "current_price": 180.0,
                "hedge_size": 88.0,
                "funding_paid": 14.25,
                "last_tick_ts": now.timestamp(),
            }
        }
        self.total_tvl = 240_000.0
        self.avg_il_protection = 0.84
        self.num_users = 12
        self.total_il_saved = 18_420.0
        self.history_by_wallet: dict[str, list[dict[str, Any]]] = {
            "DemoWallet1111111111111111111111111111111": [
                {
                    "ts": now.isoformat(),
                    "event": "deposit",
                    "delta_change": 3.62,
                    "tx_hash": "simulated-tx-000",
                },
                {
                    "ts": now.isoformat(),
                    "event": "rebalance_order_placed",
                    "delta_change": -1.28,
                    "tx_hash": "simulated-tx-001",
                },
            ]
        }

    def _wallet(self, wallet: str) -> dict[str, float]:
        if wallet not in self.wallets:
            now = datetime.now(timezone.utc)
            self.wallets[wallet] = {
                "lp_amount": 600.0,
                "entry_price": 172.0,
                "current_price": 180.0,
                "hedge_size": 0.0,
                "funding_paid": 0.0,
                "last_tick_ts": now.timestamp(),
            }
            self.history_by_wallet[wallet] = []
            self.num_users += 1
        return self.wallets[wallet]

    def _add_history(self, wallet: str, event: str, delta_change: float) -> None:
        self.history_by_wallet.setdefault(wallet, []).insert(
            0,
            {
                "ts": datetime.now(timezone.utc).isoformat(),
                "event": event,
                "delta_change": round(delta_change, 4),
                "tx_hash": f"simulated-{event}-{int(datetime.now(timezone.utc).timestamp())}",
            },
        )
        self.history_by_wallet[wallet] = self.history_by_wallet[wallet][:20]

    def tick(self, wallet: str) -> None:
        row = self._wallet(wallet)
        now = datetime.now(timezone.utc)
        last_tick = datetime.fromtimestamp(row["last_tick_ts"], tz=timezone.utc)
        if now - last_tick < timedelta(seconds=10):
            return

        row["current_price"] += 1.2
        if row["current_price"] > 192:
            row["current_price"] = 178.0

        target = compute_delta(row["lp_amount"], row["current_price"])
        drift = compute_drift(target, row["hedge_size"])

        if (not self.paused) and drift > self.rebalance_threshold:
            delta_change = target - row["hedge_size"]
            row["hedge_size"] = target
            self._add_history(wallet, "rebalance_order_placed", delta_change)

        row["last_tick_ts"] = now.timestamp()

    def set_paused(self, paused: bool) -> dict[str, bool]:
        self.paused = paused
        return {"paused": self.paused}

    def safety(self) -> dict[str, bool]:
        return {"paused": self.paused}

    def deposit(self, wallet: str, lp_amount: float) -> dict[str, str]:
        row = self._wallet(wallet)
        lp_amount = max(0.0, lp_amount)
        row["lp_amount"] += lp_amount
        self.total_tvl += lp_amount * row["current_price"] * 0.5
        self._add_history(wallet, "deposit", lp_amount)

        target = compute_delta(row["lp_amount"], row["current_price"])
        drift = compute_drift(target, row["hedge_size"])
        if (not self.paused) and drift > self.rebalance_threshold:
            delta_change = target - row["hedge_size"]
            row["hedge_size"] = target
            self._add_history(wallet, "rebalance_order_placed", delta_change)

        return {"status": "ok"}

    def position(self, wallet: str) -> dict[str, float | str]:
        self.tick(wallet)
        row = self._wallet(wallet)
        delta = compute_delta(row["lp_amount"], row["current_price"])
        return {
            "wallet": wallet,
            "lp_amount": row["lp_amount"],
            "hedge_size": row["hedge_size"],
            "delta": delta,
            "entry_price": row["entry_price"],
            "current_price": row["current_price"],
        }

    def pnl(self, wallet: str) -> dict[str, float | str]:
        self.tick(wallet)
        row = self._wallet(wallet)
        delta = compute_delta(row["lp_amount"], row["current_price"])
        lp_pnl = (row["current_price"] - row["entry_price"]) * delta * 0.42
        hedge_pnl = (row["entry_price"] - row["current_price"]) * row["hedge_size"] * 0.38
        net_pnl = lp_pnl + hedge_pnl - row["funding_paid"]
        il_saved = max(0.0, abs(hedge_pnl) * 0.55)

        return {
            "wallet": wallet,
            "lp_pnl": round(lp_pnl, 2),
            "hedge_pnl": round(hedge_pnl, 2),
            "net_pnl": round(net_pnl, 2),
            "il_saved": round(il_saved, 2),
            "funding_paid": row["funding_paid"],
        }

    def hedge_ratio(self, wallet: str) -> dict[str, float | str]:
        self.tick(wallet)
        row = self._wallet(wallet)
        delta = compute_delta(row["lp_amount"], row["current_price"])
        ratio = 0.0 if delta == 0 else row["hedge_size"] / delta
        drift = compute_drift(delta, row["hedge_size"])
        if self.paused:
            next_est = "paused"
        else:
            next_est = "now" if drift > self.rebalance_threshold else "within 10 minutes"

        return {
            "wallet": wallet,
            "ratio": round(ratio, 4),
            "drift": round(drift, 4),
            "next_rebalance_est": next_est,
        }

    def history(self, wallet: str) -> list[dict[str, Any]]:
        self.tick(wallet)
        self._wallet(wallet)
        return self.history_by_wallet.get(wallet, [])

    def stats(self) -> dict[str, float | int]:
        return {
            "total_tvl": round(self.total_tvl, 2),
            "avg_il_protection": self.avg_il_protection,
            "num_users": self.num_users,
            "total_il_saved": self.total_il_saved,
        }


state = InMemoryState()
