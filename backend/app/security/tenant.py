from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class TenantProfile:
    tenant_id: str
    name: str
    campus: str
    knowledge_namespace: str
    agent_profile: str = "default"
    isolation_level: str = "logical"
    quota: dict = field(default_factory=lambda: {"sessions": 2000, "messages_per_day": 50000, "tool_calls": 100000})
    status: str = "active"


class TenantRegistry:
    def __init__(self) -> None:
        self.tenants: dict[str, TenantProfile] = {}

    def register(self, tenant: TenantProfile) -> None:
        self.tenants[tenant.tenant_id] = tenant

    def resolve(self, tenant_id: str) -> TenantProfile:
        tenant = self.tenants.get(tenant_id)
        if not tenant or tenant.status != "active":
            raise PermissionError(f"租户不可用: {tenant_id}")
        return tenant

    def namespace(self, tenant_id: str) -> str:
        return self.resolve(tenant_id).knowledge_namespace