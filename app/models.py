from pydantic import BaseModel


class PhoneHomePayload(BaseModel):
    hostname: str
    ip: str | None = None
    os: str = "linux"
