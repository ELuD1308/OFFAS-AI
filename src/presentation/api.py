"""FastAPI presentation layer.

Thin HTTP adapter over the application use cases — no business logic
lives here. Routes translate HTTP requests into use case calls and
domain results back into response schemas.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from src.container import get_answer_support_query_use_case, get_vector_store
from src.presentation.schemas import (
    HealthResponse,
    QueryRequest,
    QueryResponse,
    SourceResponse,
)

app = FastAPI(
    title="KB Copilot",
    description="On-device customer support Q&A assistant — ADTC 2026",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    vector_store = get_vector_store()
    return HealthResponse(status="ok", knowledge_base_size=vector_store.count())


@app.post("/query", response_model=QueryResponse)
def query(request: QueryRequest) -> QueryResponse:
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="question must not be empty")

    use_case = get_answer_support_query_use_case()
    result = use_case.execute(request.question)

    return QueryResponse(
        answer=result.answer_text,
        sources=[
            SourceResponse(
                source_doc=r.chunk.source_doc, text=r.chunk.text, score=r.score
            )
            for r in result.sources
        ],
        latency_ms=result.latency_ms,
        tokens_generated=result.tokens_generated,
    )
