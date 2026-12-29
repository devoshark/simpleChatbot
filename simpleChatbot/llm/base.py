from abc import ABC, abstractmethod


class BaseLLM(ABC):
    """Common interface implemented by every LLM provider."""

    @abstractmethod
    def generate(self, system_prompt: str, prompt: str) -> str:
        raise NotImplementedError
