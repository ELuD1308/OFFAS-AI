"""EmbeddingModel adapter backed by sentence-transformers.

Default model is BAAI/bge-small-en-v1.5 — a ~130MB CPU-friendly embedder
that runs comfortably within the ADTC efficiency budget alongside the
quantized LLM.
"""

from src.domain.ports import EmbeddingModel


class SentenceTransformerEmbedder(EmbeddingModel):
    def __init__(self, model_name: str = "BAAI/bge-small-en-v1.5") -> None:
        from sentence_transformers import SentenceTransformer

        self._model = SentenceTransformer(model_name, device="cpu")

    def embed(self, text: str) -> list[float]:
        return self._model.encode(text, normalize_embeddings=True).tolist()

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        vectors = self._model.encode(
            texts, normalize_embeddings=True, batch_size=32
        )
        return vectors.tolist()
