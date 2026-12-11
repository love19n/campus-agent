from __future__ import annotations

import json
from typing import Any, Optional, TypedDict

from .knowledge import answer_with_context, hybrid_retrieve
from .mcp_server import MCPHandler
from .models import RetrievedDoc, Route

try:
    from langgraph.graph import END, StateGraph

    LANGGRAPH_AVAILABLE = True
except Exception:  # pragma: no cover
    LANGGRAPH_AVAILABLE = False


CATEGORY_BY_ROUTE = {
    Route.ADMISSIONS: "招生",
    Route.ACADEMIC: "教务",
    Route.LOGISTICS: "后勤",
}

TOOL_KEYWORDS = ["课表", "校历", "场馆", "开放时间", "预约", "图书馆", "体育馆", "自习室"]
ADMISSIONS_KEYWORDS = ["招生", "录取", "分数线", "专业", "报名", "奖助学金", "学费"]
ACADEMIC_KEYWORDS = ["选课", "退课", "考试", "成绩", "学籍", "毕业", "论文", "教务", "转专业"]
LOGISTICS_KEYWORDS = ["宿舍", "食堂", "校园卡", "报修", "后勤", "住宿", "门禁"]


class AgentState(TypedDict, total=False):
    query: str
    history: list[dict[str, Any]]
    route: str
    docs: list[RetrievedDoc]
    tool_result: Optional[dict[str, Any]]
    answer: str
    citations: list[RetrievedDoc]
    trace: list[dict[str, Any]]


MCP = MCPHandler()


def classify(query: str) -> tuple[Route, float]:
    text = query.lower()

    def hits(keywords: list[str]) -> int:
        return sum(1 for keyword in keywords if keyword in text)

    if hits(TOOL_KEYWORDS):
        return Route.TOOL, 0.9
    if hits(ADMISSIONS_KEYWORDS):
        return Route.ADMISSIONS, 0.9
    if hits(ACADEMIC_KEYWORDS):
        return Route.ACADEMIC, 0.9
    if hits(LOGISTICS_KEYWORDS):
        return Route.LOGISTICS, 0.9
    return Route.GENERAL, 0.5


def _trace(state: AgentState, node: str, detail: Any) -> list[dict[str, Any]]:
    trace = list(state.get("trace", []))
    trace.append({"node": node, "detail": detail})
    return trace


def preprocess_node(state: AgentState) -> AgentState:
    query = state.get("query", "").strip()
    history = state.get("history", [])
    return {
        "query": query,
        "history": history,
        "trace": _trace(state, "preprocess", {"query": query, "history_turns": len(history)}),
    }


def router_node(state: AgentState) -> AgentState:
    route, confidence = classify(state["query"])
    return {
        "route": route.value,
        "trace": _trace(state, "router", {"route": route.value, "confidence": confidence}),
    }


def _retrieve_node(state: AgentState, category: Optional[str]) -> AgentState:
    docs = hybrid_retrieve(state["query"], category=category, top_k=5)
    return {
        "docs": docs,
        "trace": _trace(
            state,
            "retrieve",
            {"category": category or "all", "hits": [doc.id for doc in docs]},
        ),
    }


def generate_node(state: AgentState) -> AgentState:
    docs = state.get("docs", [])
    answer = answer_with_context(state["query"], docs)
    return {
        "answer": answer,
        "citations": docs[:2],
        "trace": _trace(state, "generate", {"doc_count": len(docs)}),
    }


def _format_tool_result(name: str, data: dict[str, Any]) -> str:
    if name == "query_timetable":
        courses = data.get("courses", [])
        if not courses:
            return data.get("message", "未查询到课表。")
        lines = [f"{course['day']} {course['time']} {course['course']}（{course['room']}）" for course in courses]
        return "你的课表如下：\n" + "\n".join(f"- {line}" for line in lines)
    if name == "query_calendar":
        events = data.get("events", [])
        if not events:
            return "暂未查询到校历事件。"
        return "校历安排如下：\n" + "\n".join(f"- {event['date']}：{event['event']}" for event in events)
    if name == "query_venue":
        return (
            f"{data.get('venue')}：{data.get('status')}，开放时间 {data.get('open')}。"
            f"{data.get('note', '')}"
        )
    return json.dumps(data, ensure_ascii=False)


def tool_node(state: AgentState) -> AgentState:
    query = state["query"]
    if "课表" in query:
        name = "query_timetable"
        arguments = {"student_id": "demo", "semester": "2026-2027-1"}
    elif "校历" in query:
        name = "query_calendar"
        arguments = {"semester": "2026-2027-1"}
    else:
        venue = next((item for item in ["图书馆", "体育馆", "自习室"] if item in query), "图书馆")
        name = "query_venue"
        arguments = {"venue": venue}

    response = MCP.handle(
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {"name": name, "arguments": arguments},
        },
        role="student",
    )
    if "error" in response:
        return {
            "answer": f"工具调用失败：{response['error']['message']}",
            "tool_result": {"name": name, "ok": False, "error": response["error"]["message"]},
            "trace": _trace(state, "tool", {"name": name, "error": response["error"]["message"]}),
        }

    content = response["result"]["content"][0]["text"]
    data = json.loads(content)
    answer = _format_tool_result(name, data)
    return {
        "answer": answer,
        "tool_result": {"name": name, "ok": True, "data": data},
        "trace": _trace(state, "tool", {"name": name, "arguments": arguments}),
    }


def postprocess_node(state: AgentState) -> AgentState:
    answer = state.get("answer", "暂时无法回答，请稍后再试。")
    return {
        "answer": answer,
        "trace": _trace(state, "postprocess", {"answer_length": len(answer)}),
    }


def build_expert_subgraph(category: Optional[str]):
    graph = StateGraph(AgentState)
    graph.add_node("retrieve", lambda state: _retrieve_node(state, category))
    graph.add_node("generate", generate_node)
    graph.set_entry_point("retrieve")
    graph.add_edge("retrieve", "generate")
    graph.add_edge("generate", END)
    return graph.compile()


def build_parent_graph():
    graph = StateGraph(AgentState)
    graph.add_node("preprocess", preprocess_node)
    graph.add_node("router", router_node)
    graph.add_node("admissions", build_expert_subgraph("招生"))
    graph.add_node("academic", build_expert_subgraph("教务"))
    graph.add_node("logistics", build_expert_subgraph("后勤"))
    graph.add_node("general", build_expert_subgraph(None))
    graph.add_node("tool", tool_node)
    graph.add_node("postprocess", postprocess_node)

    graph.set_entry_point("preprocess")
    graph.add_edge("preprocess", "router")
    graph.add_conditional_edges(
        "router",
        lambda state: state["route"],
        {
            "admissions": "admissions",
            "academic": "academic",
            "logistics": "logistics",
            "tool": "tool",
            "general": "general",
        },
    )
    for node in ("admissions", "academic", "logistics", "general", "tool"):
        graph.add_edge(node, "postprocess")
    graph.add_edge("postprocess", END)
    return graph.compile()


def simple_run(query: str, history: Optional[list[dict[str, Any]]] = None) -> AgentState:
    state: AgentState = {"query": query, "history": history or [], "trace": []}
    state.update(preprocess_node(state))
    state.update(router_node(state))
    if state["route"] == Route.TOOL.value:
        state.update(tool_node(state))
    else:
        category = CATEGORY_BY_ROUTE.get(Route(state["route"]))
        state.update(_retrieve_node(state, category))
        state.update(generate_node(state))
    state.update(postprocess_node(state))
    return state


def run_chat(query: str, history: Optional[list[dict[str, Any]]] = None) -> AgentState:
    if LANGGRAPH_AVAILABLE:
        try:
            graph = build_parent_graph()
            result = graph.invoke({"query": query, "history": history or [], "trace": []})
            if result.get("citations") or result.get("route") == Route.TOOL.value:
                return result
        except Exception:  # noqa: BLE001
            # Keep the demo runnable if the installed LangGraph version differs.
            pass
    return simple_run(query, history)
