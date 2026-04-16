"use client";

import { useEffect, useMemo, useState } from "react";
import { WalletMultiButton } from "@solana/wallet-adapter-react-ui";
import { useWallet } from "@solana/wallet-adapter-react";

import {
  fetchHealth,
  fetchHedgeRatio,
  fetchHistory,
  fetchPnl,
  fetchPosition,
  fetchStats,
  setPause,
  simulateDeposit,
  HealthResponse,
  HedgeRatioResponse,
  HistoryEvent,
  PnlResponse,
  PositionResponse,
  StatsResponse,
} from "@/lib/api";

function value(valueNum: number, digits = 2) {
  return new Intl.NumberFormat("en-US", {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  }).format(valueNum);
}

export function DashboardShell() {
  const { publicKey } = useWallet();
  const wallet = publicKey?.toBase58() ?? process.env.NEXT_PUBLIC_DEMO_WALLET ?? "DemoWallet1111111111111111111111111111111";

  const [position, setPosition] = useState<PositionResponse | null>(null);
  const [pnl, setPnl] = useState<PnlResponse | null>(null);
  const [hedge, setHedge] = useState<HedgeRatioResponse | null>(null);
  const [stats, setStats] = useState<StatsResponse | null>(null);
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [history, setHistory] = useState<HistoryEvent[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string>("");

  useEffect(() => {
    let cancelled = false;

    const load = async () => {
      try {
        const [positionData, pnlData, hedgeData, statsData, historyData, healthData] = await Promise.all([
          fetchPosition(wallet),
          fetchPnl(wallet),
          fetchHedgeRatio(wallet),
          fetchStats(),
          fetchHistory(wallet),
          fetchHealth(),
        ]);

        if (cancelled) return;

        setPosition(positionData);
        setPnl(pnlData);
        setHedge(hedgeData);
        setStats(statsData);
        setHistory(historyData);
        setHealth(healthData);
        setError("");
      } catch (err) {
        if (cancelled) return;
        setError(err instanceof Error ? err.message : "Failed to load dashboard data");
      }
    };

    load();
    const id = setInterval(load, 10000);

    return () => {
      cancelled = true;
      clearInterval(id);
    };
  }, [wallet]);

  const deltaTone = useMemo(() => {
    if (!position || !hedge) return "calm";
    return Math.abs(hedge.drift) > 0.1 ? "warn" : "calm";
  }, [position, hedge]);

  const refresh = async () => {
    const [positionData, pnlData, hedgeData, statsData, historyData, healthData] = await Promise.all([
      fetchPosition(wallet),
      fetchPnl(wallet),
      fetchHedgeRatio(wallet),
      fetchStats(),
      fetchHistory(wallet),
      fetchHealth(),
    ]);
    setPosition(positionData);
    setPnl(pnlData);
    setHedge(hedgeData);
    setStats(statsData);
    setHistory(historyData);
    setHealth(healthData);
  };

  const handleDeposit = async () => {
    setBusy(true);
    setError("");
    try {
      await simulateDeposit(wallet, 100);
      await refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to simulate deposit");
    } finally {
      setBusy(false);
    }
  };

  const handlePauseToggle = async () => {
    setBusy(true);
    setError("");
    try {
      await setPause(!(health?.paused ?? false));
      await refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to update pause state");
    } finally {
      setBusy(false);
    }
  };

  return (
    <main className="pg-root">
      <section className="pg-hero">
        <p className="pg-kicker">PerpGuard // Auto-Hedging Vault</p>
        <h1>Delta-Neutral LP Control Room</h1>
        <p className="pg-sub">Live strategy telemetry for LP exposure, hedge drift, and impermanent-loss protection.</p>
        <div className="pg-actions">
          <WalletMultiButton />
          <button className="pg-btn" disabled={busy} onClick={handleDeposit}>Sim Deposit +100 LP</button>
          <button className="pg-btn pg-btn-alt" disabled={busy} onClick={handlePauseToggle}>
            {health?.paused ? "Unpause Hedge Bot" : "Pause Hedge Bot"}
          </button>
          <p className="pg-wallet">Viewing: {wallet.slice(0, 8)}...{wallet.slice(-6)}</p>
        </div>
        <p className={`pg-safety ${health?.paused ? "pg-safety-stop" : ""}`}>
          Safety Status: {health?.paused ? "Paused (orders blocked)" : "Live"}
        </p>
      </section>

      {error ? <div className="pg-error">{error}</div> : null}

      <section className="pg-grid">
        <article className="pg-card">
          <h2>Vault TVL</h2>
          <p className="pg-value">${stats ? value(stats.total_tvl, 0) : "..."}</p>
          <p className="pg-meta">Users: {stats?.num_users ?? "..."}</p>
        </article>

        <article className="pg-card">
          <h2>IL Protection</h2>
          <p className="pg-value">{stats ? `${value(stats.avg_il_protection * 100)}%` : "..."}</p>
          <p className="pg-meta">Saved: ${stats ? value(stats.total_il_saved, 0) : "..."}</p>
        </article>

        <article className="pg-card">
          <h2>Net PnL</h2>
          <p className="pg-value">{pnl ? `$${value(pnl.net_pnl)}` : "..."}</p>
          <p className="pg-meta">Funding: ${pnl ? value(pnl.funding_paid) : "..."}</p>
        </article>

        <article className={`pg-card ${deltaTone === "warn" ? "pg-warn" : ""}`}>
          <h2>Hedge Drift</h2>
          <p className="pg-value">{hedge ? `${value(hedge.drift * 100)}%` : "..."}</p>
          <p className="pg-meta">Next rebalance: {hedge?.next_rebalance_est ?? "..."}</p>
        </article>
      </section>

      <section className="pg-grid">
        <article className="pg-card pg-wide">
          <h2>Position Snapshot</h2>
          <div className="pg-rows">
            <div><span>LP Amount</span><strong>{position ? value(position.lp_amount, 4) : "..."}</strong></div>
            <div><span>Target Delta</span><strong>{position ? value(position.delta, 4) : "..."} SOL</strong></div>
            <div><span>Current Hedge</span><strong>{position ? value(position.hedge_size, 4) : "..."} SOL</strong></div>
            <div><span>Entry Price</span><strong>{position ? `$${value(position.entry_price)}` : "..."}</strong></div>
            <div><span>Current Price</span><strong>{position ? `$${value(position.current_price)}` : "..."}</strong></div>
            <div><span>IL Saved</span><strong>{pnl ? `$${value(pnl.il_saved)}` : "..."}</strong></div>
          </div>
        </article>

        <article className="pg-card pg-wide">
          <h2>Execution History</h2>
          <div className="pg-history">
            {history.length === 0 ? <p>No events yet</p> : null}
            {history.slice(0, 6).map((event) => (
              <div key={event.tx_hash} className="pg-history-item">
                <strong>{event.event}</strong>
                <span>{event.delta_change >= 0 ? "+" : ""}{value(event.delta_change, 4)} delta</span>
                <span>{new Date(event.ts).toLocaleTimeString()}</span>
              </div>
            ))}
          </div>
        </article>
      </section>
    </main>
  );
}
