from __future__ import annotations

from dataclasses import dataclass

from fastapi import Header, HTTPException


@dataclass(frozen=True)
class RequestContext:
    tenant_id: str
    user_id: str
    roles: tuple[str, ...]
    channel: str
    trace_id: str


async def request_context(
    x_tenant_id: str | None = Header(default=None),
    x_user_id: str | None = Header(default=None),
    x_roles: str = Header(default="student"),
    x_channel: str = Header(default="web"),
    x_trace_id: str | None = Header(default=None),
) -> RequestContext:
    if not x_tenant_id or not x_user_id:
        raise HTTPException(status_code=401, detail="缺少租户或用户身份")
    return RequestContext(
        tenant_id=x_tenant_id,
        user_id=x_user_id,
        roles=tuple(role.strip() for role in x_roles.split(",") if role.strip()),
        channel=x_channel,
        trace_id=x_trace_id or "trace-unknown",
    )


def require_admin(context: RequestContext) -> None:
    if "admin" not in context.roles:
        raise HTTPException(status_code=403, detail="需要管理员权限")