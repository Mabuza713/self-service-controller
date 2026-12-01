def test_phone_home_registers_host(client, auth_headers):
    res = client.post(
        "/phone-home",
        json={"hostname": "k3s-worker-1", "ip": "10.10.102.21", "os": "linux"},
        headers=auth_headers,
    )
    assert res.status_code == 200
    assert res.json()["status"] == "registered"
    assert "k3s-worker-1" in client.get("/hosts").json()


def test_delete_host(client, auth_headers):
    client.post(
        "/phone-home",
        json={"hostname": "to-delete", "ip": "10.0.0.1"},
        headers=auth_headers,
    )

    res = client.delete("/hosts/to-delete", headers=auth_headers)
    assert res.status_code == 200
    assert "to-delete" not in client.get("/hosts").json()

    res = client.delete("/hosts/to-delete", headers=auth_headers)
    assert res.status_code == 404
