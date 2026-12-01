import os
import secrets

from fastapi import Header, HTTPException


def require_token(authorization: str | None = Header(default=None)) -> None:
    expected = os.environ.get("PHONE_HOME_TOKEN")
    if not expected:
        raise HTTPException(status_code=500, detail="server token not configured")

    if authorization is None or not secrets.compare_digest(
        authorization, f"Bearer {expected}"
    ):
        raise HTTPException(status_code=401, detail="invalid or missing token")
