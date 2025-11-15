import os
from typing import Dict, List, Optional, Any
import google.generativeai as genai
from ..base import BaseLLMProvider

class GeminiProvider(BaseLLMProvider):
    def __init__(self, config_path: str = None):
        super().__init__(config_path)
        genai.configure(api_key=self.api_key)

    def _get_api_key(self) -> str:
        return os.getenv("GEMINI_API_KEY") or self.config.get("api_key")

    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        model = model or self.default_model
        params = {**self._get_model_params(model), **kwargs}
        
        # Convert messages to Gemini format
        gemini_messages = []
        for msg in messages:
            if msg["role"] == "system":
                # Add system message as user message at the start
                gemini_messages.append({"role": "user", "parts": [msg["content"]]})
            else:
                gemini_messages.append({
                    "role": "model" if msg["role"] == "assistant" else "user",
                    "parts": [msg["content"]]
                })

        chat = genai.GenerativeModel(model_name=model).start_chat(
            history=gemini_messages[:-1] if gemini_messages else []
        )
        
        response = await chat.send_message_async(
            gemini_messages[-1]["parts"][0],
            generation_config=params
        )

        return {
            "content": response.text,
            "model": model,
            "usage": {
                "prompt_tokens": response.prompt_token_count,
                "completion_tokens": response.candidates[0].token_count,
                "total_tokens": response.prompt_token_count + response.candidates[0].token_count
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
        model: Optional[str] = "embedding-001",
        **kwargs
    ) -> List[float]:
        model = genai.GenerativeModel(model_name=model)
        result = await model.embed_content_async(text)
        return result.values

    def _get_model_params(self, model_id: str) -> Dict[str, Any]:
        for model in self.config["models"]:
            if model["id"] == model_id:
                return model.get("parameters", {})
        return {}
