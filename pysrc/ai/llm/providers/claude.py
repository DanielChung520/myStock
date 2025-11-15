import os
from typing import Dict, List, Optional, Any
import anthropic
from ..base import BaseLLMProvider

class ClaudeProvider(BaseLLMProvider):
    def __init__(self, config_path: str = None):
        super().__init__(config_path)
        self.client = anthropic.AsyncAnthropic(
            api_key=self.api_key
        )

    def _get_api_key(self) -> str:
        return os.getenv("CLAUDE_API_KEY") or self.config.get("api_key")

    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        model = model or self.default_model
        
        # Convert messages to Claude format
        system_message = next((msg["content"] for msg in messages if msg["role"] == "system"), None)
        conversation = []
        for msg in messages:
            if msg["role"] != "system":
                conversation.append({
                    "role": "assistant" if msg["role"] == "assistant" else "user",
                    "content": msg["content"]
                })

        params = {**self._get_model_params(model), **kwargs}
        
        response = await self.client.messages.create(
            model=model,
            messages=conversation,
            system=system_message,
            max_tokens=params.get("max_tokens", 4096),
            temperature=params.get("temperature", 0.7)
        )

        return {
            "content": response.content[0].text,
            "model": response.model,
            "usage": {
                "input_tokens": response.usage.input_tokens,
                "output_tokens": response.usage.output_tokens
            }
        }

    async def text_completion(
        self,
        prompt: str,
        model: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        messages = [{"role": "user", "content": prompt}]
        return await self.chat_completion(messages, model, **kwargs)

    async def embedding(
        self,
        text: str,
        model: Optional[str] = "claude-3-opus",
        **kwargs
    ) -> List[float]:
        response = await self.client.embeddings.create(
            model=model,
            input=text,
            **kwargs
        )
        return response.embedding

    def _get_model_params(self, model_id: str) -> Dict[str, Any]:
        for model in self.config["models"]:
            if model["id"] == model_id:
                return model.get("parameters", {})
        return {}
