from fastapi import APIRouter

from app import storage

router = APIRouter(tags=["prometheus"])


@router.get("/targets")
async def prometheus_targets():
    targets = []
    for host in storage.load_hosts().values():
        port = 9182 if host["os"] == "windows" else 9100
        targets.append(
            {
                "targets": [f"{host['ip']}:{port}"],
                "labels": {"hostname": host["hostname"], "os": host["os"]},
            }
        )
    return targets
