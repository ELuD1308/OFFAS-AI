"""Composition root.

This is the one place in the codebase allowed to know about both
concrete infrastructure adapters and the use cases they get wired into.
Everything downstream (routes, CLI scripts) depends only on the use
case objects this module produces, never on the adapters directly.
"""

from functools import lru_cache

from src.application.answer_support_query import AnswerSupportQueryUseCase
from src.application.ingest_documents import IngestDocumentsUseCase
from src.config.settings import settings
from src.infrastructure.embeddings.sentence_transformer_embedder import (
    SentenceTransformerEmbedder,
)
from src.infrastructure.llm.llama_cpp_model import LlamaCppModel
from src.infrastructure.vectorstore.sqlite_vector_store import SQLiteVectorStore


@lru_cache(maxsize=1)
def get_embedding_model() -> SentenceTransformerEmbedder:
    return SentenceTransformerEmbedder(model_name=settings.embedding_model_name)


@lru_cache(maxsize=1)
def get_vector_store() -> SQLiteVectorStore:
    return SQLiteVectorStore(db_path=settings.vector_db_path)


@lru_cache(maxsize=1)
def get_language_model() -> LlamaCppModel:
    return LlamaCppModel(
        model_path=settings.model_path,
        n_ctx=settings.n_ctx,
        n_threads=settings.n_threads,
        temperature=settings.temperature,
    )


def get_answer_support_query_use_case() -> AnswerSupportQueryUseCase:
    return AnswerSupportQueryUseCase(
        embedding_model=get_embedding_model(),
        vector_store=get_vector_store(),
        language_model=get_language_model(),
        top_k=settings.top_k,
        max_tokens=settings.max_tokens,
    )


def get_ingest_documents_use_case() -> IngestDocumentsUseCase:
    return IngestDocumentsUseCase(
        embedding_model=get_embedding_model(),
        vector_store=get_vector_store(),
    )
