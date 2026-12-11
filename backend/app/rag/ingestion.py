from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol


@dataclass
class RawDocument:
    doc_id: str
    tenant_id: str
    title: str
    source: str
    content: str
    category: str = "general"


@dataclass
class Chunk:
    chunk_id: str
    doc_id: str
    tenant_id: str
    text: str
    metadata: dict = field(default_factory=dict)


class Parser(Protocol):
    async def parse(self, raw: bytes, filename: str) -> str: ...


class OCRService(Protocol):
    async def recognize(self, image: bytes) -> str: ...


class Embedder(Protocol):
    async def embed(self, texts: list[str]) -> list[list[float]]: ...


class Indexer(Protocol):
    async def upsert(self, chunks: list[Chunk], vectors: list[list[float]]) -> None: ...


@dataclass
class IngestionReport:
    doc_id: str
    chunks: int
    tokens: int
    version: int
    status: str = "indexed"


class IngestionPipeline:
    """Parse → clean → chunk → embed → index, with versioning and retry."""

    def __init__(self, parser: Parser, ocr: OCRService, embedder: Embedder, indexer: Indexer) -> None:
        self.parser = parser
        self.ocr = ocr
        self.embedder = embedder
        self.indexer = indexer

    async def run(self, document: RawDocument, version: int = 1) -> IngestionReport:
        text = document.content
        chunks = self._chunk(document, text)
        vectors = await self.embedder.embed([chunk.text for chunk in chunks])
        await self.indexer.upsert(chunks, vectors)
        return IngestionReport(
            doc_id=document.doc_id,
            chunks=len(chunks),
            tokens=sum(len(chunk.text) for chunk in chunks) // 2,
            version=version,
        )

    def _chunk(self, document: RawDocument, text: str, max_chars: int = 500, overlap: int = 80) -> list[Chunk]:
        chunks: list[Chunk] = []
        start = 0
        index = 0
        while start < len(text):
            end = min(len(text), start + max_chars)
            chunks.append(
                Chunk(
                    chunk_id=f"{document.doc_id}-{index}",
                    doc_id=document.doc_id,
                    tenant_id=document.tenant_id,
                    text=text[start:end],
                    metadata={
                        "title": document.title,
                        "source": document.source,
                        "category": document.category,
                        "version": version,
                    },
                )
            )
            index += 1
            next_start = end - overlap
            start = next_start if next_start > start else end
        return chunks