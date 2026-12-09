
from groq import Groq
from google import genai

from app.core.config import settings


class AIService:

    def __init__(self):
        self.groq_client = None
        self.gemini_client = None

        if settings.GROQ_API_KEY:
            self.groq_client = Groq(
                api_key=settings.GROQ_API_KEY
            )

        if settings.GEMINI_API_KEY:
            self.gemini_client = genai.Client(
                api_key=settings.GEMINI_API_KEY
            )

    def check_providers(self):
        return {
            "groq_configured": self.groq_client is not None,
            "gemini_configured": self.gemini_client is not None
        }


    def generate_with_groq(self, prompt: str) -> str:
        if self.groq_client is None:
            raise ValueError("Groq API key is not configured.")

        if not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        response = self.groq_client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            max_completion_tokens=4096
        )

        content = response.choices[0].message.content

        if not content:
            raise ValueError("Groq returned an empty response.")

        return content


        return response.choices[0].message.content

    def generate_with_gemini(self, prompt: str) -> str:
        """Generate a response using Gemini."""

        if self.gemini_client is None:
            raise ValueError("Gemini API key is not configured.")

        if not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        response = self.gemini_client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=prompt
        )

        if not response.text:
            raise ValueError("Gemini returned an empty response.")

        return response.text


ai_service = AIService()
