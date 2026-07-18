"""Application settings, loaded from environment variables with sane
defaults tuned for the ADTC Standard Laptop (8GB RAM, CPU-only)."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    model_path: str = os.getenv(
        "KB_MODEL_PATH", "models/qwen2.5-3b-instruct-q4_k_m.gguf"
    )
    embedding_model_name: str = os.getenv(
        "KB_EMBEDDING_MODEL", "BAAI/bge-small-en-v1.5"
    )
    vector_db_path: str = os.getenv("KB_VECTOR_DB_PATH", "data/vector_store/kb.sqlite")
    knowledge_base_dir: str = os.getenv("KB_DOCS_DIR", "data/kb")

    n_ctx: int = int(os.getenv("KB_N_CTX", "4096"))
    n_threads: int | None = (
        int(os.getenv("KB_N_THREADS")) if os.getenv("KB_N_THREADS") else None
    )
    top_k: int = int(os.getenv("KB_TOP_K", "4"))
    max_tokens: int = int(os.getenv("KB_MAX_TOKENS", "256"))
    temperature: float = float(os.getenv("KB_TEMPERATURE", "0.2"))

    host: str = os.getenv("KB_HOST", "127.0.0.1")
    port: int = int(os.getenv("KB_PORT", "8000"))


settings = Settings()
