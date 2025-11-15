from typing import Dict, Type
from .base import BaseLLMProvider
from .providers.openai import OpenAIProvider
from .providers.claude import ClaudeProvider
from .providers.grok import GrokProvider
from .providers.gemini import GeminiProvider

class LLMProviderFactory:
    _providers: Dict[str, Type[BaseLLMProvider]] = {
        "openai": OpenAIProvider,
        "claude": ClaudeProvider,
        "grok": GrokProvider,
        "gemini": GeminiProvider
    }

    @classmethod
    def create(cls, provider_name: str, config_path: str = None) -> BaseLLMProvider:
        """
        創建指定的 LLM Provider 實例
        
        Args:
            provider_name: Provider 的名稱 (openai, claude, grok, gemini)
            config_path: 可選的配置文件路徑
            
        Returns:
            BaseLLMProvider: Provider 實例
            
        Raises:
            ValueError: 如果指定的 provider 不存在
        """
        provider_class = cls._providers.get(provider_name.lower())
        if not provider_class:
            raise ValueError(f"不支持的 LLM provider: {provider_name}")
        
        return provider_class(config_path)

    @classmethod
    def register_provider(cls, name: str, provider_class: Type[BaseLLMProvider]):
        """
        註冊新的 Provider
        
        Args:
            name: Provider 的名稱
            provider_class: Provider 的類
        """
        cls._providers[name.lower()] = provider_class

    @classmethod
    def get_available_providers(cls) -> list[str]:
        """
        獲取所有可用的 Provider 名稱
        
        Returns:
            list[str]: Provider 名稱列表
        """
        return list(cls._providers.keys()) 