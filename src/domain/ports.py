"""Ports (abstract interfaces) that the application layer depends on.

Infrastructure adapters implement these. This is what keeps the LLM
runtime, embedding model, and vector store fully swappable — the use
cases in `application/` only ever talk to these abstractions.
"""

from abc import ABC, abstractmethod

from src.domain.entities import KnowledgeChunk, RetrievedChunk


class EmbeddingModel(ABC):
    """Turns text into a vector embedding."""

    @abstractmethod
    def embed(self, text: str) -> list[float]:
        ...

    @abstractmethod
    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        ...


class VectorStore(ABC):
    """Stores and retrieves knowledge chunks by vector similarity."""

    @abstractmethod
    def add(self, chunks: list[KnowledgeChunk]) -> None:
        ...

    @abstractmethod
    def query(self, embedding: list[float], top_k: int) -> list[RetrievedChunk]:
        ...

    @abstractmethod
    def count(self) -> int:
        ...


class LanguageModel(ABC):
    """A local, on-device text generation backend."""

    @abstractmethod
    def generate(self, prompt: str, max_tokens: int) -> tuple[str, int]:
        """Returns (generated_text, tokens_generated)."""
        ...

    @abstractmethod
    def stream(self, prompt: str, max_tokens: int):
        """Yields tokens as they're generated, for streaming responses."""
        ...
