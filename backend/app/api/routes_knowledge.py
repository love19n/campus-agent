from __future__ import annotations

from fastapi import APIRouter, Depends

from .deps import RequestContext, request_context

router = APIRouter(prefix="/api/v1/knowledge", tags=["knowledge"])

_DOCS = [
    {"doc_id": "zs-001", "title": "2026 年本科招生简章", "category": "招生", "version": 3, "status": "published"},
    {"doc_id": "jw-001", "title": "选课与退课时间安排", "category": "教务", "version": 2, "status": "published"},
    {"doc_id": "hq-003", "title": "图书馆与体育馆开放时间", "category": "后勤", "version": 1, "status": "published"},
]


@router.get("/documents")
async def list_documents(context: RequestContext = Depends(request_context)):
    return {"items": _DOCS, "total": len(_DOCS)}


@router.get("/stats")
async def knowledge_stats(context: RequestContext = Depends(request_context)):
    return {
        "documents": 12840,
        "chunks": 102400,
        "published": 11920,
        "review": 320,
        "expired": 600,
        "namespaces": ["campus-main", "campus-east"],
    }