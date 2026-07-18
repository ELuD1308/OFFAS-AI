from pydantic import BaseModel


class QueryRequest(BaseModel):
    question: str


class SourceResponse(BaseModel):
    source_doc: str
    text: str
    score: float


class QueryResponse(BaseModel):
    answer: str
    sources: list[SourceResponse]
    latency_ms: float
    tokens_generated: int


class HealthResponse(BaseModel):
    status: str
    knowledge_base_size: int
