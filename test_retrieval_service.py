
import pytest

from app.services.retrieval_service import RetrievalService


def test_cosine_similarity():
    score = RetrievalService.cosine_similarity(
        [1, 0, 0],
        [1, 0, 0]
    )

    assert score == pytest.approx(1.0)


def test_opposite_vectors():
    score = RetrievalService.cosine_similarity(
        [1, 0],
        [-1, 0]
    )

    assert score == pytest.approx(-1.0)


def test_perpendicular_vectors():
    score = RetrievalService.cosine_similarity(
        [1, 0],
        [0, 1]
    )

    assert score == pytest.approx(0.0)


def test_different_vector_dimensions():
    with pytest.raises(ValueError):
        RetrievalService.cosine_similarity(
            [1, 2],
            [1, 2, 3]
        )


def test_empty_vectors():
    with pytest.raises(ValueError):
        RetrievalService.cosine_similarity([], [])


def test_zero_vector():
    score = RetrievalService.cosine_similarity(
        [0, 0],
        [1, 2]
    )

    assert score == 0.0

from app.services.retrieval_service import RetrievalService


def test_retrieve_relevant_chunks(monkeypatch, tmp_path):
    from app.services.vector_store import VectorStore
    import app.services.retrieval_service as retrieval_module

    store = VectorStore(str(tmp_path / "embeddings.json"))

    store.save_chunks(
        "doc-123",
        [
            "Payment must be completed within 30 days.",
            "The agreement is governed by Indian law.",
            "The contract lasts for one year."
        ],
        [
            [1.0, 0.0, 0.0],
            [0.0, 1.0, 0.0],
            [0.0, 0.0, 1.0]
        ]
    )

    monkeypatch.setattr(
        retrieval_module,
        "vector_store",
        store
    )

    monkeypatch.setattr(
        retrieval_module.embedding_service,
        "generate_embedding",
        lambda question: [1.0, 0.0, 0.0]
    )

    service = RetrievalService()

    results = service.retrieve_relevant_chunks(
        "doc-123",
        "When is payment due?",
        top_k=2
    )

    assert len(results) == 2
    assert results[0]["text"] == "Payment must be completed within 30 days."
    assert results[0]["similarity_score"] == pytest.approx(1.0)


def test_retrieve_chunks_for_unknown_document():
    service = RetrievalService()

    results = service.retrieve_relevant_chunks(
        "unknown-document",
        "What is the payment deadline?"
    )

    assert results == []
