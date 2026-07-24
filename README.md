# OFFAS AI — On-Device Customer Support Assistant

Built for the **Africa Deep Tech Challenge 2026** — Corporate/Enterprise domain.

A fully offline, on-device customer support / knowledge-base Q&A assistant
designed to run on the ADTC Standard Laptop profile (8GB RAM, integrated
graphics only, no discrete GPU, Ubuntu 22.04). No cloud calls, no API keys,
no internet dependency at inference time.

[![Watch the demo](https://vumbnail.com/1212636030.jpg)](https://vimeo.com/1212636030)

*Click the thumbnail above to watch the demo (GitHub strips embedded video players from READMEs, so this links out to Vimeo).*

## Use case

Small and medium enterprises across Africa — mobile money agents,
microfinance operators, market vendors — need customer support tooling that
doesn't depend on a data plan or a monthly SaaS subscription. This assistant
answers customer queries by retrieving relevant passages from a local
knowledge base (policies, FAQs, product docs) and generating grounded,
source-cited answers with a quantized local LLM. The included sample
knowledge base covers a mobile money agent support desk: account setup,
transaction troubleshooting, fees & limits, and fraud/security.

## Architecture

Clean Architecture, dependency-inverted — the LLM backend, embedding model,
and vector store are all swappable without touching business logic. See
[`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for the full breakdown and
[`docs/DESIGN_DECISIONS.md`](docs/DESIGN_DECISIONS.md) for the ADTC report
writeup (constraints, alternatives considered, tooling rationale).

```
src/
├── domain/          entities + port interfaces (no framework deps)
├── application/      use cases (RAG query, document ingestion)
├── infrastructure/   llama.cpp, sentence-transformers, sqlite adapters
├── presentation/      FastAPI routes
├── config/            settings
└── container.py       dependency injection composition root
```

## Setup

Requires Python 3.11+ and a C++ toolchain (for llama-cpp-python's build).

```bash
git clone https://github.com/ELuD1308/OFFAS-AI.git
cd offas-ai
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Download the default quantized model (~2GB, one-time)
./scripts/download_model.sh

# Ingest the sample knowledge base into the local vector store
python -m scripts.ingest
```

## Running

```bash
python -m src.main
```

The API serves on `http://127.0.0.1:8000` by default (`/health`, `/query`).

Open `frontend/index.html` directly in a browser for the chat UI, or serve
it with any static file server.

## Benchmarking

```bash
python -m benchmarks.run_benchmark
```

Runs the sample question set and reports throughput (TPS) and peak RAM
against the same formula ADTC uses for `Sperf`/`Seff` scoring — see
[`benchmarks/run_benchmark.py`](benchmarks/run_benchmark.py). This is a
local sanity check; official scoring runs through the ADTC model profiler.

## Testing

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Application-layer use cases are tested against in-memory fakes of the
domain ports, so the full test suite runs in milliseconds with no model
weights required.

## Configuration

All settings are environment-variable driven (see `src/config/settings.py`),
with defaults tuned for the ADTC Standard Laptop:

| Variable | Default | Purpose |
|---|---|---|
| `KB_MODEL_PATH` | `models/qwen2.5-3b-instruct-q4_k_m.gguf` | GGUF model file |
| `KB_EMBEDDING_MODEL` | `BAAI/bge-small-en-v1.5` | Embedding model |
| `KB_N_CTX` | `4096` | Context window |
| `KB_N_THREADS` | auto | llama.cpp thread count |
| `KB_TOP_K` | `4` | Chunks retrieved per query |
| `KB_MAX_TOKENS` | `256` | Max generation length |

## License

MIT — see [LICENSE](LICENSE).
