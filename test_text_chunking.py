
import pytest

from app.services.document_processor import DocumentProcessor


def test_split_text_creates_chunks():

    text = "A" * 1200

    chunks = DocumentProcessor.split_text(
        text,
        chunk_size=500,
        overlap=100
    )

    assert len(chunks) == 3


def test_split_text_overlap():

    text = "ABCDEFGHIJKLMNOPQRSTUVWXYZ" * 20

    chunks = DocumentProcessor.split_text(
        text,
        chunk_size=100,
        overlap=20
    )

    assert chunks[0][-20:] == chunks[1][:20]


def test_split_text_empty_input():

    with pytest.raises(ValueError):
        DocumentProcessor.split_text("")


def test_split_text_invalid_chunk_size():

    with pytest.raises(ValueError):
        DocumentProcessor.split_text(
            "Sample contract text",
            chunk_size=0
        )


def test_split_text_invalid_overlap():

    with pytest.raises(ValueError):
        DocumentProcessor.split_text(
            "Sample contract text",
            chunk_size=100,
            overlap=100
        )
