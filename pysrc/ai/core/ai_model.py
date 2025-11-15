import configparser
import os
import json
from pathlib import Path
from openai import OpenAI
from anthropic import Anthropic
import httpx
from httpx import Limits
import time
from threading import Lock
import numpy as np
import asyncio
import logging

class AIModel:
    def __init__(self):
        # 更新配置文件路徑
        self.models_path = Path(__file__).parent.parent / 'config' / 'models.json'
        self.config_path = Path(__file__).parent.parent / 'config' / 'config.ini'
        self.config_last_modified = 0
        self.config_check_interval = 10  # 檢查配置更新的間隔（秒）
        self.last_check_time = 0
        self.config_lock = Lock()  # 線程鎖
        
        # 加載配置
        self.config = self._load_config()
        
        # 初始化客戶端
        self.clients = {}
        self.last_config_load = time.time()
        self.config_reload_interval = 300  # 5分鐘重新加載一次配置
        self.logger = logging.getLogger(__name__)
        self.semaphore = asyncio.Semaphore(5)  # 限制並發請求數
        
        self._setup_clients()

    def _load_config(self):
        """加載配置文件"""
        if not self.models_path.exists():
            raise FileNotFoundError(f"模型配置文件 {self.models_path} 不存在")
            
        with open(self.models_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
            
        # 更新配置文件的最后修改時間
        self.config_last_modified = self.models_path.stat().st_mtime
        
        # 設置默認提供商
        self.default_provider = config['global_settings']['default_provider']
        
        # 從 config.ini 讀取 API keys
        config_parser = configparser.ConfigParser()
        config_parser.read(self.config_path)
        
        # 更新配置中的 API keys
        if 'api_keys' in config_parser:
            print("\n正在加載 API keys:")
            for provider in config['providers']:
                key_name = f"{provider.upper()}_API_KEY"
                if key_name in config_parser['api_keys']:
                    api_key = config_parser['api_keys'][key_name]
                    config['providers'][provider]['api_key'] = api_key
                    print(f"- 已加載 {provider} 的 API key")
                else:
                    print(f"- 警告：未找到 {provider} 的 API key")

        return config

    def _should_reload_config(self):
        """檢查是否需要重新加載配置"""
        current_time = time.time()
        
        if current_time - self.last_check_time < self.config_check_interval:
            return False
            
        self.last_check_time = current_time
        
        try:
            current_mtime = self.models_path.stat().st_mtime
            if current_mtime > self.config_last_modified:
                return True
        except Exception as e:
            print(f"檢查配置文件狀態時出錯: {str(e)}")
            
        return False

    def _reload_config(self):
        """重新加載配置"""
        with self.config_lock:
            try:
                self.config = self._load_config()
                self._setup_clients()
                print("配置已成功重新加載")
                self.last_config_load = time.time()
                return True
            except Exception as e:
                print(f"重新加載配置時出錯: {str(e)}")
                return False

    def _get_provider_config(self, provider_name):
        """獲取提供商配置"""
        if provider_name not in self.config['providers']:
            available = list(self.config['providers'].keys())
            raise ValueError(f"不支持的提供商: {provider_name}，可用提供商: {available}")
        return self.config['providers'][provider_name]

    def _get_model_config(self, provider_name, model_id=None):
        """獲取模型配置"""
        provider_config = self._get_provider_config(provider_name)
        
        if not model_id:
            model_id = provider_config['default_model']
            
        model_config = next(
            (m for m in provider_config['models'] if m['id'] == model_id),
            None
        )
        
        if not model_config:
            available = [m['id'] for m in provider_config['models']]
            raise ValueError(f"在提供商 {provider_name} 中未找到模型 {model_id}，可用模型: {available}")
            
        return model_config

    def _setup_clients(self):
        """初始化 AI 客戶端"""
        self.clients = {}
        
        for provider_name, provider_config in self.config['providers'].items():
            if not provider_config['is_server_managed']:
                print(f"跳過非服務器管理的提供商: {provider_name}")
                continue
                
            if provider_config['status'] != 'active':
                print(f"跳過非活動狀態的提供商: {provider_name}")
                continue
                
            try:
                print(f"\n正在初始化 {provider_name} 客戶端...")
                print(f"API Key: {provider_config['api_key'][:10]}...")
                print(f"API Base: {provider_config['api_base']}")
                
                # 根據提供商選擇正確的客戶端類
                if provider_name == 'claude':
                    print("使用 Anthropic 客戶端")
                    self.clients[provider_name] = Anthropic(
                        api_key=provider_config['api_key']
                    )
                else:
                    print("使用 OpenAI 兼容客戶端")
                    self.clients[provider_name] = OpenAI(
                        api_key=provider_config['api_key'],
                        base_url=provider_config['api_base'],
                        timeout=httpx.Timeout(
                            provider_config['retry_settings']['timeout'],
                            connect=provider_config['retry_settings']['timeout'] // 2
                        ),
                        http_client=httpx.Client(
                            limits=Limits(
                                max_connections=self.config['global_settings']['max_concurrent_requests'],
                                max_keepalive_connections=self.config['global_settings']['keep_alive_connections']
                            ),
                            timeout=provider_config['retry_settings']['timeout'],
                            verify=self.config['global_settings']['ssl_verify']
                        )
                    )
                print(f"成功初始化 {provider_name} 客戶端")
            except Exception as e:
                print(f"警告: {provider_name} 客戶端初始化失敗: {str(e)}")

    def get_model_config(self, provider_name=None, model_id=None):
        """獲取模型配置"""
        # 檢查是否需要重新加載配置
        if self._should_reload_config():
            self._reload_config()
            
        provider_name = provider_name or self.default_provider
        provider_config = self._get_provider_config(provider_name)
        model_config = self._get_model_config(provider_name, model_id)
        
        return {
            'provider': provider_name,
            'model': model_config['id'],
            'parameters': model_config['parameters'],
            'capabilities': model_config['capabilities'],
            'context_length': model_config['context_length'],
            'cost_per_token': model_config['cost_per_token']
        }

    def get_available_models(self, include_inactive=False):
        """獲取所有可用模型信息"""
        # 檢查是否需要重新加載配置
        if self._should_reload_config():
            self._reload_config()
            
        available_models = {}
        
        for provider_name, provider_config in self.config['providers'].items():
            # 不再檢查 is_server_managed
            if not include_inactive and provider_config['status'] != 'active':
                continue
                
            available_models[provider_name] = {
                'name': provider_config['name'],
                'description': provider_config['description'],
                'status': provider_config['status'],
                'is_server_managed': provider_config['is_server_managed'],  # 添加此字段供前端使用
                'models': [
                    {
                        'id': model['id'],
                        'name': model['name'],
                        'description': model['description'],
                        'capabilities': model['capabilities'],
                        'context_length': model['context_length'],
                        'cost_per_token': model['cost_per_token']
                    }
                    for model in provider_config['models']
                    if include_inactive or model.get('is_active', True)
                ]
            }
            
        return available_models

    def get_chat_client(self, provider_name=None):
        """獲取聊天客戶端"""
        provider_name = provider_name or self.default_provider
        if provider_name not in self.clients:
            raise ValueError(f"提供商 {provider_name} 的客戶端未初始化")
        return self.clients[provider_name]

    async def get_embedding(self, text: str, provider_name=None, model_id=None, collection_type="default"):
        """生成文本的向量嵌入"""
        try:
            # 檢查是否需要重新加載配置
            if self._should_reload_config():
                self._reload_config()
                
            # 設置向量維度
            vector_dim = 384 if collection_type == "knowledge" else 1536
            
            # 直接使用 OpenAI
            try:
                self.logger.info("使用 OpenAI 生成向量嵌入...")
                
                # 獲取 OpenAI 配置
                provider_config = self._get_provider_config("openai")
                if provider_config['status'] != 'active':
                    raise ValueError("OpenAI 服務未啟用")
                
                # 使用 text-embedding-3-small 模型
                async with self.semaphore:  # 使用信號量限制並發
                    try:
                        self.logger.info(f"開始調用 OpenAI API 生成向量... 文本長度: {len(text)}")
                        self.logger.info(f"文本預覽: {text[:100]}...")
                        
                        client = OpenAI(
                            api_key=provider_config['api_key'],
                            base_url=provider_config['api_base']
                        )
                        
                        # 使用 OpenAI 的 embeddings API
                        response = await asyncio.to_thread(
                            client.embeddings.create,
                            model="text-embedding-3-small",
                            input=text
                        )
                        
                        # 獲取向量
                        vector = np.array(response.data[0].embedding, dtype=np.float32)
                        
                        # 如果需要調整維度
                        if len(vector) != vector_dim:
                            if len(vector) > vector_dim:
                                # 如果維度過多，截斷
                                vector = vector[:vector_dim]
                            else:
                                # 如果維度不足，用隨機值填充
                                padding = np.random.uniform(-1, 1, vector_dim - len(vector))
                                vector = np.concatenate([vector, padding])
                        
                        # 標準化向量
                        vector = vector / np.linalg.norm(vector)
                        self.logger.info(f"向量生成完成，維度: {len(vector)}")
                        
                        return vector
                        
                    except Exception as e:
                        self.logger.error(f"OpenAI API 調用失敗: {str(e)}")
                        raise
                        
            except Exception as e:
                self.logger.error(f"使用 OpenAI 生成向量時發生錯誤: {str(e)}")
                return np.zeros(vector_dim, dtype=np.float32)
            
        except Exception as e:
            self.logger.error(f"生成向量時發生未處理的錯誤: {str(e)}")
            return np.zeros(vector_dim, dtype=np.float32)

    def create_chat_completion(self, messages, provider_name=None, model_id=None, **kwargs):
        """創建聊天完成"""
        # 檢查是否需要重新加載配置
        if self._should_reload_config():
            self._reload_config()
            
        provider_name = provider_name or self.default_provider
        self.logger.info(f"使用提供商: {provider_name}")
        
        try:
            model_config = self._get_model_config(provider_name, model_id)
            self.logger.info(f"使用模型: {model_config['id']}")
        except Exception as e:
            self.logger.error(f"獲取模型配置失敗: {str(e)}")
            raise
        
        # 合并默認參數和自定義參數
        params = model_config['parameters'].copy()
        params.update(kwargs)
        
        # 過濾掉不支持的參數
        if provider_name == 'claude':
            # Anthropic 支持的參數
            supported_params = {
                'temperature', 'max_tokens', 'top_p', 'top_k', 'stream'
            }
        else:
            # OpenAI 支持的參數
            supported_params = {
                'temperature', 'max_tokens', 'top_p', 'frequency_penalty', 
                'presence_penalty', 'stop', 'stream'
            }
        
        filtered_params = {k: v for k, v in params.items() if k in supported_params}
        self.logger.info(f"使用過濾後的參數: {filtered_params}")
        
        # 確保不超過模型的最大令牌數
        if filtered_params.get('max_tokens') > model_config['context_length']:
            filtered_params['max_tokens'] = model_config['context_length']
            
        # 記錄已嘗試過的提供商，避免循環
        tried_providers = set()
        
        def try_provider(current_provider):
            if current_provider in tried_providers:
                return None
                
            tried_providers.add(current_provider)
            try:
                self.logger.info(f"嘗試獲取 {current_provider} 客戶端...")
                client = self.get_chat_client(current_provider)
                
                self.logger.info(f"獲取 {current_provider} 配置...")
                provider_config = self._get_provider_config(current_provider)
                current_model = self._get_model_config(current_provider, None)
                
                self.logger.info(f"使用 {current_provider} 的模型 {current_model['id']}")
                
                # 使用提供商特定的重試設置
                retry_settings = provider_config.get('retry_settings', {})
                max_retries = retry_settings.get('max_retries', 3)
                timeout = retry_settings.get('timeout', 30)
                backoff_factor = retry_settings.get('backoff_factor', 1.5)
                
                for retry in range(max_retries + 1):
                    try:
                        self.logger.info(f"發送請求到 {current_provider}...")
                        
                        # 添加詳細的 API 調用日誌
                        self.logger.info(f"=== {current_provider} API 調用詳情 ===")
                        self.logger.info(f"模型: {current_model['id']}")
                        self.logger.info(f"參數: {filtered_params}")
                        
                        # 根據提供商使用不同的 API 調用方式
                        if current_provider == 'claude':
                            # 為 Anthropic 過濾參數
                            claude_params = {k: v for k, v in filtered_params.items() 
                                           if k in {'temperature', 'max_tokens', 'top_p', 'top_k', 'stream'}}
                            
                            # 處理 Anthropic 的消息格式
                            system_message = None
                            claude_messages = []
                            
                            for i, msg in enumerate(messages):
                                if msg['role'] == 'system':
                                    system_message = msg['content']
                                elif msg['role'] in ['user', 'assistant']:
                                    # 只保留 Anthropic 支持的字段
                                    # Claude 規定 content 不能為空，除了最後一條 assistant message
                                    if msg['content'] and msg['content'].strip():
                                        claude_messages.append({
                                            'role': msg['role'],
                                            'content': msg['content']
                                        })
                                    elif msg['role'] == 'assistant' and i == len(messages) - 1:
                                        # 允許最後一條 assistant message content 為空（流式）
                                        claude_messages.append({
                                            'role': msg['role'],
                                            'content': ''
                                        })
                                    # 其他情況直接跳過
                            
                            # 確保至少有一個用戶消息
                            if not claude_messages:
                                self.logger.warning("沒有找到用戶或助手消息，添加默認用戶消息")
                                claude_messages.append({
                                    'role': 'user',
                                    'content': '請開始對話'
                                })
                            
                            # 構建 Anthropic API 調用參數
                            anthropic_params = claude_params.copy()
                            if system_message:
                                anthropic_params['system'] = system_message
                            
                            # 記錄實際發送給 Claude 的內容
                            self.logger.info(f"Claude 系統消息: {system_message}")
                            self.logger.info(f"Claude 消息列表: {claude_messages}")
                            self.logger.info(f"Claude API 參數: {anthropic_params}")
                            
                            # 使用 Anthropic 的 API
                            response = client.messages.create(
                                model=current_model['id'],
                                messages=claude_messages,
                                **anthropic_params
                            )
                        else:
                            # 為 OpenAI 過濾參數
                            openai_params = {k: v for k, v in filtered_params.items() 
                                           if k in {'temperature', 'max_tokens', 'top_p', 'frequency_penalty', 
                                                   'presence_penalty', 'stop', 'stream'}}
                            
                            # 記錄實際發送給 OpenAI 的內容
                            self.logger.info(f"OpenAI 消息列表: {messages}")
                            self.logger.info(f"OpenAI API 參數: {openai_params}")
                            
                            # 使用 OpenAI 兼容的 API
                            response = client.chat.completions.create(
                                model=current_model['id'],
                                messages=messages,
                                **openai_params
                            )
                        
                        self.logger.info(f"=== {current_provider} API 調用完成 ===")
                        self.logger.info(f"{current_provider} 請求成功")
                        return response
                    except Exception as e:
                        self.logger.error(f"{current_provider} 請求失敗: {str(e)}")
                        if retry < max_retries:
                            wait_time = (backoff_factor ** retry) * timeout / max_retries
                            self.logger.info(f"等待 {wait_time:.2f} 秒後重試...")
                            time.sleep(wait_time)
                        else:
                            raise e
                            
            except Exception as e:
                self.logger.error(f"使用 {current_provider} 時發生錯誤: {str(e)}")
                return None
        
        # 首先嘗試主要提供商
        self.logger.info(f"嘗試主要提供商 {provider_name}...")
        response = try_provider(provider_name)
        if response:
            return response
            
        # 如果啟用了自動重試，嘗試備用提供商
        if self.config['global_settings']['auto_retry_on_failure']:
            fallback_providers = self.config['global_settings'].get('fallback_providers', [])
            self.logger.info(f"主要提供商失敗，嘗試備用提供商: {fallback_providers}")
            
            for fallback in fallback_providers:
                if fallback != provider_name:
                    self.logger.info(f"嘗試備用提供商 {fallback}...")
                    response = try_provider(fallback)
                    if response:
                        return response
        
        # 如果所有提供商都失敗了
        error_msg = f"所有可用的提供商都失敗了。已嘗試: {list(tried_providers)}"
        self.logger.error(error_msg)
        raise Exception(error_msg)

# 使用示例
if __name__ == "__main__":
    try:
        ai_model = AIModel()
        
        # 獲取模型配置
        config = ai_model.get_model_config(
            provider_name="deepseek",
            model_id="deepseek-chat"
        )
        print("模型配置:", config)
        
        # 獲取所有可用模型
        models = ai_model.get_available_models(include_inactive=False)
        print("\n所有可用模型:", models)
        
        # 創建聊天
        response = ai_model.create_chat_completion(
            messages=[
                {"role": "user", "content": "你好"}
            ],
            provider_name="deepseek",
            model_id="deepseek-chat",
            temperature=0.8  # 覆蓋默認參數
        )
        print("\n聊天完成:", response)
        
    except Exception as e:
        print(f"配置加載失敗: {str(e)}")
