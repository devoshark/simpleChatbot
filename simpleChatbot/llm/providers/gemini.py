from google import genai
from google.genai import types

from llm.base import BaseLLM


class GeminiProvider(BaseLLM):
    def __init__(self, api_key=None, model=None, host=None):
        if not api_key:
            raise ValueError("Clé API Google Gemini manquante. Saisissez-la dans la barre latérale.")
        self.client = genai.Client(api_key=api_key)
        self.model = model or "gemini-2.5-flash"

    def generate(self, system_prompt, prompt):
        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=0.2,
            ),
        )
        return (response.text or "").strip()
