from __future__ import annotations
from datetime import datetime, timedelta


def now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def row(r) -> dict | None:
    return dict(r) if r else None


def rows(rs) -> list[dict]:
    return [dict(x) for x in rs]


def add_seconds(ts: str, sec: int) -> str:
    dt = datetime.strptime(ts, "%Y-%m-%d %H:%M:%S")
    return (dt + timedelta(seconds=sec)).strftime("%Y-%m-%d %H:%M:%S")


def ip_from_pool(network: str, host: int) -> str:
    # network like 10.33.0
    return f"{network}.{host}"
