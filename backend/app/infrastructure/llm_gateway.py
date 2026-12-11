from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class ModelRoute:
    model_id: str
    capability: str
    weight: int = 100
    max_tokens: int = 4096
    timeout_seconds: int = 30


@dataclass
class TokenBudget:
    limit: int = 40000
    used: int = 0

    def consume(self, tokens: int) -> None:
        self.used += tokens
        if self.used > self.limit:
            raise RuntimeError("Token 预算超限")


class LLMGateway:
    def __init__(self, routes: list[ModelRoute]) -> None:
        self.routes = routes

    def select(self, capability: str) -> ModelRoute:
        candidates = [route for route in self.routes if route.capability == capability]
        if not candidates:
            raise RuntimeError(f"没有可用模型: {capability}")
        return candidates[0]

    async def complete(self, capability: str, prompt: str, budget: TokenBudget) -> str:
        route = self.select(capability)
        budget.consume(len(prompt) // 2)
        raise NotImplementedError(f"wire model call here: {route.model_id}")