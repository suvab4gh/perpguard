from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_endpoint_reports_status() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    assert "paused" in body


def test_simulated_deposit_updates_position_and_history() -> None:
    wallet = "DemoWallet1111111111111111111111111111111"

    before = client.get(f"/positions/{wallet}").json()
    response = client.post("/simulate/deposit", json={"wallet": wallet, "lp_amount": 100})
    after = client.get(f"/positions/{wallet}").json()
    history = client.get(f"/history/{wallet}").json()

    assert response.status_code == 200
    assert after["lp_amount"] > before["lp_amount"]
    assert any(item["event"] == "deposit" for item in history)


def test_pause_blocks_new_rebalance_orders() -> None:
    wallet = "DemoWallet1111111111111111111111111111111"

    client.post("/admin/pause", json={"paused": True})
    before = client.get(f"/history/{wallet}").json()
    rebalance_count_before = sum(1 for item in before if item["event"] == "rebalance_order_placed")

    response = client.post("/simulate/deposit", json={"wallet": wallet, "lp_amount": 25})
    after = client.get(f"/history/{wallet}").json()
    rebalance_count_after = sum(1 for item in after if item["event"] == "rebalance_order_placed")

    client.post("/admin/pause", json={"paused": False})

    assert response.status_code == 200
    assert rebalance_count_after == rebalance_count_before
