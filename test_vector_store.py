
import pytest

from app.services.vector_store import VectorStore


def test_save_and_get_chunks(tmp_path):
    store = VectorStore(str(tmp_path / "embeddings.json"))

    chunks = ["Payment is due within 30 days.", "The agreement lasts one year."]
    embeddings = [[0.1, 0.2], [0.3, 0.4]]

    saved = store.save_chunks("doc-123", chunks, embeddings)

    assert len(saved) == 2

    retrieved = store.get_document_chunks("doc-123")

    assert len(retrieved) == 2
    assert retrieved[0]["text"] == chunks[0]
    assert retrieved[0]["embedding"] == embeddings[0]


def test_saving_again_replaces_old_chunks(tmp_path):
    store = VectorStore(str(tmp_path / "embeddings.json"))

    store.save_chunks("doc-123", ["Old text"], [[0.1, 0.2]])
    store.save_chunks("doc-123", ["New text"], [[0.3, 0.4]])

    retrieved = store.get_document_chunks("doc-123")

    assert len(retrieved) == 1
    assert retrieved[0]["text"] == "New text"


def test_delete_document_chunks(tmp_path):
    store = VectorStore(str(tmp_path / "embeddings.json"))

    store.save_chunks("doc-123", ["Sample text"], [[0.1, 0.2]])

    deleted = store.delete_document_chunks("doc-123")

    assert deleted == 1
    assert store.get_document_chunks("doc-123") == []


def test_mismatched_chunks_and_embeddings(tmp_path):
    store = VectorStore(str(tmp_path / "embeddings.json"))

    with pytest.raises(ValueError):
        store.save_chunks(
            "doc-123",
            ["First chunk", "Second chunk"],
            [[0.1, 0.2]]
        )


def test_empty_chunks_are_rejected(tmp_path):
    store = VectorStore(str(tmp_path / "embeddings.json"))

    with pytest.raises(ValueError):
        store.save_chunks("doc-123", [], [])


def test_empty_document_id_is_rejected(tmp_path):
    store = VectorStore(str(tmp_path / "embeddings.json"))

    with pytest.raises(ValueError):
        store.save_chunks("", ["Sample text"], [[0.1, 0.2]])
