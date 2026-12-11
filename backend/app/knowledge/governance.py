from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class DocumentStatus(str, Enum):
    DRAFT = "draft"
    REVIEW = "review"
    PUBLISHED = "published"
    ARCHIVED = "archived"
    EXPIRED = "expired"


@dataclass
class DocumentRecord:
    doc_id: str
    tenant_id: str
    title: str
    category: str
    source: str
    version: int = 1
    status: DocumentStatus = DocumentStatus.DRAFT
    effective_at: str = ""
    expires_at: str = ""
    reviewer: str = ""
    metadata: dict = field(default_factory=dict)


class KnowledgeGovernance:
    """Document lifecycle: submit → review → publish → archive/expire."""

    def __init__(self) -> None:
        self.documents: dict[str, DocumentRecord] = {}
        self.audit: list[dict] = []

    def submit(self, record: DocumentRecord) -> None:
        record.status = DocumentStatus.REVIEW
        self.documents[record.doc_id] = record
        self.audit.append({"action": "submit", "doc_id": record.doc_id, "version": record.version})

    def publish(self, doc_id: str, reviewer: str) -> DocumentRecord:
        record = self.documents[doc_id]
        if record.status != DocumentStatus.REVIEW:
            raise RuntimeError("只有 review 状态的文档可以发布")
        record.status = DocumentStatus.PUBLISHED
        record.reviewer = reviewer
        record.version += 1
        self.audit.append({"action": "publish", "doc_id": doc_id, "reviewer": reviewer, "version": record.version})
        return record

    def archive(self, doc_id: str) -> None:
        record = self.documents[doc_id]
        record.status = DocumentStatus.ARCHIVED
        self.audit.append({"action": "archive", "doc_id": doc_id})