import os
from typing import Dict, List, Optional, Any
import aiohttp
from ..base import BaseLLMProvider

class GrokProvider(BaseLLMProvider):
    def __init__(self, config_path: str = None):
        super().__init__(config_path)
        self.base_url = self.config.get("api_base", "https://api.grok.x.ai/v1")
        self.session = None

    async def _ensure_session(self):
        if self.session is None:
            self.session = aiohttp.ClientSession(
                headers={"Authorization": f"Bearer {self.api_key}"}
            )

    def _get_api_key(self) -> str:
        return os.getenv("GROK_API_KEY") or self.config.get("api_key")

    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        await self._ensure_session()
        model = model or self.default_model
        params = {**self._get_model_params(model), **kwargs}
        
        async with self.session.post(
            f"{self.base_url}/chat/completions",
            json={
                "model": model,
                "messages": messages,
                **params
            }
        ) as response:
            result = await response.json()
            return {
                "content": result["choices"][0]["message"]["content"],
                "model": result["model"],
                "usage": result["usage"]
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
        model: Optional[str] = None,
        **kwargs
    ) -> List[float]:
        await self._ensure_session()
        model = model or "grok-1-embedding"
        
        async with self.session.post(
            f"{self.base_url}/embeddings",
            json={
                "model": model,
                "input": text,
                **kwargs
            }
        ) as response:
            result = await response.json()
            return result["data"][0]["embedding"]

    def _get_model_params(self, model_id: str) -> Dict[str, Any]:
        for model in self.config["models"]:
            if model["id"] == model_id:
                return model.get("parameters", {})
        return {}
