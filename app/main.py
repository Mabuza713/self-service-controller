import json
from datetime import UTC, datetime
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import HTTPException
from pydantic import BaseModel

app = FastAPI(title="Homelab Phone-Home Controller")

DATA_FILE = Path("/data/hosts.json")


def load_hosts() -> dict:
    if DATA_FILE.exists():
        return json.loads(DATA_FILE.read_text())
    return {}


def save_hosts(hosts: dict) -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    DATA_FILE.write_text(json.dumps(hosts, indent=2))


class PhoneHomePayload(BaseModel):
    hostname: str
    ip: str | None = None
    os: str = "linux"


@app.post("/phone-home")
async def phone_home(payload: PhoneHomePayload, request: Request):
    client_ip = (
        payload.ip
        or request.headers.get("x-forwarded-for")
        or (request.client.host if request.client else "unknown")
    )
    hosts = load_hosts()
    hosts[payload.hostname] = {
        "hostname": payload.hostname,
        "ip": client_ip,
        "os": payload.os,
        "last_seen": datetime.now(UTC).isoformat(),
    }
    save_hosts(hosts)
    return {"status": "registered", "host": hosts[payload.hostname]}


@app.get("/hosts")
async def list_hosts():
    return load_hosts()


@app.get("/targets")
async def prometheus_targets():
    hosts = load_hosts()
    targets = []
    for host in hosts.values():
        port = 9182 if host["os"] == "windows" else 9100
        targets.append(
            {
                "targets": [f"{host['ip']}:{port}"],
                "labels": {
                    "hostname": host["hostname"],
                    "os": host["os"],
                },
            }
        )
    return targets


@app.get("/health")
async def healthz():
    return {"status": "ok"}


@app.delete("/hosts/{hostname}")
async def delete_host(hostname: str):
    hosts = load_hosts()
    if hostname not in hosts:
        raise HTTPException(status_code=404, detail="host not found")
    del hosts[hostname]
    save_hosts(hosts)
    return {"status": "deleted", "hostname": hostname}
