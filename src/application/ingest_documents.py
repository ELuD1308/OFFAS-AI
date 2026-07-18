"""Use case: chunk raw documents and ingest them into the vector store."""

import re
import uuid

from src.domain.entities import KnowledgeChunk
from src.domain.ports import EmbeddingModel, VectorStore


class IngestDocumentsUseCase:
    def __init__(
        self,
        embedding_model: EmbeddingModel,
        vector_store: VectorStore,
        chunk_size_words: int = 180,
        chunk_overlap_words: int = 30,
    ) -> None:
        self._embedding_model = embedding_model
        self._vector_store = vector_store
        self._chunk_size = chunk_size_words
        self._overlap = chunk_overlap_words

    def execute(self, doc_text: str, source_doc: str) -> int:
        raw_chunks = self._split_into_chunks(doc_text)
        if not raw_chunks:
            return 0

        embeddings = self._embedding_model.embed_batch(raw_chunks)

        chunks = [
            KnowledgeChunk(
                id=str(uuid.uuid4()),
                text=text,
                source_doc=source_doc,
                embedding=embedding,
            )
            for text, embedding in zip(raw_chunks, embeddings)
        ]
        self._vector_store.add(chunks)
        return len(chunks)

    def _split_into_chunks(self, text: str) -> list[str]:
        words = re.sub(r"\s+", " ", text).strip().split(" ")
        if not words or words == [""]:
            return []

        chunks = []
        step = max(self._chunk_size - self._overlap, 1)
        for start in range(0, len(words), step):
            chunk_words = words[start : start + self._chunk_size]
            if chunk_words:
                chunks.append(" ".join(chunk_words))
            if start + self._chunk_size >= len(words):
                break
        return chunks
