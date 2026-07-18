from src.application.answer_support_query import AnswerSupportQueryUseCase
from src.domain.entities import KnowledgeChunk
from tests.fakes import FakeEmbeddingModel, FakeLanguageModel, FakeVectorStore


def make_use_case(canned_response: str = "This is a test answer."):
    embedding_model = FakeEmbeddingModel()
    vector_store = FakeVectorStore()
    language_model = FakeLanguageModel(canned_response=canned_response)

    vector_store.add(
        [
            KnowledgeChunk(
                id="1",
                text="PINs can be reset via the self-service USSD flow.",
                source_doc="account_setup.md",
            )
        ]
    )

    use_case = AnswerSupportQueryUseCase(
        embedding_model=embedding_model,
        vector_store=vector_store,
        language_model=language_model,
        top_k=4,
    )
    return use_case, language_model


def test_returns_generated_answer_text():
    use_case, _ = make_use_case(canned_response="Reset your PIN via USSD.")

    result = use_case.execute("How do I reset my PIN?")

    assert result.answer_text == "Reset your PIN via USSD."


def test_includes_retrieved_sources_in_result():
    use_case, _ = make_use_case()

    result = use_case.execute("How do I reset my PIN?")

    assert len(result.sources) == 1
    assert result.sources[0].chunk.source_doc == "account_setup.md"


def test_prompt_includes_retrieved_context_and_question():
    use_case, language_model = make_use_case()

    use_case.execute("How do I reset my PIN?")

    assert "How do I reset my PIN?" in language_model.last_prompt
    assert "self-service USSD flow" in language_model.last_prompt
    assert "account_setup.md" in language_model.last_prompt


def test_tracks_latency_and_token_count():
    use_case, _ = make_use_case(canned_response="one two three")

    result = use_case.execute("How do I reset my PIN?")

    assert result.latency_ms >= 0
    assert result.tokens_generated == 3
