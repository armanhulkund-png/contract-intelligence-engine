
from app.services.retrieval_service import retrieval_service
from app.services.ai_service import ai_service


class QAService:

    @staticmethod
    def build_qa_prompt(question: str, context: list[dict]) -> str:
        """Build a prompt using retrieved contract passages."""

        context_text = "\n\n".join(
            [
                f"Passage {index + 1}:\n{chunk['text']}"
                for index, chunk in enumerate(context)
            ]
        )

        return f"""
You are a contract analysis assistant.

Answer the user's question using ONLY the contract passages
provided below.

Rules:
1. Do not invent facts or assume missing information.
2. If the passages do not contain the answer, clearly say:
   "The available contract passages do not contain enough
   information to answer this question."
3. Explain the answer in simple, professional language.
4. Mention which passage numbers support your answer.
5. If a relevant detail is missing, explicitly mention it.

CONTRACT PASSAGES:

{context_text}

USER QUESTION:
{question}

Provide your answer:
"""

    def answer_question(
        self,
        document_id: str,
        question: str,
        provider: str = "groq",
        top_k: int = 3
    ) -> dict:
        """Answer a question using relevant contract passages."""

        if not document_id.strip():
            raise ValueError("Document ID cannot be empty.")

        if not question.strip():
            raise ValueError("Question cannot be empty.")

        provider = provider.lower().strip()

        if provider not in ["groq", "gemini"]:
            raise ValueError("Provider must be either 'groq' or 'gemini'.")

        relevant_chunks = retrieval_service.retrieve_relevant_chunks(
            document_id=document_id,
            question=question,
            top_k=top_k
        )

        if not relevant_chunks:
            raise ValueError(
                "No stored contract passages found for this document."
            )

        prompt = self.build_qa_prompt(question, relevant_chunks)

        if provider == "groq":
            answer = ai_service.generate_with_groq(prompt)
        else:
            answer = ai_service.generate_with_gemini(prompt)

        return {
            "document_id": document_id,
            "question": question,
            "provider": provider,
            "answer": answer,
            "sources": [
                {
                    "chunk_index": chunk["chunk_index"],
                    "text": chunk["text"],
                    "similarity_score": chunk["similarity_score"]
                }
                for chunk in relevant_chunks
            ]
        }


qa_service = QAService()
