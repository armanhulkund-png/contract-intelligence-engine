
import pytest

from app.services.qa_service import QAService


def test_build_qa_prompt():
    context = [
        {
            "text": "Payment must be completed within 30 days.",
            "chunk_index": 0,
            "similarity_score": 1.0
        }
    ]

    prompt = QAService.build_qa_prompt(
        "When is payment due?",
        context
    )

    assert "Payment must be completed within 30 days." in prompt
    assert "When is payment due?" in prompt
    assert "ONLY" in prompt


def test_invalid_provider():
    service = QAService()

    with pytest.raises(ValueError):
        service.answer_question(
            "doc-123",
            "When is payment due?",
            provider="openai"
        )


def test_empty_question():
    service = QAService()

    with pytest.raises(ValueError):
        service.answer_question(
            "doc-123",
            ""
        )


def test_empty_document_id():
    service = QAService()

    with pytest.raises(ValueError):
        service.answer_question(
            "",
            "When is payment due?"
        )


def test_no_relevant_chunks(monkeypatch):
    import app.services.qa_service as qa_module

    monkeypatch.setattr(
        qa_module.retrieval_service,
        "retrieve_relevant_chunks",
        lambda **kwargs: []
    )

    service = QAService()

    with pytest.raises(ValueError):
        service.answer_question(
            "doc-123",
            "When is payment due?"
        )
