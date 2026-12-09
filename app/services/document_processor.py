
from pathlib import Path

import pymupdf
from docx import Document


class DocumentProcessor:

    @staticmethod
    def extract_pdf_text(file_path: str) -> str:
        """Extract text from a PDF document."""

        text = ""

        with pymupdf.open(file_path) as pdf:
            for page in pdf:
                text += page.get_text() + "\n"

        return text.strip()

    @staticmethod
    def extract_docx_text(file_path: str) -> str:
        """Extract text from a DOCX document."""

        document = Document(file_path)

        paragraphs = [
            paragraph.text
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        ]

        return "\n".join(paragraphs)

    @staticmethod
    def extract_text(file_path: str) -> str:
        """Extract text based on document extension."""

        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        extension = path.suffix.lower()

        if extension == ".pdf":
            return DocumentProcessor.extract_pdf_text(file_path)

        elif extension == ".docx":
            return DocumentProcessor.extract_docx_text(file_path)

        else:
            raise ValueError(
                "Unsupported file format. Only PDF and DOCX are supported."
            )

    @staticmethod
    def split_text(
        text: str,
        chunk_size: int = 500,
        overlap: int = 100
    ) -> list[str]:
        """Split text into overlapping chunks."""

        if not text or not text.strip():
            raise ValueError("Text cannot be empty.")

        if chunk_size <= 0:
            raise ValueError("Chunk size must be greater than zero.")

        if overlap < 0 or overlap >= chunk_size:
            raise ValueError(
                "Overlap must be non-negative and smaller than chunk size."
            )

        # Normalize whitespace
        text = " ".join(text.split())

        chunks = []
        start = 0

        while start < len(text):

            end = start + chunk_size

            chunk = text[start:end].strip()

            if chunk:
                chunks.append(chunk)

            start += chunk_size - overlap

        return chunks
