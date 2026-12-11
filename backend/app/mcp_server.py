from __future__ import annotations

import json
import time
from typing import Any, Callable

TIMETABLE: dict[str, dict[str, list[dict[str, str]]]] = {
    "2026001": {
        "2026-2027-1": [
            {"day": "周一", "time": "08:00-09:40", "course": "高等数学", "room": "A101"},
            {"day": "周三", "time": "10:00-11:40", "course": "大学英语", "room": "B203"},
            {"day": "周五", "time": "14:00-15:40", "course": "程序设计基础", "room": "实验楼 302"},
        ]
    },
    "demo": {
        "2026-2027-1": [
            {"day": "周二", "time": "08:00-09:40", "course": "数据结构", "room": "C105"},
            {"day": "周四", "time": "14:00-15:40", "course": "计算机网络", "room": "C208"},
        ]
    },
}

CALENDAR: dict[str, list[dict[str, str]]] = {
    "2026-2027-1": [
        {"date": "2026-09-01", "event": "学生报到"},
        {"date": "2026-09-02", "event": "正式上课"},
        {"date": "2026-10-01", "event": "国庆节放假"},
        {"date": "2026-11-15", "event": "期中考试周开始"},
        {"date": "2027-01-10", "event": "期末考试周开始"},
        {"date": "2027-01-20", "event": "寒假开始"},
    ]
}

VENUES: dict[str, dict[str, str]] = {
    "图书馆": {"open": "08:00-22:00", "status": "开放", "note": "节假日另行通知"},
    "体育馆": {"open": "09:00-21:00", "status": "开放", "note": "需提前在体育部公众号预约"},
    "自习室": {"open": "07:00-23:00", "status": "开放", "note": "考试周延长开放"},
}


def query_timetable(student_id: str, semester: str = "2026-2027-1") -> dict[str, Any]:
    courses = TIMETABLE.get(student_id, {}).get(semester)
    if not courses:
        return {"student_id": student_id, "semester": semester, "courses": [], "message": "未查询到课表"}
    return {"student_id": student_id, "semester": semester, "courses": courses}


def query_calendar(semester: str = "2026-2027-1") -> dict[str, Any]:
    return {"semester": semester, "events": CALENDAR.get(semester, [])}


def query_venue(venue: str) -> dict[str, Any]:
    info = VENUES.get(venue)
    if not info:
        return {"venue": venue, "message": "未查询到场馆信息", "available": False}
    return {"venue": venue, **info, "available": info["status"] == "开放"}


TOOLS: dict[str, dict[str, Any]] = {
    "query_timetable": {
        "description": "按学号和学期查询课表",
        "inputSchema": {
            "type": "object",
            "properties": {
                "student_id": {"type": "string", "description": "学号"},
                "semester": {"type": "string", "description": "学期，如 2026-2027-1", "default": "2026-2027-1"},
            },
            "required": ["student_id"],
        },
        "handler": query_timetable,
        "roles": ["student", "staff", "admin"],
    },
    "query_calendar": {
        "description": "查询校历事件",
        "inputSchema": {
            "type": "object",
            "properties": {
                "semester": {"type": "string", "description": "学期", "default": "2026-2027-1"},
            },
        },
        "handler": query_calendar,
        "roles": ["student", "staff", "admin"],
    },
    "query_venue": {
        "description": "查询图书馆、体育馆、自习室等场馆开放信息",
        "inputSchema": {
            "type": "object",
            "properties": {
                "venue": {"type": "string", "enum": ["图书馆", "体育馆", "自习室"]},
            },
            "required": ["venue"],
        },
        "handler": query_venue,
        "roles": ["student", "staff", "admin"],
    },
}


class MCPSecurity:
    """五层安全：权限、参数、沙箱、输出、审计。"""

    def __init__(self) -> None:
        self.audit_log: list[dict[str, Any]] = []

    def check_permission(self, role: str, tool_name: str) -> None:
        tool = TOOLS.get(tool_name)
        if not tool:
            raise PermissionError(f"未知工具: {tool_name}")
        if role not in tool["roles"]:
            raise PermissionError(f"角色 {role} 无权调用 {tool_name}")

    def validate_params(self, tool_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        schema = TOOLS[tool_name]["inputSchema"]
        required = schema.get("required", [])
        for key in required:
            if key not in arguments:
                raise ValueError(f"缺少参数: {key}")
        for key, spec in schema.get("properties", {}).items():
            if key not in arguments:
                continue
            value = arguments[key]
            expected = spec.get("type")
            if expected == "string" and not isinstance(value, str):
                raise ValueError(f"参数 {key} 应为字符串")
            if "enum" in spec and value not in spec["enum"]:
                raise ValueError(f"参数 {key} 取值不合法")
        return arguments

    def sandbox(self, tool_name: str) -> None:
        # Only allow registered tools; no arbitrary code/command execution.
        if tool_name not in TOOLS:
            raise PermissionError(f"工具不在白名单: {tool_name}")

    def inspect_output(self, result: Any) -> Any:
        text = json.dumps(result, ensure_ascii=False)
        if len(text) > 4000:
            text = text[:4000] + "...(truncated)"
        return json.loads(text)

    def audit(self, role: str, tool_name: str, arguments: dict[str, Any], result: Any, elapsed_ms: float) -> None:
        self.audit_log.append(
            {
                "role": role,
                "tool": tool_name,
                "arguments": arguments,
                "result_summary": str(result)[:200],
                "elapsed_ms": round(elapsed_ms, 2),
            }
        )
        self.audit_log = self.audit_log[-200:]


class MCPHandler:
    def __init__(self) -> None:
        self.security = MCPSecurity()

    def list_tools(self) -> list[dict[str, Any]]:
        return [
            {
                "name": name,
                "description": tool["description"],
                "inputSchema": tool["inputSchema"],
            }
            for name, tool in TOOLS.items()
        ]

    def call_tool(self, role: str, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        started = time.monotonic()
        self.security.sandbox(name)
        self.security.check_permission(role, name)
        arguments = self.security.validate_params(name, arguments)
        handler: Callable[..., Any] = TOOLS[name]["handler"]
        result = handler(**arguments)
        result = self.security.inspect_output(result)
        self.security.audit(role, name, arguments, result, (time.monotonic() - started) * 1000)
        return {
            "content": [
                {
                    "type": "text",
                    "text": json.dumps(result, ensure_ascii=False),
                }
            ],
            "isError": False,
        }

    def handle(self, payload: dict[str, Any], role: str = "student") -> dict[str, Any]:
        request_id = payload.get("id")
        try:
            if payload.get("jsonrpc") != "2.0":
                raise ValueError("jsonrpc 必须为 2.0")
            method = payload.get("method")
            params = payload.get("params") or {}

            if method == "initialize":
                result = {
                    "protocolVersion": "2024-11-05",
                    "serverInfo": {"name": "campus-mcp", "version": "0.1.0"},
                    "capabilities": {"tools": {}},
                }
            elif method == "tools/list":
                result = {"tools": self.list_tools()}
            elif method == "tools/call":
                name = params.get("name")
                arguments = params.get("arguments") or {}
                if not name:
                    raise ValueError("缺少工具名")
                result = self.call_tool(role, name, arguments)
            elif method == "ping":
                result = {}
            else:
                raise ValueError(f"不支持的方法: {method}")

            return {"jsonrpc": "2.0", "id": request_id, "result": result}
        except PermissionError as exc:
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {"code": -32003, "message": str(exc)},
            }
        except Exception as exc:  # noqa: BLE001
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {"code": -32602, "message": str(exc)},
            }
