# OFFAS AI — Technical Report

## 1. Problem

Small and medium enterprises across Africa often operate in environments where
continuous internet connectivity, cloud infrastructure, and recurring API costs
cannot be assumed.

Customer support teams such as mobile money agents, microfinance operators, and
market vendors frequently need quick access to policies, FAQs, product
documentation, transaction procedures, and security guidance.

OFFAS AI addresses this problem by providing an on-device customer support and
knowledge-base assistant that operates entirely locally. Instead of sending
customer questions to a cloud service, OFFAS retrieves relevant information
from a local knowledge base and uses a quantized language model to generate a
grounded response with source information.

The target environment is the ADTC Standard Laptop profile: 8 GB RAM,
integrated graphics, and no discrete GPU.

The system is designed to continue functioning without an internet connection
during inference and does not require API keys or cloud inference services.

## 2. Design Decisions

### Local language model

OFFAS uses Qwen2.5-3B-Instruct in GGUF Q4_K_M quantization and runs the model
through llama.cpp.

The 3B parameter model provides a practical balance between language capability
and the memory constraints of an 8 GB laptop.

Q4_K_M quantization substantially reduces the memory footprint compared with
running the model at full precision, making local inference practical on
CPU-only hardware.

### Retrieval-Augmented Generation

OFFAS uses a Retrieval-Augmented Generation (RAG) architecture.

A user query is first converted into an embedding and compared against the
locally stored knowledge base. The most relevant passages are then supplied
as context to the local language model.

The conceptual pipeline is:

\[
\text{Query}
\rightarrow
\text{Embedding}
\rightarrow
\text{Retrieval}
\rightarrow
\text{Context}
\rightarrow
\text{Local LLM}
\rightarrow
\text{Grounded Answer}
\]

The system retrieves a limited number of relevant chunks before generation,
reducing unnecessary context and helping keep inference efficient.

### Clean Architecture

The application was structured using dependency inversion so that the core
business logic does not depend directly on a particular LLM, embedding model,
or vector-store implementation.

The major layers are:

- `domain` — entities and port interfaces
- `application` — RAG query and document-ingestion use cases
- `infrastructure` — llama.cpp, embeddings, and SQLite adapters
- `presentation` — FastAPI API
- `config` — application configuration
- `container.py` — dependency-injection composition root

This allows components such as the language model, embedding model, and vector
store to be replaced without rewriting the application layer.

### Offline-first design

No external network service is required during inference.

Model weights are downloaded separately during setup, while the actual
application uses local model files, local embeddings, and a local vector store.

This separation is important for environments where connectivity is expensive,
unreliable, or unavailable.

## 3. Constraints

The primary constraint was the ADTC Standard Laptop profile:

- 8 GB RAM
- 4 CPU cores
- Integrated graphics
- No discrete GPU
- Ubuntu 22.04 target environment
- llama.cpp as the required inference runtime
- GGUF model format
- No external network calls during evaluation

These constraints influenced the model selection, quantization level, context
size, number of retrieved chunks, and maximum generation length.

OFFAS uses a Q4_K_M quantized 3B model rather than a substantially larger
model in order to keep local inference within the available memory budget.

The system configuration includes parameters such as:

- Context window: 4096 tokens
- Retrieved chunks: 4
- Maximum generated tokens: 256
- CPU thread count: automatically configurable

## 4. Benchmarks

Benchmarking is performed locally using the project's benchmark tooling and
the ADTC profiling methodology.

The benchmark measures inference throughput and memory usage. The objective is
to evaluate the trade-off between model capability, response speed, and
resource consumption under constrained hardware.

Final benchmark values will be reported from the ADTC profiler rather than
estimated manually.

| Metric | Result |
|---|---:|
| Inference throughput | TBD |
| Peak RAM usage | TBD |
| ADTC performance score | TBD |
| ADTC efficiency score | TBD |

## 5. Challenges

One of the main engineering challenges was making the local inference stack
work reliably within the development environment.

The project initially encountered platform-specific dependency issues when
building `llama-cpp-python` on Windows because the required native C/C++
compiler toolchain was unavailable.

The development environment also exposed compatibility issues between the
Python version, scientific-computing dependencies, and native model-runtime
packages.

Another challenge involved obtaining and validating the GGUF model weights.
Interrupted downloads resulted in incomplete model files that appeared to
have a valid GGUF header but failed during model loading because tensor data
was incomplete.

These failures reinforced the importance of validating model files rather
than assuming that a successful download command necessarily produced a
complete model.

## 6. Accomplishments

OFFAS AI provides a complete local RAG pipeline capable of combining:

1. Local document ingestion
2. Local embeddings
3. Local vector retrieval
4. Quantized local LLM inference
5. Grounded responses
6. Source-aware answers
7. An API interface
8. A browser-based chat interface

The application is structured so that its core business logic remains
independent of the underlying inference and storage implementations.

The system was also designed specifically around the ADTC laptop constraints
rather than assuming access to a GPU or cloud infrastructure.

## 7. What We Learned

Building OFFAS demonstrated that deploying an LLM locally is not simply a
matter of downloading a model and running inference.

The practical system requires careful consideration of:

- model size
- quantization
- memory consumption
- CPU inference performance
- dependency compatibility
- document retrieval
- context size
- model-file integrity
- offline operation

We also learned that RAG can make a relatively small local model substantially
more useful for domain-specific support because the model can rely on retrieved
knowledge rather than attempting to memorize the entire knowledge base.

## 8. What's Next

The next stage of OFFAS is to improve its enterprise capabilities.

Future work includes:

- permission-aware document retrieval
- integration with existing enterprise identity systems
- stronger document ingestion pipelines
- improved retrieval and ranking
- multilingual African-language support
- better resource optimization
- stronger evaluation against hidden domain-specific prompts
- deployment tooling for non-technical organizations

The long-term goal is to turn OFFAS from an offline customer-support
prototype into a general-purpose local enterprise knowledge assistant that
can operate securely on ordinary hardware without mandatory cloud
infrastructure.