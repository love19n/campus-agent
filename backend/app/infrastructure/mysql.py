from __future__ import annotations

from typing import Protocol


class TenantRepository(Protocol):
    async def get(self, tenant_id: str) -> dict: ...
    async def list(self) -> list[dict]: ...


class ConversationRepository(Protocol):
    async def append_message(self, session_id: str, message: dict) -> None: ...
    async def list_messages(self, session_id: str, limit: int = 50) -> list[dict]: ...


class KnowledgeRepository(Protocol):
    async def list_documents(self, tenant_id: str) -> list[dict]: ...
    async def save_document(self, document: dict) -> None: ...
    async def save_chunks(self, chunks: list[dict]) -> None: ...


class MySQLRepositories:
    """Bundle of tenant/conversation/knowledge repositories for dependency injection."""

    def __init__(self, dsn: str, pool_size: int = 20) -> None:
        self.dsn = dsn
        self.pool_size = pool_size