from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class AgentContext:
    tenant_id: str
    session_id: str
    user_id: str
    user_role: str
    query: str
    history: list[dict] = field(default_factory=list)
    trace_id: str = ""


@dataclass
class AgentResult:
    answer: str
    agent: str
    confidence: float = 0.0
    citations: list[dict] = field(default_factory=list)
    tool_calls: list[dict] = field(default_factory=list)
    handoff: bool = False
    trace: list[dict] = field(default_factory=list)


class BaseAgent(ABC):
    name: str = "base"
    capabilities: tuple[str, ...] = ()

    @abstractmethod
    async def handle(self, context: AgentContext) -> AgentResult:
        raise NotImplementedError

    async def health(self) -> dict:
        return {"agent": self.name, "status": "ok"}