from __future__ import annotations

import json
import time
from dataclasses import dataclass, field

from .registry import ToolRegistry


@dataclass
class MCPPolicy:
    allowed_roles: dict[str, tuple[str, ...]] = field(default_factory=dict)
    max_result_bytes: int = 8000


class MCPGateway:
    """JSON-RPC gateway with permission, parameter, sandbox, output and audit layers."""

    def __init__(self, registry: ToolRegistry, policy: MCPPolicy | None = None) -> None:
        self.registry = registry
        self.policy = policy or MCPPolicy()
        self.audit_log: list[dict] = []

    async def handle(self, payload: dict, role: str = "student", tenant_id: str = "") -> dict:
        request_id = payload.get("id")
        try:
            if payload.get("jsonrpc") != "2.0":
                raise ValueError("jsonrpc 必须为 2.0")
            method = payload.get("method")
            params = payload.get("params") or {}

            if method == "initialize":
                result = {
                    "protocolVersion": "2024-11-05",
                    "serverInfo": {"name": "campus-mcp-gateway", "version": "0.1.0"},
                    "capabilities": {"tools": {}},
                }
            elif method == "tools/list":
                result = {"tools": self.registry.list()}
            elif method == "tools/call":
                result = await self._call_tool(params, role, tenant_id)
            elif method == "ping":
                result = {}
            else:
                raise ValueError(f"不支持的方法: {method}")
            return {"jsonrpc": "2.0", "id": request_id, "result": result}
        except Exception as exc:  # noqa: BLE001
            return {"jsonrpc": "2.0", "id": request_id, "error": {"code": -32000, "message": str(exc)}}

    async def _call_tool(self, params: dict, role: str, tenant_id: str) -> dict:
        name = params.get("name")
        arguments = params.get("arguments") or {}
        descriptor = self.registry.resolve(name)
        if role not in descriptor.roles:
            raise PermissionError(f"角色 {role} 无权调用 {name}")
        self._validate(descriptor.input_schema, arguments)

        started = time.perf_counter()
        data = await descriptor.handler(**arguments)
        text = json.dumps(data, ensure_ascii=False)
        if len(text) > self.policy.max_result_bytes:
            text = text[: self.policy.max_result_bytes] + "...(truncated)"
        self.audit_log.append(
            {
                "tenant_id": tenant_id,
                "tool": name,
                "role": role,
                "elapsed_ms": round((time.perf_counter() - started) * 1000, 2),
                "result": text[:200],
            }
        )
        return {"content": [{"type": "text", "text": text}], "isError": False}

    def _validate(self, schema: dict, arguments: dict) -> None:
        for key in schema.get("required", []):
            if key not in arguments:
                raise ValueError(f"缺少参数: {key}")
        for key, spec in schema.get("properties", {}).items():
            if key in arguments and "enum" in spec and arguments[key] not in spec["enum"]:
                raise ValueError(f"参数 {key} 取值不合法")