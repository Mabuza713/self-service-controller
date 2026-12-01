from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, Request

from app import storage
from app.auth import require_token
from app.models import PhoneHomePayload

router = APIRouter(tags=["hosts"])


@router.post("/phone-home", dependencies=[Depends(require_token)])
async def phone_home(payload: PhoneHomePayload, request: Request):
    client_ip = (
        payload.ip
        or request.headers.get("x-forwarded-for")
        or (request.client.host if request.client else "unknown")
    )
    hosts = storage.load_hosts()
    hosts[payload.hostname] = {
        "hostname": payload.hostname,
        "ip": client_ip,
        "os": payload.os,
        "last_seen": datetime.now(UTC).isoformat(),
    }
    storage.save_hosts(hosts)
    return {"status": "registered", "host": hosts[payload.hostname]}


@router.get("/hosts")
async def list_hosts():
    return storage.load_hosts()


@router.delete("/hosts/{hostname}", dependencies=[Depends(require_token)])
async def delete_host(hostname: str):
    hosts = storage.load_hosts()
    if hostname not in hosts:
        raise HTTPException(status_code=404, detail="host not found")
    del hosts[hostname]
    storage.save_hosts(hosts)
    return {"status": "deleted", "hostname": hostname}
