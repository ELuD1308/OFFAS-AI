# Architecture

KB Copilot follows Clean Architecture with four layers, dependencies
pointing strictly inward:

```
presentation  →  application  →  domain  ←  infrastructure
```

## `src/domain/`
The innermost layer. Pure Python dataclasses (`entities.py`) and
abstract interfaces (`ports.py`): `EmbeddingModel`, `VectorStore`,
`LanguageModel`. Zero dependencies on FastAPI, llama.cpp, or any
concrete library. This is what makes every other layer swappable.

## `src/application/`
Use cases that orchestrate ports to fulfill a business goal:
- `AnswerSupportQueryUseCase` — embed question → retrieve top-k chunks
  → build grounded prompt → generate → return `SupportAnswer` with
  latency/token metrics attached.
- `IngestDocumentsUseCase` — chunk raw text into overlapping windows →
  embed → write to the vector store.

Use cases depend only on `domain.ports`, never on concrete adapters.
This is why `tests/` can fully exercise them with in-memory fakes and
never has to load an actual model.

## `src/infrastructure/`
Concrete adapters implementing the domain ports:
- `llm/llama_cpp_model.py` — `LlamaCppModel`, CPU-only inference via
  llama-cpp-python against a quantized GGUF file.
- `embeddings/sentence_transformer_embedder.py` —
  `SentenceTransformerEmbedder`, defaults to `bge-small-en-v1.5`.
- `vectorstore/sqlite_vector_store.py` — `SQLiteVectorStore`, pure
  Python + numpy cosine similarity over an SQLite table. No native
  extension dependency, so setup stays to one `pip install`.

Any of these three can be swapped (e.g. a different GGUF model, a
different embedder, a real ANN index) without touching
`application/` or `presentation/`.

## `src/presentation/`
Thin FastAPI HTTP layer — `api.py` (routes), `schemas.py` (pydantic
request/response models). No business logic here; routes just call
into use cases obtained from the DI container.

## `src/container.py`
The single composition root. The only module allowed to import both
concrete infrastructure classes and application use cases. Everything
else depends on abstractions.

## Why this shape, for this contest specifically
The ADTC judging criteria score accuracy, throughput, and memory
efficiency independently. Keeping the LLM, embedder, and vector store
behind interfaces means we can swap in a smaller/faster model,
re-benchmark, and swap back — without any change ever touching the
RAG orchestration logic or the API surface. That mattered in practice:
we could unit-test all the prompt-construction and chunking logic with
zero GPU/model overhead, then only pull in real weights for the final
benchmarking pass.
