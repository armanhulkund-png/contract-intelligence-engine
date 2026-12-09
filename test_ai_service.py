
from app.services.ai_service import ai_service

prompt = """
Explain what a confidentiality clause in a business contract means.
Answer in 2 short sentences.
"""

print("\n========== OPENAI TEST ==========")

try:
    openai_response = ai_service.generate_with_openai(prompt)
    print(openai_response)
    print("\nOpenAI API: SUCCESS")

except Exception as error:
    print("OpenAI API: FAILED")
    print(type(error).__name__, str(error))


print("\n========== GEMINI TEST ==========")

try:
    gemini_response = ai_service.generate_with_gemini(prompt)
    print(gemini_response)
    print("\nGemini API: SUCCESS")

except Exception as error:
    print("Gemini API: FAILED")
    print(type(error).__name__, str(error))
