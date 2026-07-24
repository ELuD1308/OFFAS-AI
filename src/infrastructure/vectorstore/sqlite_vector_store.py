"""VectorStore adapter backed by SQLite.

Deliberately avoids the sqlite-vec extension so the app has zero native
compilation dependencies beyond llama-cpp-python itself — important for
a one-command setup on the ADTC Standard Laptop. Embeddings are stored
as JSON-encoded float lists and cosine similarity is computed in numpy.
This is fast enough at knowledge-base scale (hundreds to low thousands
of chunks) and keeps the deployment story simple.
"""

import json
import pathlib
import sqlite3

import numpy as np

from src.domain.entities import KnowledgeChunk, RetrievedChunk
from src.domain.ports import VectorStore

_SCHEMA = """
CREATE TABLE IF NOT EXISTS chunks (
    id TEXT PRIMARY KEY,
    text TEXT NOT NULL,
    source_doc TEXT NOT NULL,
    embedding TEXT NOT NULL
);
"""


class SQLiteVectorStore(VectorStore):
    def __init__(self, db_path: str) -> None:
        pathlib.Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(db_path)
        self._conn.execute(_SCHEMA)
        self._conn.commit()

    def add(self, chunks: list[KnowledgeChunk]) -> None:
        rows = [
            (c.id, c.text, c.source_doc, json.dumps(c.embedding))
            for c in chunks
        ]
        self._conn.executemany(
            "INSERT OR REPLACE INTO chunks (id, text, source_doc, embedding) "
            "VALUES (?, ?, ?, ?)",
            rows,
        )
        self._conn.commit()

    def query(self, embedding: list[float], top_k: int) -> list[RetrievedChunk]:
        rows = self._conn.execute(
            "SELECT id, text, source_doc, embedding FROM chunks"
        ).fetchall()
        if not rows:
            return []

        query_vec = np.array(embedding, dtype=np.float32)
        query_norm = np.linalg.norm(query_vec) or 1.0

        scored = []
        for row_id, text, source_doc, embedding_json in rows:
            candidate_vec = np.array(json.loads(embedding_json), dtype=np.float32)
            candidate_norm = np.linalg.norm(candidate_vec) or 1.0
            similarity = float(
                np.dot(query_vec, candidate_vec) / (query_norm * candidate_norm)
            )
            chunk = KnowledgeChunk(id=row_id, text=text, source_doc=source_doc)
            scored.append(RetrievedChunk(chunk=chunk, score=similarity))

        scored.sort(key=lambda r: r.score, reverse=True)
        return scored[:top_k]

    def count(self) -> int:
        (count,) = self._conn.execute("SELECT COUNT(*) FROM chunks").fetchone()
        return count