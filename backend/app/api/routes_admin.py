from __future__ import annotations

from fastapi import APIRouter, Depends

from .deps import RequestContext, request_context, require_admin

router = APIRouter(prefix="/api/v1/admin", tags=["admin"])

_TENANTS = [
    {"tenant_id": "campus-main", "name": "主校区", "isolation": "logical", "status": "active"},
    {"tenant_id": "campus-east", "name": "东校区", "isolation": "logical", "status": "active"},
]

_AGENTS = [
    {"name": "supervisor", "version": "v3", "status": "healthy"},
    {"name": "admissions", "version": "v3", "status": "healthy"},
    {"name": "academic", "version": "v2", "status": "healthy"},
    {"name": "logistics", "version": "v2", "status": "degraded"},
    {"name": "tool_agent", "version": "v3", "status": "healthy"},
]


@router.get("/tenants")
async def list_tenants(context: RequestContext = Depends(request_context)):
    require_admin(context)
    return {"items": _TENANTS, "total": len(_TENANTS)}


@router.get("/agents")
async def list_agents(context: RequestContext = Depends(request_context)):
    require_admin(context)
    return {"items": _AGENTS, "total": len(_AGENTS)}


@router.get("/health")
async def admin_health(context: RequestContext = Depends(request_context)):
    require_admin(context)
    return {
        "status": "ok",
        "tenant_id": context.tenant_id,
        "components": {
            "mysql": "ok",
            "redis": "ok",
            "vector_store": "ok",
            "mcp_gateway": "ok",
            "llm_gateway": "degraded",
        },
    }