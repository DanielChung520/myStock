from typing import Dict, List, Optional, Any, AsyncGenerator
import uuid
import json
import os
from datetime import datetime
from pathlib import Path
import logging
import configparser
import asyncio
from concurrent.futures import ThreadPoolExecutor
from functools import partial
import aiohttp
from aiohttp import ClientSession
import backoff

# LangChain 兼容性導入
try:
    from langchain.chains import LLMChain
    from langchain.prompts import PromptTemplate
    from langchain.memory import ConversationBufferMemory
    from langchain.schema import HumanMessage, AIMessage, SystemMessage
    LANGCHAIN_AVAILABLE = True
except ImportError:
    try:
        from langchain_core.prompts import PromptTemplate
        from langchain_core.memory import ConversationBufferMemory
        from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
        LANGCHAIN_AVAILABLE = True
    except ImportError:
        LANGCHAIN_AVAILABLE = False
        print("警告: LangChain 未安裝，將使用簡化模式")

try:
    from langchain.callbacks.streaming import StreamingStdOutCallbackHandler
    from langchain.callbacks.base import BaseCallbackHandler
except ImportError:
    try:
        from langchain_core.callbacks.streaming import StreamingStdOutCallbackHandler
        from langchain_core.callbacks.base import BaseCallbackHandler
    except ImportError:
        BaseCallbackHandler = object
        StreamingStdOutCallbackHandler = object

# 本地模組導入
try:
    from ..core.ai_model import AIModel
    from ..core.ai_roles import ai_roles_manager
    from ..core.lc_chain_manager import ChainManager
    from .context_memory_manager import ContextMemoryManager
    LOCAL_MODULES_AVAILABLE = True
except ImportError as e:
    print(f"警告: 本地模組導入失敗: {e}")
    LOCAL_MODULES_AVAILABLE = False

# Task 系統導入
try:
    import sys
    # 添加 task 模組路徑
    task_path = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'task')
    if task_path not in sys.path:
        sys.path.append(task_path)
    
    from task.core.task_manager import task_manager
    TASK_SYSTEM_AVAILABLE = True
    logger = logging.getLogger(__name__)
    logger.info("Task 系統導入成功")
except ImportError as e:
    TASK_SYSTEM_AVAILABLE = False
    logger = logging.getLogger(__name__)
    logger.warning(f"Task 系統導入失敗: {e}")

logger = logging.getLogger(__name__)

# 配置异步任务池
MAX_WORKERS = 10
MAX_CONNECTIONS = 100
MAX_RETRIES = 3

class AsyncTaskManager:
    """异步任务管理器"""
    def __init__(self):
        self.executor = ThreadPoolExecutor(max_workers=MAX_WORKERS)
        self.session_pool = None
        # 延遲初始化會話池，避免在模組導入時創建

    async def _init_session_pool(self):
        """初始化 HTTP 会话池"""
        if self.session_pool is None:
            self.session_pool = ClientSession(
                connector=aiohttp.TCPConnector(
                    limit=MAX_CONNECTIONS,
                    ttl_dns_cache=300
                )
            )

    async def close(self):
        """关闭资源"""
        if self.session_pool:
            await self.session_pool.close()
        self.executor.shutdown(wait=True)

    @backoff.on_exception(
        backoff.expo,
        (aiohttp.ClientError, asyncio.TimeoutError),
        max_tries=MAX_RETRIES
    )
    async def execute_task(self, func, *args, **kwargs):
        """执行异步任务"""
        try:
            return await func(*args, **kwargs)
        except Exception as e:
            logger.error(f"执行异步任务时出错: {str(e)}")
            raise

    async def run_in_thread(self, func, *args, **kwargs):
        """在线程池中运行同步函数"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            self.executor,
            partial(func, *args, **kwargs)
        )

class StreamingCallbackHandler(BaseCallbackHandler):
    """自定义流式回调处理器"""
    def __init__(self, queue: asyncio.Queue):
        self.queue = queue

    async def on_llm_new_token(self, token: str, **kwargs) -> None:
        """当收到新的 token 时调用"""
        await self.queue.put(token)

    async def on_llm_end(self, **kwargs) -> None:
        """当 LLM 完成时调用"""
        await self.queue.put(None)  # 发送结束信号

class ArchiveManager:
    """归档文件管理器"""
    def __init__(self, archive_path: Path):
        self.archive_path = archive_path
        self.max_file_size = 5 * 1024 * 1024  # 5MB
        self.max_conversations = 1000  # 每个文件最大对话数
        self.archive_path.mkdir(parents=True, exist_ok=True)

    def _get_archive_files(self, role: str) -> List[Path]:
        """获取角色的所有归档文件"""
        pattern = f"{role}_*.json"
        return sorted(self.archive_path.glob(pattern))

    def _get_next_archive_file(self, role: str) -> Path:
        """获取下一个归档文件路径"""
        existing_files = self._get_archive_files(role)
        if not existing_files:
            return self.archive_path / f"{role}_001.json"
        
        last_file = existing_files[-1]
        last_num = int(last_file.stem.split('_')[-1])
        return self.archive_path / f"{role}_{last_num + 1:03d}.json"

    def _get_current_archive_file(self, role: str) -> Path:
        """获取当前归档文件路径"""
        existing_files = self._get_archive_files(role)
        if not existing_files:
            return self.archive_path / f"{role}_001.json"
        
        current_file = existing_files[-1]
        if current_file.stat().st_size >= self.max_file_size:
            return self._get_next_archive_file(role)
        return current_file

    def _should_create_new_file(self, archive: Dict) -> bool:
        """判断是否需要创建新文件"""
        return (
            len(archive.get("conversations", [])) >= self.max_conversations or
            len(json.dumps(archive, ensure_ascii=False).encode('utf-8')) >= self.max_file_size
        )

    def load_archive(self, role: str) -> Dict:
        """加载最新的归档文件"""
        current_file = self._get_current_archive_file(role)
        if current_file.exists():
            try:
                with open(current_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"加载归档文件失败: {str(e)}")
                return {"conversations": []}
        return {"conversations": []}

    def save_archive(self, role: str, archive: Dict) -> bool:
        """保存归档文件，必要时创建新文件"""
        try:
            if self._should_create_new_file(archive):
                # 创建新文件
                current_file = self._get_next_archive_file(role)
            else:
                # 使用当前文件
                current_file = self._get_current_archive_file(role)

            with open(current_file, 'w', encoding='utf-8') as f:
                json.dump(archive, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            logger.error(f"保存归档文件失败: {str(e)}")
            return False

    def get_all_archives(self, role: str) -> List[Dict]:
        """获取角色的所有归档内容"""
        archives = []
        for file_path in self._get_archive_files(role):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    archives.append(json.load(f))
            except Exception as e:
                logger.error(f"加载归档文件 {file_path} 失败: {str(e)}")
        return archives

class ChatManager:
    def __init__(self):
        # 初始化核心組件
        self.history_path = Path(__file__).parent.parent / "data" / "history"
        self.archive_path = Path(__file__).parent / "archives"
        self.max_tokens = 4000  # 設置最大token數
        self.default_context_messages = 10  # 默認上下文消息數
        self.sliding_window_size = 10  # 滑动窗口大小
        
        # 初始化异步任务管理器
        self.task_manager = AsyncTaskManager()
        
        # 初始化归档管理器
        self.archive_manager = ArchiveManager(self.archive_path)
        
        # 加载配置文件
        self.config = self._load_config()
        
        # 確保歷史記錄目錄存在
        self.history_path.mkdir(parents=True, exist_ok=True)
        self.archive_path.mkdir(parents=True, exist_ok=True)
        
        # 初始化 LangChain 組件（如果可用）
        self.ai_model = None
        self.ai_roles = None
        self.chain_manager = None
        self.context_manager = None
        self.context_processing_task = None  # 新增：保存處理任務
        
        # 延遲初始化 LangChain 組件，避免在模組導入時出錯
        self._langchain_initialized = False

    async def _init_langchain_components(self):
        """初始化 LangChain 组件"""
        if self._langchain_initialized:
            return
        try:
            # 首先初始化 AI 模型（這個是最重要的）
            try:
                self.ai_model = AIModel()
                logger.info("AIModel 初始化成功")
            except Exception as e:
                logger.error(f"AIModel 初始化失敗: {e}")
                self.ai_model = None
            if LANGCHAIN_AVAILABLE and LOCAL_MODULES_AVAILABLE:
                try:
                    # 初始化角色管理
                    self.ai_roles = ai_roles_manager
                    # 初始化鏈管理器
                    self.chain_manager = ChainManager()
                    # 初始化上下文記憶管理器
                    self.context_manager = ContextMemoryManager(config=self.config)
                    # 創建基础对话链
                    if self.chain_manager and self.ai_model:
                        try:
                            # 檢查 AIModel 是否有 get_langchain_llm 方法
                            llm = None
                            if hasattr(self.ai_model, 'get_langchain_llm'):
                                llm = self.ai_model.get_langchain_llm()
                            
                            if llm:
                                self.chain_manager.create_llm_chain(
                                    chain_id="base_chat",
                                    prompt_template="{system_prompt}\n\n历史对话：\n{chat_history}\n\n用户：{user_input}\n助手：",
                                    input_variables=["system_prompt", "chat_history", "user_input"],
                                    llm=llm
                                )
                                logger.info("LLM 鏈創建成功")
                            else:
                                logger.info("AIModel 沒有 LangChain LLM 接口，跳過鏈創建")
                        except Exception as e:
                            logger.warning(f"創建 LLM 鏈失敗: {e}")
                            logger.info("將使用直接調用模式")
                    # 启动上下文处理队列
                    if self.context_manager:
                        try:
                            self.context_processing_task = await self.context_manager.start_processing()
                            logger.info("上下文記憶管理器處理隊列已啟動")
                        except Exception as e:
                            logger.warning(f"啟動上下文處理隊列失敗: {e}")
                    logger.info("LangChain 組件初始化成功")
                except Exception as e:
                    logger.warning(f"LangChain 組件初始化失敗: {e}")
                    logger.info("將使用簡化模式")
            else:
                logger.info("使用簡化模式，LangChain 功能不可用")
        except Exception as e:
            logger.warning(f"初始化過程發生錯誤: {e}")
            logger.info("將使用簡化模式")
        self._langchain_initialized = True

    def _load_config(self) -> configparser.ConfigParser:
        """加载配置文件"""
        config = configparser.ConfigParser()
        config_path = Path(__file__).parent.parent / "config" / "config.ini"
        config.read(config_path)
        return config

    def _get_user_history_path(self, user_id: str) -> Path:
        """獲取用戶歷史記錄文件路徑"""
        return self.history_path / f"{user_id}.json"

    def _load_user_history(self, user_id: str) -> Dict:
        """加載用戶的聊天歷史"""
        history_file = self._get_user_history_path(user_id)
        if history_file.exists():
            try:
                with open(history_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"加載用戶歷史記錄失敗: {str(e)}")
                return {}
        return {}

    def _save_user_history(self, user_id: str, history: Dict) -> bool:
        """保存用戶的聊天歷史"""
        try:
            history_file = self._get_user_history_path(user_id)
            with open(history_file, 'w', encoding='utf-8') as f:
                json.dump(history, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            logger.error(f"保存用戶歷史記錄失敗: {str(e)}")
            return False

    async def _get_or_create_chat_room(
        self, 
        user_id: str, 
        room_id: str, 
        user_role: str, 
        title: str = None
    ) -> Dict:
        """獲取或創建聊天室"""
        # 使用異步任務管理器執行同步操作
        history = await self.task_manager.run_in_thread(
            self._load_user_history,
            user_id
        )
        
        if room_id not in history:
            # 創建新的聊天室
            history[room_id] = {
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "user_role": user_role,
                "title": title or f"新對話 {datetime.now().strftime('%Y-%m-%d %H:%M')}",
                "messages": [],
                "total_tokens": 0  # 添加token計數
            }
            # 使用異步任務管理器保存歷史記錄
            await self.task_manager.run_in_thread(
                self._save_user_history,
                user_id,
                history
            )
            
        return history[room_id]

    def _build_system_prompt(self, role_name: str, user_input: str) -> str:
        """根據角色和用戶輸入構建系統提示詞"""
        try:
            logger.info(f"構建系統提示詞 - 角色: {role_name}, 用戶輸入: {user_input[:50]}...")
            
            if self.ai_roles:
                # 使用 LangChain 角色管理
                try:
                    role = self.ai_roles.get_ai_role_by_name(role_name)
                    if role and role.get('systemPrompt'):
                        system_prompt = f"""你現在扮演一個{role['systemPrompt'].get('roleJob', role_name)}的角色。
你具備以下技能：{role['systemPrompt'].get('skill', '通用技能')}
你具備以下知識：{role['systemPrompt'].get('knowledge', '通用知識')}
你需要遵守以下限制：{role['systemPrompt'].get('restrict', '無特殊限制')}
用戶的具體需求是：{user_input}"""
                        logger.info(f"使用角色配置構建系統提示詞，長度: {len(system_prompt)}")
                        return system_prompt
                except Exception as e:
                    logger.warning(f"獲取角色配置失敗: {str(e)}")
            
            # 簡化的系統提示詞構建
            system_prompt = f"""你是一個智能助手，專門幫助用戶解決問題。
你現在扮演一個{role_name}的角色。
用戶的具體需求是：{user_input}
請用中文回答，並提供有用、準確的信息。"""
            
            logger.info(f"使用簡化配置構建系統提示詞，長度: {len(system_prompt)}")
            return system_prompt
            
        except Exception as e:
            logger.error(f"構建系統提示詞時出錯: {str(e)}")
            # 返回一個默認的系統提示詞，確保不會為空
            default_prompt = f"""你是一個智能助手，專門幫助用戶解決問題。
用戶說：{user_input}
請用中文回答，並提供有用、準確的信息。"""
            logger.info(f"使用默認系統提示詞，長度: {len(default_prompt)}")
            return default_prompt

    def _get_context_messages(
        self,
        chat_room: Dict,
        deep_think: bool = False,
        max_messages: Optional[int] = None
    ) -> List[Dict]:
        """獲取上下文消息"""
        messages = chat_room["messages"]
        if not messages:
            return []

        if deep_think:
            # 深度思考模式：返回所有不超過token限制的消息
            total_tokens = 0
            context_messages = []
            for msg in reversed(messages):
                # 簡單估算token數（每個字符算1個token）
                msg_tokens = len(msg["content"])
                if total_tokens + msg_tokens > self.max_tokens:
                    break
                context_messages.insert(0, msg)
                total_tokens += msg_tokens
            return context_messages
        else:
            # 快速模式：只返回最近的幾條消息
            limit = max_messages or self.default_context_messages
            return messages[-limit:]

    def _format_chat_history(self, messages: List[Dict]) -> str:
        """格式化聊天历史为字符串"""
        formatted_history = []
        for msg in messages:
            role = "用户" if msg["role"] == "user" else "助手"
            formatted_history.append(f"{role}：{msg['content']}")
        return "\n".join(formatted_history)

    async def chat_completion(
        self,
        room_id: str,
        user_id: str,
        user_role: str,
        message: str,
        deep_think: bool = False,
        web_search: bool = False,
        provider_name: Optional[str] = None,
        model_id: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        處理聊天請求並保存歷史記錄 - 整合ICM流程
        """
        try:
            # 檢查輸入消息是否為空
            if not message or not message.strip():
                logger.warning(f"收到空消息，返回錯誤回應: user_id={user_id}")
                return {
                    "role": user_role,
                    "response": "抱歉，我沒有收到您的消息。請重新輸入您的問題。",
                    "model": "error_handler",
                    "usage": {
                        "prompt_tokens": 0,
                        "completion_tokens": 0,
                        "total_tokens": 0
                    },
                    "deep_think": deep_think,
                    "web_search": web_search,
                    "combined_prompt": "",
                    "original_message": message
                }
            
            # 確保 LangChain 組件已初始化
            await self._init_langchain_components()
            
            # ===== 使用 Task 系統處理記錄和向量化 =====
            task_result = None
            try:
                if TASK_SYSTEM_AVAILABLE:
                    # 使用 Task 系統提交聊天完成處理任務
                    task_result = task_manager.submit_chat_task(
                        user_id=user_id,
                        room_id=room_id,
                        action="process_completion",
                        data={
                            "message": message,
                            "user_role": user_role
                        }
                    )
                    
                    if task_result.get('status') == 'success':
                        logger.info(f"聊天完成處理任務已提交: {task_result.get('task_id')}")
                    else:
                        logger.warning(f"聊天完成處理任務提交失敗: {task_result.get('error')}")
                        # 實現回退邏輯
                        task_result = None
                        
                else:
                    logger.warning("Task 系統不可用，使用回退處理")
                    task_result = None
                    
            except Exception as e:
                logger.error(f"Task 系統調用失敗: {str(e)}")
                # 實現回退邏輯
                task_result = None
            
            # 回退到原有的直接處理方式
            if task_result is None and self.context_manager:
                try:
                    # 異步儲存用戶消息
                    await self.context_manager.save_message_async(
                        user_id=user_id,
                        room_id=room_id,
                        role="user",
                        content=message,
                        tags=None,
                        status="pending"
                    )
                    logger.info(f"已將用戶消息加入儲存隊列: {user_id}")
                except Exception as e:
                    logger.warning(f"儲存用戶消息失敗: {str(e)}")
                
                try:
                    # 異步處理用戶所有未向量化消息
                    await self.context_manager.vectorize_user_messages_async(user_id)
                    logger.info(f"已觸發向量化處理: {user_id}")
                except Exception as e:
                    logger.warning(f"觸發向量化處理失敗: {str(e)}")
            
            # ===== ICM流程：組合prompt =====
            combined_prompt = message  # 默認使用原始消息
            if self.context_manager:
                try:
                    # 使用ContextMemoryManager組合prompt
                    combined_prompt = await self.context_manager.combine_prompt(
                        user_id=user_id,
                        current_question=message,
                        include_recent_messages=True,
                        include_retrieved_data=True,
                        max_recent_messages=5,
                        max_retrieved_results=3
                    )
                    logger.info(f"組合prompt完成，長度: {len(combined_prompt)}")
                except Exception as e:
                    logger.warning(f"組合prompt失敗，使用原始消息: {str(e)}")
                    combined_prompt = message
            
            # 構建系統提示詞
            system_prompt = self._build_system_prompt(user_role, combined_prompt)
            
            # 確保系統提示詞不為空
            if not system_prompt or not system_prompt.strip():
                system_prompt = f"你是一個智能助手，專門幫助用戶解決問題。用戶說：{combined_prompt}"
                logger.warning("系統提示詞為空，使用默認提示詞")
            
            logger.info(f"最終系統提示詞長度: {len(system_prompt)}")
            
            # 構建消息歷史
            messages = [{"role": "system", "content": system_prompt}]
            
            # 從 context_memory_manager 獲取最近的消息作為上下文
            if self.context_manager:
                try:
                    recent_messages = await self.context_manager.get_recent_messages(user_id, limit=10)
                    for msg in recent_messages:
                        if msg.get('role') in ['user', 'assistant'] and msg.get('content', '').strip():
                            messages.append({
                                "role": msg['role'],
                                "content": msg['content']
                            })
                    logger.info(f"從 context_memory_manager 獲取到 {len(recent_messages)} 條上下文消息")
                except Exception as e:
                    logger.warning(f"獲取上下文消息失敗: {str(e)}")
            
            # 添加當前用戶消息（使用組合後的prompt）
            messages.append({"role": "user", "content": combined_prompt})
            
            logger.info(f"總消息數量: {len(messages)}")
            logger.info(f"消息結構: {[msg['role'] for msg in messages]}")
            
            # 添加詳細的消息內容日誌
            for i, msg in enumerate(messages):
                logger.info(f"消息 {i}: role={msg['role']}, content_length={len(msg.get('content', ''))}")
                if msg.get('content'):
                    logger.info(f"消息 {i} 內容預覽: {msg['content'][:100]}...")
                else:
                    logger.warning(f"消息 {i} 內容為空!")
            
            # 添加完整的消息內容日誌（用於調試）
            logger.info("=== 發送給 AI 的完整消息內容 ===")
            for i, msg in enumerate(messages):
                logger.info(f"--- 消息 {i} ({msg['role']}) ---")
                logger.info(f"內容: {msg.get('content', '')}")
                logger.info("---")
            logger.info("=== 消息內容結束 ===")
            
            # 添加調試日誌：打印完整的 JSON 格式消息
            logger.info("=== 完整的 JSON 格式消息 ===")
            try:
                messages_json = json.dumps(messages, ensure_ascii=False, indent=2)
                logger.info(f"JSON 格式消息:\n{messages_json}")
            except Exception as e:
                logger.error(f"序列化消息失敗: {e}")
            logger.info("=== JSON 格式消息結束 ===")
            
            # 獲取 AI 回應
            if self.ai_model:
                try:
                    # 添加 AI 模型調用前的詳細日誌
                    logger.info("=== AI 模型調用參數 ===")
                    logger.info(f"provider_name: {provider_name}")
                    logger.info(f"model_id: {model_id}")
                    logger.info(f"messages 數量: {len(messages)}")
                    logger.info(f"其他參數: {kwargs}")
                    logger.info("=== AI 模型調用參數結束 ===")
                    
                    # 添加完整的調用參數日誌
                    logger.info("=== 完整的 AI 模型調用參數 ===")
                    call_params = {
                        "messages": messages,
                        "provider_name": provider_name,
                        "model_id": model_id,
                        **kwargs
                    }
                    try:
                        call_params_json = json.dumps(call_params, ensure_ascii=False, indent=2, default=str)
                        logger.info(f"完整調用參數:\n{call_params_json}")
                    except Exception as e:
                        logger.error(f"序列化調用參數失敗: {e}")
                    logger.info("=== 完整調用參數結束 ===")
                    
                    # 使用 LangChain AI 模型
                    # 將同步調用包裝為異步
                    async def call_ai_model():
                        return await asyncio.to_thread(
                            self.ai_model.create_chat_completion,
                            messages=messages,
                            provider_name=provider_name,
                            model_id=model_id,
                            **kwargs
                        )
                    
                    response = await call_ai_model()
                    
                    # 根據不同的提供商處理響應格式
                    if hasattr(response, 'choices') and response.choices:
                        # OpenAI 格式
                        response_text = response.choices[0].message.content
                        model_name = response.model
                        usage = {
                            "prompt_tokens": response.usage.prompt_tokens,
                            "completion_tokens": response.usage.completion_tokens,
                            "total_tokens": response.usage.total_tokens
                        }
                    elif hasattr(response, 'content') and response.content:
                        # Anthropic 格式
                        response_text = response.content[0].text
                        model_name = response.model
                        usage = {
                            "prompt_tokens": response.usage.input_tokens,
                            "completion_tokens": response.usage.output_tokens,
                            "total_tokens": response.usage.input_tokens + response.usage.output_tokens
                        }
                    else:
                        # 其他格式，嘗試通用處理
                        logger.warning(f"未知的響應格式: {type(response)}")
                        if hasattr(response, 'content'):
                            response_text = str(response.content)
                        else:
                            response_text = str(response)
                        model_name = getattr(response, 'model', model_id or 'unknown')
                        usage = {
                            "prompt_tokens": len(combined_prompt),
                            "completion_tokens": len(response_text),
                            "total_tokens": len(combined_prompt) + len(response_text)
                        }
                    
                    # 檢查 AI 回應是否為空
                    if not response_text or not response_text.strip():
                        logger.warning("AI 回應為空，使用默認回應")
                        response_text = f"抱歉，我無法生成回應。請重新嘗試。"
                        
                except Exception as e:
                    logger.error(f"AI 模型調用失敗: {str(e)}")
                    # 回退到模擬回應
                    response_text = f"這是來自 {user_role} 的回應：{combined_prompt}"
                    model_name = model_id or "default"
                    usage = {
                        "prompt_tokens": len(combined_prompt),
                        "completion_tokens": len(response_text),
                        "total_tokens": len(combined_prompt) + len(response_text)
                    }
            else:
                # 模擬 AI 回應
                response_text = f"這是來自 {user_role} 的回應：{combined_prompt}"
                model_name = model_id or "default"
                usage = {
                    "prompt_tokens": len(combined_prompt),
                    "completion_tokens": len(response_text),
                    "total_tokens": len(combined_prompt) + len(response_text)
                }
            
            # 構建回應數據
            result = {
                "role": user_role,
                "response": response_text,
                "model": model_name,
                "usage": usage,
                "deep_think": deep_think,
                "web_search": web_search,
                "combined_prompt": combined_prompt,  # 添加組合prompt信息
                "original_message": message  # 添加原始消息
            }
            
            # ===== 使用 Task 系統保存 AI 回應 =====
            try:
                if TASK_SYSTEM_AVAILABLE and task_result and task_result.get('status') == 'success':
                    # 提交保存 AI 回應任務
                    ai_task_result = task_manager.submit_chat_task(
                        user_id=user_id,
                        room_id=room_id,
                        action="save_message",
                        data={
                            "content": response_text,
                            "role": "ai"
                        }
                    )
                    
                    if ai_task_result.get('status') == 'success':
                        logger.info(f"AI 回應保存任務已提交: {ai_task_result.get('task_id')}")
                    elif ai_task_result.get('status') == 'skipped':
                        logger.info(f"AI 回應任務已存在，跳過重複提交: {ai_task_result.get('task_id')}")
                        # 即使任務已存在，也要確保消息被保存，回退到本地處理
                        logger.info("回退到本地處理以確保消息保存")
                        ai_task_submitted = False  # 不設置為 True，讓回退邏輯執行
                    else:
                        logger.warning(f"AI 回應保存任務提交失敗: {ai_task_result.get('error')}")
                        # 實現回退邏輯
                        ai_task_submitted = False  # 不設置為 True，讓回退邏輯執行
                else:
                    logger.warning("Task 系統不可用或失敗，使用回退處理")
                    
            except Exception as e:
                logger.error(f"Task 系統調用失敗: {str(e)}")
                # 實現回退邏輯
            
            # 回退到原有的直接處理方式
            if self.context_manager and response_text.strip():
                try:
                    # 異步儲存AI回應
                    await self.context_manager.save_message_async(
                        user_id=user_id,
                        room_id=room_id,
                        role="ai",
                        content=response_text,
                        tags=None,
                        status="pending",
                        is_streaming=False  # 非串流模式
                    )
                    logger.info(f"已將AI回應加入儲存隊列: {user_id}")
                except Exception as e:
                    logger.warning(f"儲存AI回應失敗: {str(e)}")
            
            return result
            
        except Exception as e:
            logger.error(f"處理聊天請求時出錯: {str(e)}")
            raise

    async def get_chat_history(
        self,
        user_id: str,
        room_id: Optional[str] = None,
        limit: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        獲取聊天歷史 - 從 context_memory_manager 獲取
        """
        try:
            # 確保 LangChain 組件已初始化
            await self._init_langchain_components()
            
            if self.context_manager:
                # 從 context_memory_manager 獲取用戶歷史記錄
                history_data = await self.context_manager.get_user_history(user_id)
                
                if not history_data:
                    return {"messages": []}
                
                # 如果是 ICM 格式
                if "messages" in history_data and isinstance(history_data["messages"], list):
                    messages = history_data["messages"]
                    if limit:
                        messages = messages[-limit:]
                    
                    return {
                        "room_id": history_data.get("room_id", room_id),
                        "messages": messages,
                        "converted_at": history_data.get("converted_at"),
                        "original_format": history_data.get("original_format")
                    }
                else:
                    # 舊格式，返回空
                    logger.warning(f"檢測到舊格式歷史記錄，返回空列表: {user_id}")
                    return {"messages": []}
            else:
                # 如果 context_manager 不可用，回退到舊方法
                logger.warning("context_manager 不可用，回退到舊方法")
                history = self._load_user_history(user_id)
                
                if room_id:
                    if room_id not in history:
                        return {"messages": []}
                        
                    messages = history[room_id]["messages"]
                    if limit:
                        messages = messages[-limit:]
                        
                    return {
                        "room_id": room_id,
                        "user_role": history[room_id]["user_role"],
                        "created_at": history[room_id]["created_at"],
                        "messages": messages
                    }
                
                return history
            
        except Exception as e:
            logger.error(f"獲取聊天歷史時出錯: {str(e)}")
            raise

    async def delete_chat_room(self, user_id: str, room_id: str) -> bool:
        """
        刪除聊天室
        """
        try:
            # 使用異步任務管理器執行同步操作
            history = await self.task_manager.run_in_thread(
                self._load_user_history,
                user_id
            )
            if room_id in history:
                del history[room_id]
                return await self.task_manager.run_in_thread(
                    self._save_user_history,
                    user_id,
                    history
                )
            return False
        except Exception as e:
            logger.error(f"刪除聊天室時出錯: {str(e)}")
            return False

    async def stream_chat_completion(
        self,
        room_id: str,
        user_id: str,
        user_role: str,
        message: str,
        deep_think: bool = False,
        web_search: bool = False,
        provider_name: Optional[str] = None,
        model_id: Optional[str] = None,
        **kwargs
    ) -> AsyncGenerator[str, None]:
        """流式处理聊天请求 - 整合ICM流程"""
        try:
            # 檢查輸入消息是否為空
            if not message or not message.strip():
                logger.warning(f"收到空消息，返回錯誤回應: user_id={user_id}")
                error_response = "抱歉，我沒有收到您的消息。請重新輸入您的問題。"
                for char in error_response:
                    yield char
                    await asyncio.sleep(0.05)
                return
            
            # 確保 LangChain 組件已初始化
            await self._init_langchain_components()
            
            # ===== 使用 Task 系統處理記錄和向量化（只執行一次） =====
            task_result = None
            task_submitted = False  # 標記是否已提交任務
            
            # 首先保存用戶消息（無論 Task 系統是否可用）
            if self.context_manager:
                try:
                    # 異步儲存用戶消息（串流開始前）
                    await self.context_manager.save_message_async(
                        user_id=user_id,
                        room_id=room_id,
                        role="user",
                        content=message,
                        tags=None,
                        status="pending",
                        is_streaming=False  # 用戶消息不是串流
                    )
                    logger.info(f"已將用戶消息加入儲存隊列: {user_id}")
                except Exception as e:
                    logger.warning(f"儲存用戶消息失敗: {str(e)}")
            
            try:
                if TASK_SYSTEM_AVAILABLE and not task_submitted:
                    # 使用 Task 系統提交聊天完成處理任務
                    task_result = task_manager.submit_chat_task(
                        user_id=user_id,
                        room_id=room_id,
                        action="process_completion",
                        data={
                            "message": message,
                            "user_role": user_role
                        }
                    )
                    
                    if task_result.get('status') == 'success':
                        logger.info(f"聊天完成處理任務已提交: {task_result.get('task_id')}")
                        task_submitted = True
                    elif task_result.get('status') == 'skipped':
                        logger.info(f"任務已存在，跳過重複提交: {task_result.get('task_id')}")
                        task_submitted = True
                    else:
                        logger.warning(f"聊天完成處理任務提交失敗: {task_result.get('error')}")
                        # 實現回退邏輯
                        task_result = None
                        
                else:
                    logger.warning("Task 系統不可用，使用回退處理")
                    task_result = None
                    
            except Exception as e:
                logger.error(f"Task 系統調用失敗: {str(e)}")
                # 實現回退邏輯
                task_result = None
            
            # 回退到原有的直接處理方式（只執行一次，且只在非串流模式下）
            if task_result is None and self.context_manager and not task_submitted:
                try:
                    # 異步處理用戶所有未向量化消息（只在非串流模式下）
                    await self.context_manager.vectorize_user_messages_async(user_id)
                    logger.info(f"已觸發向量化處理: {user_id}")
                except Exception as e:
                    logger.warning(f"觸發向量化處理失敗: {str(e)}")
            
            # ===== ICM流程：組合prompt =====
            combined_prompt = message  # 默認使用原始消息
            if self.context_manager:
                try:
                    # 使用ContextMemoryManager組合prompt
                    combined_prompt = await self.context_manager.combine_prompt(
                        user_id=user_id,
                        current_question=message,
                        include_recent_messages=True,
                        include_retrieved_data=True,
                        max_recent_messages=5,
                        max_retrieved_results=3
                    )
                    logger.info(f"組合prompt完成，長度: {len(combined_prompt)}")
                except Exception as e:
                    logger.warning(f"組合prompt失敗，使用原始消息: {str(e)}")
                    combined_prompt = message
            
            # 構建系統提示詞
            system_prompt = self._build_system_prompt(user_role, combined_prompt)
            
            # 確保系統提示詞不為空
            if not system_prompt or not system_prompt.strip():
                system_prompt = f"你是一個智能助手，專門幫助用戶解決問題。用戶說：{combined_prompt}"
                logger.warning("系統提示詞為空，使用默認提示詞")
            
            logger.info(f"最終系統提示詞長度: {len(system_prompt)}")
            
            # 構建消息歷史
            messages = [{"role": "system", "content": system_prompt}]
            
            # 從 context_memory_manager 獲取最近的消息作為上下文
            if self.context_manager:
                try:
                    recent_messages = await self.context_manager.get_recent_messages(user_id, limit=10)
                    for msg in recent_messages:
                        if msg.get('role') in ['user', 'assistant'] and msg.get('content', '').strip():
                            messages.append({
                                "role": msg['role'],
                                "content": msg['content']
                            })
                    logger.info(f"從 context_memory_manager 獲取到 {len(recent_messages)} 條上下文消息")
                except Exception as e:
                    logger.warning(f"獲取上下文消息失敗: {str(e)}")
            
            # 添加當前用戶消息（使用組合後的prompt）
            messages.append({"role": "user", "content": combined_prompt})
            
            logger.info(f"總消息數量: {len(messages)}")
            logger.info(f"消息結構: {[msg['role'] for msg in messages]}")
            
            # 添加詳細的消息內容日誌
            for i, msg in enumerate(messages):
                logger.info(f"消息 {i}: role={msg['role']}, content_length={len(msg.get('content', ''))}")
                if msg.get('content'):
                    logger.info(f"消息 {i} 內容預覽: {msg['content'][:100]}...")
                else:
                    logger.warning(f"消息 {i} 內容為空!")
            
            # 添加完整的消息內容日誌（用於調試）
            logger.info("=== 發送給 AI 的完整消息內容 ===")
            for i, msg in enumerate(messages):
                logger.info(f"--- 消息 {i} ({msg['role']}) ---")
                logger.info(f"內容: {msg.get('content', '')}")
                logger.info("---")
            logger.info("=== 消息內容結束 ===")
            
            # 添加調試日誌：打印完整的 JSON 格式消息
            logger.info("=== 完整的 JSON 格式消息 ===")
            try:
                messages_json = json.dumps(messages, ensure_ascii=False, indent=2)
                logger.info(f"JSON 格式消息:\n{messages_json}")
            except Exception as e:
                logger.error(f"序列化消息失敗: {e}")
            logger.info("=== JSON 格式消息結束 ===")
            
            # 用於收集完整的回應
            full_response = []
            
            logger.info(f"檢查 AI 模型狀態: self.ai_model = {self.ai_model}")
            logger.info(f"AI 模型類型: {type(self.ai_model) if self.ai_model else 'None'}")
            
            if self.ai_model:
                logger.info("進入 AI 模型串流分支")
                try:
                    # 添加 AI 模型串流調用前的詳細日誌
                    logger.info("=== AI 模型串流調用參數 ===")
                    logger.info(f"provider_name: {provider_name}")
                    logger.info(f"model_id: {model_id}")
                    logger.info(f"messages 數量: {len(messages)}")
                    logger.info(f"其他參數: {kwargs}")
                    logger.info("=== AI 模型串流調用參數結束 ===")
                    
                    # 添加完整的調用參數日誌
                    logger.info("=== 完整的 AI 模型調用參數 ===")
                    call_params = {
                        "messages": messages,
                        "provider_name": provider_name,
                        "model_id": model_id,
                        **kwargs
                    }
                    try:
                        call_params_json = json.dumps(call_params, ensure_ascii=False, indent=2, default=str)
                        logger.info(f"完整調用參數:\n{call_params_json}")
                    except Exception as e:
                        logger.error(f"序列化調用參數失敗: {e}")
                    logger.info("=== 完整調用參數結束 ===")
                    
                    # 使用 AI 模型的串流功能
                    async def stream_claude_response():
                        """Claude 專用串流處理"""
                        stream_params = kwargs.copy()
                        stream_params['stream'] = True

                        # 直接調用 AI 模型，不使用 asyncio.to_thread
                        response = self.ai_model.create_chat_completion(
                            messages=messages,
                            provider_name=provider_name,
                            model_id=model_id,
                            **stream_params
                        )
                        
                        logger.info(f"Claude 串流開始，response 類型: {type(response)}")
                        logger.info(f"Response 屬性: {dir(response)}")
                        chunk_count = 0

                        # Anthropic 的串流響應是一個可迭代物件
                        try:
                            # 檢查 response 是否為串流響應
                            if hasattr(response, '__iter__'):
                                logger.info("Response 是可迭代的，開始處理串流")
                                # 直接迭代 response 物件
                                for chunk in response:
                                    chunk_count += 1
                                    logger.info(f"處理第 {chunk_count} 個 chunk，類型: {type(chunk)}")
                                    
                                    # 增加詳細日誌，記錄原始 chunk 數據
                                    try:
                                        if hasattr(chunk, 'model_dump_json'):
                                            chunk_json = chunk.model_dump_json(indent=2)
                                        elif hasattr(chunk, 'dict'):
                                            chunk_json = json.dumps(chunk.dict(), indent=2, ensure_ascii=False)
                                        else:
                                            chunk_json = str(chunk)
                                        logger.info(f"原始 Chunk {chunk_count}: {chunk_json}")
                                    except Exception as log_error:
                                        logger.warning(f"記錄 chunk 數據失敗: {log_error}, chunk: {chunk}")
                                    
                                    # 處理 Anthropic 的串流格式
                                    if hasattr(chunk, 'type'):
                                        logger.info(f"Chunk 類型: {chunk.type}")
                                        if chunk.type == 'content_block_delta':
                                            if hasattr(chunk.delta, 'text') and chunk.delta.text:
                                                token = chunk.delta.text
                                                logger.info(f"收到 content_block_delta token: {token}")
                                                full_response.append(token)
                                                yield token
                                        elif chunk.type == 'message_delta':
                                            if hasattr(chunk.delta, 'content') and chunk.delta.content:
                                                for content_block in chunk.delta.content:
                                                    if hasattr(content_block, 'text') and content_block.text:
                                                        token = content_block.text
                                                        logger.info(f"收到 message_delta token: {token}")
                                                        full_response.append(token)
                                                        yield token
                                        elif chunk.type == 'message_start':
                                            logger.info("收到 message_start 事件")
                                        elif chunk.type == 'message_stop':
                                            logger.info("收到 message_stop 事件")
                                        elif chunk.type == 'content_block_start':
                                            logger.info(f"收到 content_block_start 事件: index={chunk.index}")
                                        elif chunk.type == 'content_block_stop':
                                            logger.info(f"收到 content_block_stop 事件: index={chunk.index}")
                                        elif chunk.type == 'ping':
                                            logger.info("收到 ping 事件")
                                    else:
                                        # 嘗試直接訪問可能的文本內容
                                        logger.info(f"Chunk 沒有 type 屬性，嘗試直接訪問")
                                        if hasattr(chunk, 'content') and chunk.content:
                                            for content_block in chunk.content:
                                                if hasattr(content_block, 'text') and content_block.text:
                                                    token = content_block.text
                                                    logger.info(f"收到直接內容 token: {token}")
                                                    full_response.append(token)
                                                    yield token
                                        elif hasattr(chunk, 'text'):
                                            token = chunk.text
                                            logger.info(f"收到直接文本 token: {token}")
                                            full_response.append(token)
                                            yield token
                                        else:
                                            logger.warning(f"無法處理的 chunk 格式: {chunk}")
                            else:
                                logger.error("Response 不是可迭代的，無法進行串流處理")
                                logger.error(f"Response 類型: {type(response)}")
                                logger.error(f"Response 內容: {response}")
                                raise Exception("Response 不是串流格式")
                                
                        except Exception as e:
                            logger.error(f"處理 Claude 串流時發生錯誤: {str(e)}")
                            import traceback
                            logger.error(f"錯誤堆疊: {traceback.format_exc()}")
                            raise
                        
                        logger.info(f"Claude 串流結束，總共處理 {chunk_count} 個 chunk")

                    async def stream_openai_response():
                        """OpenAI 兼容串流處理"""
                        stream_params = kwargs.copy()
                        stream_params['stream'] = True

                        # 直接調用 AI 模型，不使用 asyncio.to_thread
                        response = self.ai_model.create_chat_completion(
                            messages=messages,
                            provider_name=provider_name,
                            model_id=model_id,
                            **stream_params
                        )

                        for chunk in response:
                            # 安全檢查：確保 chunk 有 choices 屬性
                            if hasattr(chunk, 'choices') and chunk.choices and len(chunk.choices) > 0:
                                if hasattr(chunk.choices[0], 'delta') and chunk.choices[0].delta.content:
                                    token = chunk.choices[0].delta.content
                                    full_response.append(token)
                                    yield token
                                elif hasattr(chunk.choices[0], 'message') and chunk.choices[0].message.content:
                                    token = chunk.choices[0].message.content
                                    full_response.append(token)
                                    yield token

                    # 根據提供商選擇對應的串流函數
                    if provider_name == 'claude':
                        async for token in stream_claude_response():
                            yield token
                    else:
                        async for token in stream_openai_response():
                            yield token
                    
                except Exception as e:
                    logger.error(f"AI 模型串流調用失敗: {str(e)}")
                    # 回退到模擬串流回應 - 提供更智能的回應
                    response_text = f"你好！我是 {user_role} 助手。你說了：{combined_prompt}。我會認真回答你的問題。"
                    for char in response_text:
                        full_response.append(char)
                        yield char
                        await asyncio.sleep(0.05)
            else:
                # 模擬串流回應 - 提供更智能的回應
                response_text = f"你好！我是 {user_role} 助手。你說了：{combined_prompt}。我會認真回答你的問題。"
                for char in response_text:
                    full_response.append(char)
                    yield char
                    await asyncio.sleep(0.05)

            # 串流完成後，執行後續處理（只執行一次）
            response_text = "".join(full_response)
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # 添加調試日誌
            logger.info(f"串流完成，full_response 長度: {len(full_response)}")
            logger.info(f"response_text 長度: {len(response_text)}")
            logger.info(f"response_text 內容預覽: {response_text[:100]}...")
            
            # 檢查回應是否為空
            if not response_text or not response_text.strip():
                logger.warning("串流回應為空，使用默認回應")
                response_text = "抱歉，我無法生成回應。請重新嘗試。"
            
            # ===== 串流完成後，只調用一次 Task 系統保存 AI 回應 =====
            ai_task_submitted = False  # 標記是否已提交 AI 回應任務
            ai_message_saved = False  # 標記是否已保存 AI 回應
            
            try:
                if TASK_SYSTEM_AVAILABLE and not ai_task_submitted:
                    # 提交保存 AI 回應任務（串流完成後）
                    ai_task_result = task_manager.submit_chat_task(
                        user_id=user_id,
                        room_id=room_id,
                        action="save_message",
                        data={
                            "content": response_text,
                            "role": "ai",
                            "is_streaming": False  # 串流已完成，標記為非串流模式
                        }
                    )
                    
                    if ai_task_result.get('status') == 'success':
                        logger.info(f"AI 回應保存任務已提交: {ai_task_result.get('task_id')}")
                        ai_task_submitted = True
                        ai_message_saved = True  # 標記已保存
                    elif ai_task_result.get('status') == 'skipped':
                        logger.info(f"AI 回應任務已存在，跳過重複提交: {ai_task_result.get('task_id')}")
                        # 即使任務已存在，也要確保消息被保存，回退到本地處理
                        logger.info("回退到本地處理以確保消息保存")
                        ai_task_submitted = False  # 不設置為 True，讓回退邏輯執行
                    else:
                        logger.warning(f"AI 回應保存任務提交失敗: {ai_task_result.get('error')}")
                        # 實現回退邏輯
                        ai_task_submitted = False  # 不設置為 True，讓回退邏輯執行
                else:
                    logger.warning("Task 系統不可用或失敗，使用回退處理")
                    
            except Exception as e:
                logger.error(f"Task 系統調用失敗: {str(e)}")
                # 實現回退邏輯
            
            # 回退到原有的直接處理方式（只執行一次，串流完成後）
            if self.context_manager and response_text.strip() and not ai_message_saved:
                try:
                    # 異步儲存AI回應（串流完成後，只執行一次）
                    await self.context_manager.save_message_async(
                        user_id=user_id,
                        room_id=room_id,
                        role="ai",
                        content=response_text,
                        tags=None,
                        status="pending",
                        is_streaming=False  # 串流已完成，標記為非串流模式
                    )
                    logger.info(f"已將AI回應加入儲存隊列: {user_id}")
                    ai_message_saved = True  # 標記已完成
                except Exception as e:
                    logger.warning(f"儲存AI回應失敗: {str(e)}")
            
            # 確保只執行一次向量化處理
            if self.context_manager and response_text.strip() and ai_message_saved:
                try:
                    # 異步處理用戶所有未向量化消息（串流完成後）
                    await self.context_manager.vectorize_user_messages_async(user_id)
                    logger.info(f"已觸發向量化處理: {user_id}")
                except Exception as e:
                    logger.warning(f"觸發向量化處理失敗: {str(e)}")

        except Exception as e:
            logger.error(f"處理串流聊天請求時出錯: {str(e)}")
            raise

    async def search_similar_conversations(
        self,
        query: str,
        role: Optional[str] = None,
        k: int = 5
    ) -> List[Dict]:
        """搜索相似对话"""
        try:
            # 確保 LangChain 組件已初始化
            await self._init_langchain_components()
            
            if self.context_manager:
                # 使用 LangChain 上下文管理
                context_results = await self.context_manager.search_similar_contexts(
                    query=query,
                    role=role,
                    k=k
                )
                
                archive_results = await self.context_manager.search_archives(
                    query=query,
                    role=role,
                    k=k
                )
                
                # 合并结果
                results = []
                results.extend(context_results)
                results.extend(archive_results)
                
                # 按时间排序
                results.sort(
                    key=lambda x: x.get("metadata", {}).get("timestamp", ""),
                    reverse=True
                )
                
                return results[:k]
            else:
                # 簡化的搜索實現
                results = []
                return results[:k]
            
        except Exception as e:
            logger.error(f"搜索相似对话时出错: {str(e)}")
            return []

    async def get_conversation_details(
        self,
        conversation_id: str
    ) -> Optional[Dict]:
        """获取对话详细信息"""
        try:
            # 確保 LangChain 組件已初始化
            await self._init_langchain_components()
            
            if self.context_manager:
                # 获取上下文
                context = await self.context_manager.get_conversation_context(conversation_id)
                
                # 获取归档
                archive = await self.context_manager.get_conversation_archive(conversation_id)
                
                if context or archive:
                    return {
                        "conversation_id": conversation_id,
                        "context": context,
                        "archive": archive
                    }
                return None
            else:
                # 簡化的實現
                return {
                    "conversation_id": conversation_id,
                    "context": None,
                    "archive": None
                }
            
        except Exception as e:
            logger.error(f"获取对话详细信息时出错: {str(e)}")
            return None

    async def close(self):
        """关闭资源"""
        await self.task_manager.close()
        if self.context_manager:
            await self.context_manager.close()
        if self.context_processing_task and not self.context_processing_task.done():
            self.context_processing_task.cancel()
            try:
                await self.context_processing_task
            except asyncio.CancelledError:
                pass

# 使用示例
if __name__ == "__main__":
    import asyncio
    
    async def test():
        chat_manager = ChatManager()
        try:
            # 测试流式聊天
            async for token in chat_manager.stream_chat_completion(
                room_id="test_room",
                user_id="test_user",
                user_role="测试角色",
                message="你好，请介绍一下你自己"
            ):
                print(token, end="", flush=True)
            print("\n")
            
            # 测试获取历史记录
            history = await chat_manager.get_chat_history("test_user", "test_room")
            print("\n聊天历史:", history)
            
        except Exception as e:
            print(f"错误: {str(e)}")
    
    asyncio.run(test()) 