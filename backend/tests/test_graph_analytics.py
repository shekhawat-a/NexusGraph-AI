"""Offline tests for graph analytics + API surface. No keys, no network."""
from fastapi.testclient import TestClient

from app.services.graph_engine import (
    build_investigation_graph,
    detect_mules,
    export_graph_for_ui,
    generate_freeze_list,
    rank_suspects,
)


def _bank_logs():
    # A -> M -> B/C/D pass-through pattern (classic mule shape), synthetic.
    rows = []
    for src in ["A1", "A2", "A3"]:
        rows.append({"from_account": src, "to_account": "M", "amount": 100000})
    for dst in ["B", "C", "D"]:
        rows.append({"from_account": "M", "to_account": dst, "amount": 99000})
    return rows


def _graph():
    return build_investigation_graph({}, {}, _bank_logs())


def test_graph_builds_nodes_and_edges():
    ui = export_graph_for_ui(_graph())
    assert ui["nodes"] and ui["edges"]


def test_mule_detection_flags_passthrough_account():
    mules = detect_mules(_graph(), min_in_degree=2, min_out_degree=2, min_pass_through=0.7)
    assert any("M" in str(m) for m in mules)


def test_freeze_list_sorted_by_throughput():
    freeze = generate_freeze_list(_graph())
    assert freeze
    amounts = [float(f.get("total_throughput", f.get("throughput", 0)) or 0) for f in freeze]
    assert amounts == sorted(amounts, reverse=True)


def test_suspect_ranking_returns_entries():
    suspects = rank_suspects(_graph(), top_n=5)
    assert isinstance(suspects, list)


def test_health_endpoint():
    from main import app
    client = TestClient(app)
    r = client.get("/health")
    assert r.status_code == 200 and r.json()["status"] == "ok"


def test_cors_is_not_wildcard():
    from main import app
    client = TestClient(app)
    r = client.get("/health", headers={"Origin": "https://evil.example"})
    assert r.headers.get("access-control-allow-origin") != "*"


def test_osint_without_key_fails_cleanly(monkeypatch):
    monkeypatch.delenv("TINYFISH_API_KEY", raising=False)
    from main import app
    client = TestClient(app)
    r = client.post("/api/osint/scan", json={"query": "x", "target_type": "phone"})
    assert r.status_code in (500, 503)  # clean error, no crash/hang
