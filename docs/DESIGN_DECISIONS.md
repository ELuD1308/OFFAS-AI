# Design Decisions

## Problem definition & context
Small and medium enterprises across Africa — mobile money agents,
microfinance operators, market vendors — run customer support largely
over voice calls and WhatsApp, staffed by people who must know a large
and frequently-changing body of policy (fees, limits, fraud patterns,
KYC tiers). A local, offline Q&A assistant lets a support agent (or
eventually a customer directly) get grounded, cited answers without a
data plan, a cloud LLM subscription, or dependence on head-office
call-center hours.

## Constraints
- **Hardware**: 8GB RAM, integrated graphics only, no discrete GPU —
  rules out anything that assumes CUDA or >4GB of headroom for a model.
- **Connectivity**: must run fully offline at inference time — no API
  calls, no telemetry, no cloud vector DB.
- **Power**: many target deployment sites have inconsistent grid power;
  CPU-only inference at a modest thread count reduces peak draw
  compared to trying to saturate all cores for marginal TPS gains.
- **Data**: knowledge base content (policies, FAQs) needs to be easy
  for a non-technical SME operator to update — plain markdown files,
  not a database migration.

## Alternatives considered

**Model runtime**: considered Ollama for convenience, but chose raw
llama-cpp-python for direct control over thread count and context
size during benchmarking, and to avoid an extra background daemon
process competing for the RAM budget.

**Vector store**: considered `sqlite-vec` (SQLite extension) and
`Chroma`, but chose a pure-Python cosine-similarity layer over plain
SQLite. At knowledge-base scale (hundreds to low thousands of chunks)
the performance difference is negligible, and this avoids a native
extension compilation step — meaningful for a one-command setup on a
constrained laptop.

**Embedding model**: `bge-small-en-v1.5` chosen over larger BGE/E5
variants for its small memory footprint and fast CPU encode time,
since embedding happens on every query, not just at ingest time.

**Chunking strategy**: fixed word-count windows with overlap rather
than sentence- or semantic-boundary chunking. Simpler, dependency-free,
and sufficient given the KB documents are already written in short,
self-contained paragraphs.

## Tools used
- **llama.cpp / llama-cpp-python** — CPU-optimized quantized inference.
- **sentence-transformers** — embedding generation.
- **FastAPI** — HTTP layer for the demo UI to call into.
- **SQLite** — zero-ops local persistence for both the vector store and
  (indirectly) the whole app's storage footprint.

## Performance & efficiency approach
See `benchmarks/run_benchmark.py`, which mirrors the official ADTC
scoring formula locally: it computes actual tokens/sec against the
`TPS_REFERENCE = 15.0` baseline and peak RSS against the `7GB` budget,
so we can catch regressions before submitting to the official model
profiler.
