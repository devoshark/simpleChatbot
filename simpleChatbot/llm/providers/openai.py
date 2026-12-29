from openai import OpenAI

from llm.base import BaseLLM


class OpenAIProvider(BaseLLM):
    def __init__(self, api_key=None, model=None, host=None):
        if not api_key:
            raise ValueError("Clé API OpenAI manquante. Saisissez-la dans la barre latérale.")
        self.client = OpenAI(api_key=api_key)
        self.model = model or "gpt-4.1-mini"

    def generate(self, system_prompt, prompt):
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
        )
        return (response.choices[0].message.content or "").strip()
