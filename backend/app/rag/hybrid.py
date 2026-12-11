from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field


@dataclass
class RetrievalHit:
    chunk_id: str
    text: str
    score: float
    metadata: dict = field(default_factory=dict)


def rrf(rankings: list[list[RetrievalHit]], k: int = 60) -> dict[str, float]:
    scores: Counter[str] = Counter()
    for ranking in rankings:
        for rank, hit in enumerate(ranking, start=1):
            scores[hit.chunk_id] += 1.0 / (k + rank)
    return dict(scores)


class HybridRetriever:
    """Vector + BM25 + keyword recall, RRF fusion, tenant filters."""

    def __init__(self, vector_store, bm25_index, keyword_index) -> None:
        self.vector_store = vector_store
        self.bm25_index = bm25_index
        self.keyword_index = keyword_index

    async def retrieve(
        self,
        query: str,
        tenant_id: str,
        top_k: int = 20,
        filters: dict | None = None,
    ) -> list[RetrievalHit]:
        vector_hits = await self.vector_store.search(query, top_k=top_k, filters={"tenant_id": tenant_id, **(filters or {})})
        bm25_hits = self.bm25_index.search(query, top_k=top_k, tenant_id=tenant_id)
        keyword_hits = self.keyword_index.search(query, top_k=top_k, tenant_id=tenant_id)
        fused = rrf([vector_hits, bm25_hits, keyword_hits])
        by_id = {hit.chunk_id: hit for hit in [*vector_hits, *bm25_hits, *keyword_hits]}
        ranked = sorted(fused.items(), key=lambda item: item[1], reverse=True)[:top_k]
        return [
            RetrievalHit(
                chunk_id=chunk_id,
                text=by_id[chunk_id].text,
                score=score,
                metadata=by_id[chunk_id].metadata,
            )
            for chunk_id, score in ranked
            if chunk_id in by_id
        ]