
from pathlib import Path

from app.services.document_store import DocumentStore
from app.services.document_processor import DocumentProcessor
from app.services.embedding_service import embedding_service
from app.services.vector_store import vector_store
from app.services.qa_service import qa_service


def main():
    document_id = input("Enter your uploaded document ID: ").strip()

    # 1. Find the uploaded document
    document = DocumentStore().get_document(document_id)

    if document is None:
        print("Document not found.")
        return

    file_path = Path(document["file_path"])

    if not file_path.exists():
        print("Uploaded document file not found.")
        return

    # 2. Extract contract text
    text = DocumentProcessor.extract_text(str(file_path))

    if not text.strip():
        print("No readable contract text found.")
        return

    # 3. Split text into chunks
    chunks = DocumentProcessor.split_text(text)

    print(f"\nCreated {len(chunks)} contract chunks.")

    # 4. Generate embeddings
    embeddings = [
        embedding_service.generate_embedding(chunk)
        for chunk in chunks
    ]

    print("Generated embeddings successfully.")

    # 5. Store chunks and embeddings
    vector_store.save_chunks(
        document_id,
        chunks,
        embeddings
    )

    print("Contract indexed successfully.")

    # 6. Ask a question
    question = "When must the client make payment?"

    print(f"\nQuestion: {question}")

    # 7. Test both AI providers
    for provider in ["groq", "gemini"]:
        print(f"\n{'=' * 15} {provider.upper()} {'=' * 15}")

        try:
            result = qa_service.answer_question(
                document_id=document_id,
                question=question,
                provider=provider
            )

            print("\nAnswer:")
            print(result["answer"])

            print("\nRetrieved contract passages:")
            for source in result["sources"]:
                print(f"\nChunk {source['chunk_index']}:")
                print(source["text"])
                print(
                    "Similarity:",
                    round(source["similarity_score"], 4)
                )

        except Exception as error:
            print(f"Provider test failed: {error}")


if __name__ == "__main__":
    main()
