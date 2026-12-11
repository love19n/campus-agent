from __future__ import annotations

import asyncio

from app.mcp.gateway import MCPGateway
from app.mcp.registry import ToolDescriptor, ToolRegistry


async def _echo(value: str) -> dict:
    return {"value": value}


def test_mcp_permission_and_validation() -> None:
    registry = ToolRegistry()
    registry.register(
        ToolDescriptor(
            name="echo",
            version="v1",
            description="echo",
            input_schema={"type": "object", "properties": {"value": {"type": "string"}}, "required": ["value"]},
            handler=_echo,
            roles=("student",),
        )
    )
    gateway = MCPGateway(registry)

    ok = asyncio.run(gateway.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "echo", "arguments": {"value": "hi"}}}, role="student"))
    assert "result" in ok

    denied = asyncio.run(gateway.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "echo", "arguments": {"value": "hi"}}}, role="guest"))
    assert "error" in denied

    missing = asyncio.run(gateway.handle({"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "echo", "arguments": {}}}, role="student"))
    assert "error" in missing