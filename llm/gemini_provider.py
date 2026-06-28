import google.generativeai as genai
from typing import Any, Dict, List, Optional
from llm.base import BaseLLMProvider
from core.config import settings

class GeminiProvider(BaseLLMProvider):
    """Gemini model provider supporting Flash and Pro versions."""

    def __init__(self, model_name: str = "gemini-2.0-flash"):
        """Initialize the Gemini Provider with api key and target model name."""
        self.model_name = model_name
        # Configure API key
        if settings.GEMINI_API_KEY and settings.GEMINI_API_KEY != "your_gemini_api_key_here":
            genai.configure(api_key=settings.GEMINI_API_KEY)
        else:
            # Fallback to default credentials or warning
            pass

    def _get_model(self, system_instruction: Optional[str] = None) -> genai.GenerativeModel:
        return genai.GenerativeModel(
            model_name=self.model_name,
            system_instruction=system_instruction
        )

    async def generate(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        temperature: float = 0.7,
        max_output_tokens: Optional[int] = None,
        **kwargs: Any
    ) -> str:
        """Asynchronously generate content using the specified Gemini model."""
        model = self._get_model(system_instruction)
        generation_config = genai.types.GenerationConfig(
            temperature=temperature,
            max_output_tokens=max_output_tokens,
            **kwargs
        )
        # Use run_in_executor or direct async call if available.
        # google-generativeai package has .generate_content_async method.
        response = await model.generate_content_async(
            prompt,
            generation_config=generation_config
        )
        return response.text

    async def generate_chat(
        self,
        messages: List[Dict[str, str]],
        system_instruction: Optional[str] = None,
        temperature: float = 0.7,
        **kwargs: Any
    ) -> str:
        """Asynchronously run a chat session with history."""
        model = self._get_model(system_instruction)
        generation_config = genai.types.GenerationConfig(
            temperature=temperature,
            **kwargs
        )
        
        # Convert simple format [{"role": "user", "content": "..."}]
        # into Google's content structure.
        contents = []
        for msg in messages:
            role = msg.get("role", "user")
            # Map standard 'assistant' to Google's 'model'
            if role == "assistant":
                role = "model"
            contents.append({
                "role": role,
                "parts": [msg.get("content", "")]
            })
            
        response = await model.generate_content_async(
            contents,
            generation_config=generation_config
        )
        return response.text
