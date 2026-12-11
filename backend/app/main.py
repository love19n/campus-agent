from __future__ import annotations

import asyncio
from typing import Any

from fastapi import FastAPI, Header, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from .api.routes_admin import router as admin_router
from .api.routes_knowledge import router as knowledge_router
from .graph import classify, run_chat
from .mcp_server import MCPHandler
from .models import ChatRequest, ChatResponse, RetrievedDoc, Route

app = FastAPI(title="campus-agent", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(admin_router)
app.include_router(knowledge_router)

MCP = MCPHandler()


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest) -> ChatResponse:
    history = [message.model_dump() for message in payload.history]
    state = await asyncio.to_thread(run_chat, payload.message, history)
    return ChatResponse(
        answer=state.get("answer", ""),
        route=Route(state.get("route", "general")),
        citations=state.get("citations", []),
        trace=state.get("trace", []),
        tool_result=state.get("tool_result"),
    )


@app.post("/mcp")
async def mcp(
    payload: dict[str, Any],
    x_user_role: str = Header(default="student"),
) -> dict[str, Any]:
    return MCP.handle(payload, role=x_user_role)


@app.websocket("/ws/chat")
async def chat_ws(websocket: WebSocket) -> None:
    await websocket.accept()
    try:
        while True:
            payload = await websocket.receive_json()
            message = payload.get("message", "")
            history = payload.get("history", [])
            route, confidence = classify(message)
            await websocket.send_json(
                {"event": "routing", "route": route.value, "confidence": confidence}
            )
            state = await asyncio.to_thread(run_chat, message, history)
            await websocket.send_json(
                {
                    "event": "answer",
                    "answer": state.get("answer", ""),
                    "route": state.get("route", "general"),
                    "citations": [
                        doc.model_dump() if isinstance(doc, RetrievedDoc) else doc
                        for doc in state.get("citations", [])
                    ],
                }
            )
    except WebSocketDisconnect:
        pass


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True, app_dir="backend")
