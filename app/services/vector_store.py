
import json
from pathlib import Path
from uuid import uuid4


class VectorStore:

    def __init__(self, storage_path: str = "storage/embeddings.json"):
        self.storage_path = Path(storage_path)
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)

        if not self.storage_path.exists():
            self.storage_path.write_text("[]", encoding="utf-8")

    def _load(self) -> list[dict]:
        with open(self.storage_path, "r", encoding="utf-8") as file:
            return json.load(file)

    def _save(self, records: list[dict]) -> None:
        with open(self.storage_path, "w", encoding="utf-8") as file:
            json.dump(records, file, indent=4)

    def save_chunks(
        self,
        document_id: str,
        chunks: list[str],
        embeddings: list[list[float]]
    ) -> list[dict]:
        """Save text chunks and their embedding vectors."""

        if not document_id.strip():
            raise ValueError("Document ID cannot be empty.")

        if not chunks:
            raise ValueError("Chunks cannot be empty.")

        if len(chunks) != len(embeddings):
            raise ValueError("Each chunk must have one embedding.")

        records = self._load()

        # Replace previously stored chunks for this document.
        records = [
            record for record in records
            if record["document_id"] != document_id
        ]

        new_records = []

        for index, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            if not chunk.strip():
                raise ValueError("Chunks cannot contain empty text.")

            if not embedding:
                raise ValueError("Embeddings cannot be empty.")

            new_records.append({
                "id": str(uuid4()),
                "document_id": document_id,
                "chunk_index": index,
                "text": chunk,
                "embedding": embedding
            })

        records.extend(new_records)
        self._save(records)

        return new_records

    def get_document_chunks(self, document_id: str) -> list[dict]:
        """Get all stored chunks for a document."""

        records = self._load()

        return [
            record for record in records
            if record["document_id"] == document_id
        ]

    def delete_document_chunks(self, document_id: str) -> int:
        """Delete all stored chunks for a document."""

        records = self._load()

        remaining_records = [
            record for record in records
            if record["document_id"] != document_id
        ]

        deleted_count = len(records) - len(remaining_records)

        self._save(remaining_records)

        return deleted_count


vector_store = VectorStore()
