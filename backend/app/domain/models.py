from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class Tenant:
    tenant_id: str
    name: str
    campus: str
    isolation_level: str = "logical"
    knowledge_namespace: str = ""
    agent_profile: str = "default"
    status: str = "active"


@dataclass
class KnowledgeDocument:
    doc_id: str
    tenant_id: str
    title: str
    category: str
    source: str
    content: str
    version: int = 1
    status: str = "draft"
    effective_at: str = ""
    metadata: dict = field(default_factory=dict)


@dataclass
class Conversation:
    session_id: str
    tenant_id: str
    user_id: str
    channel: str = "web"
    messages: list[dict] = field(default_factory=list)
    state: dict = field(default_factory=dict)
    created_at: str = field(default_factory=now)


@dataclass
class ToolInvocation:
    invocation_id: str
    tenant_id: str
    session_id: str
    tool_name: str
    arguments: dict
    result: dict = field(default_factory=dict)
    success: bool = True
    elapsed_ms: int = 0
    trace_id: str = ""


@dataclass
class EvalCase:
    case_id: str
    question: str
    expected_route: str
    gold_doc_ids: list[str] = field(default_factory=list)
    gold_answer: str = ""
    tags: list[str] = field(default_factory=list)