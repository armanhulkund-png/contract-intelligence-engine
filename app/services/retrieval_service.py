
import math

from app.services.vector_store import vector_store
from app.services.embedding_service import embedding_service


class RetrievalService:

    @staticmethod
    def cosine_similarity(
        vector_a: list[float],
        vector_b: list[float]
    ) -> float:
        """Calculate cosine similarity between two vectors."""

        if len(vector_a) != len(vector_b):
            raise ValueError("Vectors must have the same dimensions.")

        if not vector_a or not vector_b:
            raise ValueError("Vectors cannot be empty.")

        dot_product = sum(
            a * b for a, b in zip(vector_a, vector_b)
        )

        magnitude_a = math.sqrt(sum(a * a for a in vector_a))
        magnitude_b = math.sqrt(sum(b * b for b in vector_b))

        if magnitude_a == 0 or magnitude_b == 0:
            return 0.0

        return dot_product / (magnitude_a * magnitude_b)

    def retrieve_relevant_chunks(
        self,
        document_id: str,
        question: str,
        top_k: int = 3
    ) -> list[dict]:
        """Find the most relevant chunks for a question."""

        if not document_id.strip():
            raise ValueError("Document ID cannot be empty.")

        if not question.strip():
            raise ValueError("Question cannot be empty.")

        if top_k <= 0:
            raise ValueError("top_k must be greater than zero.")

        stored_chunks = vector_store.get_document_chunks(document_id)

        if not stored_chunks:
            return []

        question_embedding = embedding_service.generate_embedding(question)

        scored_chunks = []

        for chunk in stored_chunks:
            score = self.cosine_similarity(
                question_embedding,
                chunk["embedding"]
            )

            scored_chunks.append({
                "text": chunk["text"],
                "chunk_index": chunk["chunk_index"],
                "similarity_score": score
            })

        scored_chunks.sort(
            key=lambda item: item["similarity_score"],
            reverse=True
        )

        return scored_chunks[:top_k]


retrieval_service = RetrievalService()
