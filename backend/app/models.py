from __future__ import annotations

from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


class Route(str, Enum):
    ADMISSIONS = "admissions"
    ACADEMIC = "academic"
    LOGISTICS = "logistics"
    TOOL = "tool"
    GENERAL = "general"


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str
    history: list[ChatMessage] = Field(default_factory=list)
    user_id: str = "demo"
    user_role: str = "student"


class RetrievedDoc(BaseModel):
    id: str
    title: str
    category: str
    content: str
    source: str = ""
    score: float = 0.0


class ToolResult(BaseModel):
    name: str
    ok: bool
    data: Any = None
    error: Optional[str] = None


class ChatResponse(BaseModel):
    answer: str
    route: Route
    citations: list[RetrievedDoc] = Field(default_factory=list)
    trace: list[dict[str, Any]] = Field(default_factory=list)
    tool_result: Optional[ToolResult] = None
