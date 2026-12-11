from __future__ import annotations

from dataclasses import dataclass, field

from .base import BaseAgent


@dataclass
class AgentRecord:
    agent: BaseAgent
    version: str = "v1"
    tenant_overrides: dict[str, dict] = field(default_factory=dict)
    enabled: bool = True


class AgentRegistry:
    def __init__(self) -> None:
        self.agents: dict[str, AgentRecord] = {}

    def register(self, agent: BaseAgent, version: str = "v1") -> None:
        self.agents[agent.name] = AgentRecord(agent=agent, version=version)

    def resolve(self, name: str) -> BaseAgent:
        record = self.agents.get(name)
        if not record or not record.enabled:
            raise KeyError(f"Agent 不存在或已下线: {name}")
        return record.agent

    def list(self) -> list[dict]:
        return [
            {"name": name, "version": record.version, "enabled": record.enabled}
            for name, record in self.agents.items()
        ]

    async def health(self) -> list[dict]:
        return [await record.agent.health() for record in self.agents.values()]