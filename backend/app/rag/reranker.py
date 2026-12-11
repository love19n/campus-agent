from __future__ import annotations

from dataclasses import dataclass

from .hybrid import RetrievalHit


@dataclass
class RerankConfig:
    model: str = "BAAI/bge-reranker-base"
    batch_size: int = 16
    top_n: int = 5
    timeout_ms: int = 300


class CrossEncoderReranker:
    def __init__(self, config: RerankConfig | None = None) -> None:
        self.config = config or RerankConfig()

    async def rerank(self, query: str, hits: list[RetrievalHit]) -> list[RetrievalHit]:
        if not hits:
            return []
        # Wire sentence-transformers CrossEncoder here; batch by config.batch_size.
        for hit in hits:
            hit.score = hit.score + (1.0 if query[:20] in hit.text else 0.0)
        return sorted(hits, key=lambda hit: hit.score, reverse=True)[: self.config.top_n]


class NoopReranker:
    async def rerank(self, query: str, hits: list[RetrievalHit]) -> list[RetrievalHit]:
        return hits[:5]