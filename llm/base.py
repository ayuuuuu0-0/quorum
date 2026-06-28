from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

class BaseLLMProvider(ABC):
    """Abstract base class representing an LLM Provider interface."""

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        temperature: float = 0.7,
        max_output_tokens: Optional[int] = None,
        **kwargs: Any
    ) -> str:
        """Generate text from a prompt.

        Args:
            prompt: Input text prompt.
            system_instruction: Instruction guiding the model's persona/behavior.
            temperature: Sampling temperature.
            max_output_tokens: Maximum tokens to generate.
            **kwargs: Extra model settings.

        Returns:
            The generated response string.
        """
        pass

    @abstractmethod
    async def generate_chat(
        self,
        messages: List[Dict[str, str]],
        system_instruction: Optional[str] = None,
        temperature: float = 0.7,
        **kwargs: Any
    ) -> str:
        """Generate text from a chat history list of message objects.

        Args:
            messages: List of message dicts (e.g. [{"role": "user", "content": "..."}]).
            system_instruction: Instruction guiding the model's persona/behavior.
            temperature: Sampling temperature.
            **kwargs: Extra model settings.

        Returns:
            The model response string.
        """
        pass
