"""Core domain entities.

These are plain dataclasses with zero dependency on FastAPI, llama.cpp,
or any infrastructure detail. This is the innermost layer of the
architecture — nothing here should ever import from `infrastructure`
or `presentation`.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass(frozen=True)
class KnowledgeChunk:
    """A single retrievable unit of the knowledge base."""

    id: str
    text: str
    source_doc: str
    embedding: list[float] | None = None


@dataclass(frozen=True)
class RetrievedChunk:
    """A knowledge chunk returned by a retrieval query, with a relevance score."""

    chunk: KnowledgeChunk
    score: float


@dataclass(frozen=True)
class SupportQuery:
    """An incoming customer support question."""

    text: str
    asked_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass(frozen=True)
class SupportAnswer:
    """The assistant's response to a support query, with citations."""

    query: SupportQuery
    answer_text: str
    sources: list[RetrievedChunk]
    latency_ms: float
    tokens_generated: int