import json
from pathlib import Path

DATA_FILE = Path("/data/hosts.json")


def load_hosts() -> dict:
    if DATA_FILE.exists():
        return json.loads(DATA_FILE.read_text())
    return {}


def save_hosts(hosts: dict) -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    DATA_FILE.write_text(json.dumps(hosts, indent=2))
