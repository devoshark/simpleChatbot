from llm.base import BaseLLM


class LLMManager:
    """Creates the selected provider without coupling it to the RAG pipeline."""

    def __init__(self):
        self.provider: BaseLLM | None = None
        self.provider_name: str | None = None

    def set_provider(self, provider_name: str, api_key=None, model=None, host=None):
        name = (provider_name or "").strip().lower()

        if name == "gemini":
            from llm.providers.gemini import GeminiProvider
            provider_class = GeminiProvider
        elif name == "openai":
            from llm.providers.openai import OpenAIProvider
            provider_class = OpenAIProvider
        elif name == "groq":
            from llm.providers.groq import GroqProvider
            provider_class = GroqProvider
        elif name == "ollama":
            from llm.providers.ollama import OllamaProvider
            provider_class = OllamaProvider
        else:
            raise ValueError(f"Fournisseur non pris en charge : {name}")

        self.provider = provider_class(api_key=api_key, model=model, host=host)
        self.provider_name = name
        return self

    def generate(self, system_prompt: str, prompt: str) -> str:
        if self.provider is None:
            raise RuntimeError("Aucun fournisseur LLM n'a été configuré.")
        return self.provider.generate(system_prompt, prompt)
