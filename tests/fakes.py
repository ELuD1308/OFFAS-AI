"""In-memory fakes for the domain ports.

These let us test the application layer's actual logic — prompt
construction, chunking, orchestration — without loading a real LLM,
embedding model, or database. This is the payoff of depending on
abstractions in `application/`.
"""

from src.domain.entities import KnowledgeChunk, RetrievedChunk
from src.domain.ports import EmbeddingModel, LanguageModel, VectorStore


class FakeEmbeddingModel(EmbeddingModel):
    """Returns a deterministic embedding based on text length, so tests
    are reproducible without any real model weights."""

    def embed(self, text: str) -> list[float]:
        return [float(len(text)), 0.0, 0.0]

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        return [self.embed(t) for t in texts]


class FakeVectorStore(VectorStore):
    def __init__(self) -> None:
        self._chunks: list[KnowledgeChunk] = []

    def add(self, chunks: list[KnowledgeChunk]) -> None:
        self._chunks.extend(chunks)

    def query(self, embedding: list[float], top_k: int) -> list[RetrievedChunk]:
        return [
            RetrievedChunk(chunk=c, score=1.0) for c in self._chunks[:top_k]
        ]

    def count(self) -> int:
        return len(self._chunks)


class FakeLanguageModel(LanguageModel):
    """Echoes back a canned answer so tests can assert on prompt
    construction and orchestration rather than actual generation
    quality (that's covered by the ADTC judge panel, not unit tests)."""

    def __init__(self, canned_response: str = "This is a test answer.") -> None:
        self.canned_response = canned_response
        self.last_prompt: str | None = None

    def generate(self, prompt: str, max_tokens: int) -> tuple[str, int]:
        self.last_prompt = prompt
        return self.canned_response, len(self.canned_response.split())

    def stream(self, prompt: str, max_tokens: int):
        self.last_prompt = prompt
        for word in self.canned_response.split():
            yield word + " "
