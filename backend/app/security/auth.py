from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Principal:
    user_id: str
    tenant_id: str
    roles: tuple[str, ...]
    channel: str = "web"


class SSOProvider(Protocol):
    async def authenticate(self, token: str) -> Principal: ...


class RBAC:
    def __init__(self) -> None:
        self.permissions: dict[str, set[str]] = {
            "student": {"chat", "tool:read", "knowledge:read"},
            "staff": {"chat", "tool:read", "knowledge:read", "knowledge:write"},
            "admin": {"*"},
        }

    def allowed(self, roles: tuple[str, ...], permission: str) -> bool:
        for role in roles:
            permissions = self.permissions.get(role, set())
            if "*" in permissions or permission in permissions:
                return True
        return False

    def require(self, principal: Principal, permission: str) -> None:
        if not self.allowed(principal.roles, permission):
            raise PermissionError(f"缺少权限: {permission}")