from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
import json
import os
from pathlib import Path

class BaseLLMProvider(ABC):
    def __init__(self, config_path: str = None):
        self.config = self._load_config(config_path)
        self.api_key = self._get_api_key()
        self.default_model = self.config.get("default_model")
        self.retry_settings = self.config.get("retry_settings", {})
        self.rate_limits = self.config.get("rate_limits", {})

    def _load_config(self, config_path: Optional[str] = None) -> Dict:
        if not config_path:
            config_path = Path(__file__).parent / "config" / "models.json"
        
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
            provider_name = self.__class__.__name__.lower().replace('provider', '')
            return config["providers"][provider_name]

    @abstractmethod
    def _get_api_key(self) -> str:
        """從環境變量或配置文件獲取 API key"""
        pass

    @abstractmethod
    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """執行聊天完成請求"""
        pass

    @abstractmethod
    async def text_completion(
        self,
        prompt: str,
        model: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """執行文本完成請求"""
        pass

    @abstractmethod
    async def embedding(
        self,
        text: str,
        model: Optional[str] = None,
        **kwargs
    ) -> List[float]:
        """生成文本嵌入向量"""
        pass 