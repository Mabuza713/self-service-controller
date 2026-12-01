import pytest

PAYLOAD = {"hostname": "evil", "ip": "1.2.3.4"}


@pytest.mark.parametrize(
    "headers",
    [
        {},
        {"Authorization": "Bearer wrong"},
        {"Authorization": "test-token"},
    ],
    ids=["missing", "wrong-token", "no-bearer-prefix"],
)
def test_phone_home_rejects_bad_token(client, headers):
    res = client.post("/phone-home", json=PAYLOAD, headers=headers)
    assert res.status_code == 401
    assert "evil" not in client.get("/hosts").json()


def test_delete_requires_token(client):
    assert client.delete("/hosts/anything").status_code == 401


def test_fails_closed_without_server_token(client, auth_headers, monkeypatch):
    monkeypatch.delenv("PHONE_HOME_TOKEN")
    res = client.post("/phone-home", json=PAYLOAD, headers=auth_headers)
    assert res.status_code == 500
