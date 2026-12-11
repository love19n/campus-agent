from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol


@dataclass
class SessionState:
    session_id: str
    tenant_id: str
    user_id: str
    messages: list[dict] = field(default_factory=list)
    slots: dict = field(default_factory=dict)
    route: str = ""
    last_tool_result: dict = field(default_factory=dict)


class SessionStore(Protocol):
    async def get(self, session_id: str) -> SessionState | None: ...
    async def save(self, state: SessionState, ttl_seconds: int = 1800) -> None: ...
    async def delete(self, session_id: str) -> None: ...


class InMemorySessionStore:
    def __init__(self) -> None:
        self.sessions: dict[str, SessionState] = {}

    async def get(self, session_id: str) -> SessionState | None:
        return self.sessions.get(session_id)

    async def save(self, state: SessionState, ttl_seconds: int = 1800) -> None:
        self.sessions[state.session_id] = state

    async def delete(self, session_id: str) -> None:
        self.sessions.pop(session_id, None)