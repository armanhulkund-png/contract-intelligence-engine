
import json
from pathlib import Path
from typing import Any


class DocumentStore:
    def __init__(self, storage_path: str = "storage/documents.json"):
        self.storage_path = Path(storage_path)
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)

        if not self.storage_path.exists():
            self.storage_path.write_text("{}", encoding="utf-8")

    def _read_data(self) -> dict[str, Any]:
        with self.storage_path.open("r", encoding="utf-8") as file:
            return json.load(file)

    def _write_data(self, data: dict[str, Any]) -> None:
        with self.storage_path.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)

    def save_document(self, document: dict[str, Any]) -> None:
        data = self._read_data()
        document_id = document["document_id"]
        data[document_id] = document
        self._write_data(data)

    def get_document(self, document_id: str) -> dict[str, Any] | None:
        data = self._read_data()
        return data.get(document_id)

    def list_documents(self) -> list[dict[str, Any]]:
        data = self._read_data()
        return list(data.values())

    def delete_document(self, document_id: str) -> bool:
        data = self._read_data()

        if document_id not in data:
            return False

        del data[document_id]
        self._write_data(data)
        return True
