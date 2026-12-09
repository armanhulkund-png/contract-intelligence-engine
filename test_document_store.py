
from app.services.document_store import DocumentStore

# Use a separate test file so real document data is untouched
store = DocumentStore("storage/test_documents.json")

# 1. Test saving a document
sample_document = {
    "document_id": "test-001",
    "filename": "sample_contract.pdf",
    "file_type": ".pdf",
    "text_length": 1500
}

store.save_document(sample_document)
print("Save document:", "PASSED" if store.get_document("test-001") else "FAILED")

# 2. Test retrieving a document
retrieved = store.get_document("test-001")
print("Get document:", "PASSED" if retrieved == sample_document else "FAILED")

# 3. Test listing documents
documents = store.list_documents()
print("List documents:", "PASSED" if len(documents) == 1 else "FAILED")

# 4. Test deleting a document
deleted = store.delete_document("test-001")
print("Delete document:", "PASSED" if deleted else "FAILED")

# 5. Confirm deleted document is no longer available
print(
    "Verify deletion:",
    "PASSED" if store.get_document("test-001") is None else "FAILED"
)

# Clean up test file
store.storage_path.unlink(missing_ok=True)

print("\nDOCUMENT STORE TESTS COMPLETED!")
