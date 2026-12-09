from google import genai
from google.genai import types

from app.core.config import settings


class EmbeddingService:

    MODEL = "gemini-embedding-001"
    DIMENSIONS = 768

    def __init__(self):
        if not settings.GEMINI_API_KEY:
            raise ValueError("Gemini API key is not configured.")

        self.client = genai.Client(
            api_key=settings.GEMINI_API_KEY
        )

    def generate_embedding(
        self,
        text: str,
        task_type: str = "RETRIEVAL_DOCUMENT"
    ) -> list[float]:

        if not text or not text.strip():
            raise ValueError("Text cannot be empty.")

        response = self.client.models.embed_content(
            model=self.MODEL,
            contents=text,
            config=types.EmbedContentConfig(
                task_type=task_type,
                output_dimensionality=self.DIMENSIONS
            )
        )

        if not response.embeddings:
            raise ValueError("Gemini returned no embeddings.")

        return response.embeddings[0].values


embedding_service = EmbeddingService()