from fastapi import FastAPI

from app.routers import hosts, prometheus

app = FastAPI(title="Homelab Phone-Home Controller")

app.include_router(hosts.router)
app.include_router(prometheus.router)


@app.get("/health")
async def health():
    return {"status": "ok"}
