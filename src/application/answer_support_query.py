"""Use case: answer a customer support query using retrieval-augmented generation.

This orchestrates the ports (EmbeddingModel, VectorStore, LanguageModel)
but contains no infrastructure-specific code itself — it can be tested
with fakes/mocks of each port.
"""

import time

from src.domain.entities import SupportAnswer, SupportQuery
from src.domain.ports import EmbeddingModel, LanguageModel, VectorStore

SYSTEM_PROMPT = (
    "You are a customer support assistant. Answer the customer's question "
    "using ONLY the context provided below. If the context does not contain "
    "the answer, say you don't have that information and suggest they "
    "contact a human agent. Be concise and direct."
)


class AnswerSupportQueryUseCase:
    def __init__(
        self,
        embedding_model: EmbeddingModel,
        vector_store: VectorStore,
        language_model: LanguageModel,
        top_k: int = 4,
        max_tokens: int = 256,
    ) -> None:
        self._embedding_model = embedding_model
        self._vector_store = vector_store
        self._language_model = language_model
        self._top_k = top_k
        self._max_tokens = max_tokens

    def execute(self, query_text: str) -> SupportAnswer:
        query = SupportQuery(text=query_text)
        start = time.perf_counter()

        query_embedding = self._embedding_model.embed(query.text)
        retrieved = self._vector_store.query(query_embedding, top_k=self._top_k)

        prompt = self._build_prompt(query.text, retrieved)
        answer_text, tokens_generated = self._language_model.generate(
            prompt, max_tokens=self._max_tokens
        )

        latency_ms = (time.perf_counter() - start) * 1000

        return SupportAnswer(
            query=query,
            answer_text=answer_text.strip(),
            sources=retrieved,
            latency_ms=latency_ms,
            tokens_generated=tokens_generated,
        )

    @staticmethod
    def _build_prompt(question: str, retrieved) -> str:
        context = "\n\n".join(
            f"[Source: {r.chunk.source_doc}]\n{r.chunk.text}" for r in retrieved
        )
        return (
            f"{SYSTEM_PROMPT}\n\n"
            f"Context:\n{context}\n\n"
            f"Customer question: {question}\n\n"
            f"Answer:"
        )
