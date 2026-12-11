from __future__ import annotations

from dataclasses import dataclass


@dataclass
class RedisConfig:
    url: str
    session_ttl_seconds: int = 1800
    event_stream: str = "campus.events"


class RedisSessionStore:
    def __init__(self, config: RedisConfig) -> None:
        self.config = config

    async def get(self, session_id: str) -> dict | None:
        raise NotImplementedError("wire redis GET here")

    async def save(self, session_id: str, payload: dict) -> None:
        raise NotImplementedError("wire redis SET EX here")

    async def publish_event(self, event: dict) -> str:
        raise NotImplementedError("wire redis XADD here")


class RateLimiter:
    def __init__(self, config: RedisConfig, limit_per_minute: int = 120) -> None:
        self.config = config
        self.limit_per_minute = limit_per_minute

    async def check(self, key: str) -> None:
        raise NotImplementedError("wire redis Lua token bucket here")