def test_targets_use_port_per_os(client, auth_headers):
    for host in [
        {"hostname": "k3s-worker-1", "ip": "10.10.102.21", "os": "linux"},
        {"hostname": "win-1", "ip": "10.10.102.30", "os": "windows"},
    ]:
        client.post("/phone-home", json=host, headers=auth_headers)

    targets = client.get("/targets").json()

    assert {
        "targets": ["10.10.102.21:9100"],
        "labels": {"hostname": "k3s-worker-1", "os": "linux"},
    } in targets
    assert {
        "targets": ["10.10.102.30:9182"],
        "labels": {"hostname": "win-1", "os": "windows"},
    } in targets


def test_targets_empty_when_no_hosts(client):
    assert client.get("/targets").json() == []
