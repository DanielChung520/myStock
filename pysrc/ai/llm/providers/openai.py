import os
from typing import Dict, List, Optional, Any
import openai
from openai import AsyncOpenAI
from ..base import BaseLLMProvider
import configparser
from pathlib import Path

class OpenAIProvider(BaseLLMProvider):
    def __init__(self, config_path: str = None):
        # 如果沒有提供配置路徑，使用默認路徑
        if not config_path:
            config_path = Path(__file__).parent.parent.parent / "config" / "config.ini"
            
        # 讀取配置文件
        config = configparser.ConfigParser()
        config.read(config_path)
        
        # 獲取 API key
        self.api_key = config.get("api_keys", "OPENAI_API_KEY", fallback=None)
        if not self.api_key:
            self.api_key = os.getenv("OPENAI_API_KEY")
            
        if not self.api_key:
            raise ValueError("未找到 OpenAI API key")
            
        # 初始化客戶端
        self.client = AsyncOpenAI(
            api_key=self.api_key,
            base_url="https://api.openai.com/v1"
        )

    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        model = model or "gpt-3.5-turbo"
        response = await self.client.chat.completions.create(
            model=model,
            messages=messages,
            **kwargs
        )
        return {
            "content": response.choices[0].message.content,
            "model": response.model,
            "usage": {
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens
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
        model: Optional[str] = "text-embedding-3-small",
        **kwargs
    ) -> List[float]:
        try:
            response = await self.client.embeddings.create(
                model=model,
                input=text,
                **kwargs
            )
            return response.data[0].embedding
        except Exception as e:
            print(f"生成向量時發生錯誤: {str(e)}")
            # 返回零向量作為備用
            return [0.0] * 1536  # text-embedding-3-small 輸出1536維向量

    def _get_model_params(self, model_id: str) -> Dict[str, Any]:
        for model in self.config["models"]:
            if model["id"] == model_id:
                return model.get("parameters", {})
        return {}
