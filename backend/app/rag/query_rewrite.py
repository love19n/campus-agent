from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class RewriteResult:
    rewritten_query: str
    sub_queries: list[str] = field(default_factory=list)
    resolved_entities: dict = field(default_factory=dict)
    confidence: float = 0.0


class QueryRewriter:
    """Multi-turn rewrite: pronoun resolution, ellipsis completion, multi-query."""

    def __init__(self, llm=None) -> None:
        self.llm = llm

    async def rewrite(self, query: str, history: list[dict]) -> RewriteResult:
        # Placeholder heuristic; replace with LLM structured output.
        rewritten = query
        if history and ("那" in query or "再" in query):
            last_user = next((item["content"] for item in reversed(history) if item.get("role") == "user"), "")
            rewritten = f"{last_user} {query}".strip()
        return RewriteResult(
            rewritten_query=rewritten,
            sub_queries=[rewritten],
            resolved_entities={},
            confidence=0.8 if rewritten != query else 0.6,
        )