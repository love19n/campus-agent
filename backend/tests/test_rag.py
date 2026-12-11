from __future__ import annotations

from app.rag.hybrid import RetrievalHit, rrf
from app.rag.query_rewrite import QueryRewriter


def test_rrf_fusion() -> None:
    a = [RetrievalHit("c1", "a", 0.9), RetrievalHit("c2", "b", 0.8)]
    b = [RetrievalHit("c2", "b", 0.95), RetrievalHit("c3", "c", 0.7)]
    scores = rrf([a, b])
    assert scores["c2"] > scores["c1"]
    assert "c3" in scores


def test_query_rewrite_multiturn() -> None:
    rewriter = QueryRewriter()
    # sync wrapper for demo
    import asyncio
    result = asyncio.run(rewriter.rewrite("那去年呢？", [{"role": "user", "content": "计算机专业分数线"}]))
    assert "计算机专业分数线" in result.rewritten_query