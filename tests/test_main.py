from fastapi.testclient import TestClient

import app.main as main_module
from app.main import app

client = TestClient(app)


def test_phone_home_and_prometheus_targets(tmp_path, monkeypatch):
    test_data_file = tmp_path / "hosts.json"
    monkeypatch.setattr(main_module, "DATA_FILE", test_data_file)

    res_linux = client.post(
        "/phone-home",
        json={"hostname": "k3s-worker-1", "ip": "10.10.102.21", "os": "linux"},
    )
    assert res_linux.status_code == 200
    assert res_linux.json()["status"] == "registered"

    res_win = client.post(
        "/phone-home",
        json={"hostname": "win-1", "ip": "10.10.102.30", "os": "windows"},
    )
    assert res_win.status_code == 200

    hosts = client.get("/hosts").json()
    assert "k3s-worker-1" in hosts
    assert "win-1" in hosts

    targets = client.get("/targets").json()
    assert {
        "targets": ["10.10.102.21:9100"],
        "labels": {"hostname": "k3s-worker-1", "os": "linux"},
    } in targets
    assert {
        "targets": ["10.10.102.30:9182"],
        "labels": {"hostname": "win-1", "os": "windows"},
    } in targets


def test_healthz():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}


def test_delete_host(tmp_path, monkeypatch):
    monkeypatch.setattr(main_module, "DATA_FILE", tmp_path / "hosts.json")

    client.post("/phone-home", json={"hostname": "to-delete", "ip": "10.0.0.1"})

    res = client.delete("/hosts/to-delete")
    assert res.status_code == 200
    assert "to-delete" not in client.get("/hosts").json()

    res = client.delete("/hosts/to-delete")
    assert res.status_code == 404
