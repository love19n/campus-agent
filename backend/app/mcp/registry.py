from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Awaitable, Callable


@dataclass
class ToolDescriptor:
    name: str
    version: str
    description: str
    input_schema: dict
    handler: Callable[..., Awaitable[Any]]
    roles: tuple[str, ...] = ("student", "staff", "admin")
    timeout_seconds: int = 10
    rate_limit_per_minute: int = 120
    enabled: bool = True
    metadata: dict = field(default_factory=dict)


class ToolRegistry:
    def __init__(self) -> None:
        self.tools: dict[str, ToolDescriptor] = {}

    def register(self, descriptor: ToolDescriptor) -> None:
        self.tools[descriptor.name] = descriptor

    def resolve(self, name: str) -> ToolDescriptor:
        descriptor = self.tools.get(name)
        if not descriptor or not descriptor.enabled:
            raise KeyError(f"工具不存在或已下线: {name}")
        return descriptor

    def list(self) -> list[dict]:
        return [
            {
                "name": tool.name,
                "version": tool.version,
                "description": tool.description,
                "inputSchema": tool.input_schema,
                "roles": list(tool.roles),
            }
            for tool in self.tools.values()
            if tool.enabled
        ]