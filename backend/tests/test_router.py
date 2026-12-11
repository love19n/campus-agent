from __future__ import annotations

from app.graph import classify, run_chat
from app.knowledge import hybrid_retrieve
from app.mcp_server import MCPHandler
from app.models import Route


def test_route_admissions() -> None:
    route, confidence = classify("计算机专业的录取分数线是多少？")
    assert route == Route.ADMISSIONS
    assert confidence > 0.5


def test_route_academic() -> None:
    route, _ = classify("这学期什么时候选课？")
    assert route == Route.ACADEMIC


def test_route_tool() -> None:
    route, _ = classify("图书馆今天的开放时间是多少？")
    assert route == Route.TOOL


def test_hybrid_retrieve_returns_docs() -> None:
    docs = hybrid_retrieve("选课时间安排", category="教务", top_k=3)
    assert docs
    assert any("选课" in doc.content for doc in docs)


def test_mcp_tools_list() -> None:
    handler = MCPHandler()
    response = handler.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}})
    assert response["result"]["tools"]
    names = {tool["name"] for tool in response["result"]["tools"]}
    assert "query_timetable" in names


def test_mcp_permission_denied() -> None:
    handler = MCPHandler()
    response = handler.handle(
        {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {"name": "query_timetable", "arguments": {"student_id": "demo"}},
        },
        role="guest",
    )
    assert "error" in response


def test_mcp_query_venue() -> None:
    handler = MCPHandler()
    response = handler.handle(
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "query_venue", "arguments": {"venue": "图书馆"}},
        },
        role="student",
    )
    text = response["result"]["content"][0]["text"]
    assert "图书馆" in text


def test_run_chat_answer() -> None:
    state = run_chat("怎么选课？")
    assert state["route"] == "academic"
    assert state["answer"]
    assert state["citations"]
