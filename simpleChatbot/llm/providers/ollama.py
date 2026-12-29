import ollama

from llm.base import BaseLLM


class OllamaProvider(BaseLLM):
    def __init__(self, api_key=None, model=None, host=None):
        self.client = ollama.Client(host=host or "http://localhost:11434")
        self.model = model or "llama3.2:3b"

    def generate(self, system_prompt, prompt):
        response = self.client.chat(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
            options={"temperature": 0.2},
        )
        return (response.message.content or "").strip()
