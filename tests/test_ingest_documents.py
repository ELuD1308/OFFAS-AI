from src.application.ingest_documents import IngestDocumentsUseCase
from tests.fakes import FakeEmbeddingModel, FakeVectorStore


def test_ingests_short_document_as_single_chunk():
    embedding_model = FakeEmbeddingModel()
    vector_store = FakeVectorStore()
    use_case = IngestDocumentsUseCase(embedding_model, vector_store)

    n_chunks = use_case.execute("A short support doc.", source_doc="short.md")

    assert n_chunks == 1
    assert vector_store.count() == 1


def test_ingests_long_document_as_multiple_overlapping_chunks():
    embedding_model = FakeEmbeddingModel()
    vector_store = FakeVectorStore()
    use_case = IngestDocumentsUseCase(
        embedding_model, vector_store, chunk_size_words=10, chunk_overlap_words=2
    )
    long_text = " ".join(f"word{i}" for i in range(25))

    n_chunks = use_case.execute(long_text, source_doc="long.md")

    assert n_chunks > 1
    assert vector_store.count() == n_chunks


def test_empty_document_produces_no_chunks():
    embedding_model = FakeEmbeddingModel()
    vector_store = FakeVectorStore()
    use_case = IngestDocumentsUseCase(embedding_model, vector_store)

    n_chunks = use_case.execute("   ", source_doc="empty.md")

    assert n_chunks == 0
    assert vector_store.count() == 0


def test_chunks_are_tagged_with_source_doc():
    embedding_model = FakeEmbeddingModel()
    vector_store = FakeVectorStore()
    use_case = IngestDocumentsUseCase(embedding_model, vector_store)

    use_case.execute("Some content here.", source_doc="policy.md")

    assert vector_store._chunks[0].source_doc == "policy.md"
