"""
企業級對話框架
整合語義分析、動作分發、上下文管理、LLM調用等核心組件
支持企業級擴展和定制化需求
"""

import asyncio
import logging
import json
import time
from typing import Dict, List, Any, Optional, AsyncGenerator, Callable, Union
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
import uuid
from datetime import datetime, timedelta

# 導入現有組件 - 更新路徑
from .semantic_analyzer import SemanticAnalyzer
from .action_dispatcher import ActionDispatcher, ActionType, ActionResult
from .action_handlers import ActionHandlers
from ..chat.context_memory_manager import ContextMemoryManager
from .filter_manager import FilterManager

# 導入日誌系統 - 更新路徑
from ..logs.semantic_logger import get_semantic_logger, log_performance

logger = get_semantic_logger("enterprise_chat_framework")

class ConversationState(Enum):
    """對話狀態枚舉"""
    INITIALIZED = "initialized"
    PROCESSING = "processing"
    WAITING_FOR_ACTION = "waiting_for_action"
    GENERATING_RESPONSE = "generating_response"
    COMPLETED = "completed"
    ERROR = "error"
    TIMEOUT = "timeout"

class ResponseType(Enum):
    """響應類型枚舉"""
    TEXT = "text"
    STREAM = "stream"
    MULTIMODAL = "multimodal"
    INTERACTIVE = "interactive"
    STRUCTURED = "structured"

@dataclass
class ConversationContext:
    """對話上下文"""
    session_id: str
    user_id: str
    room_id: str
    user_role: str
    state: ConversationState = ConversationState.INITIALIZED
    start_time: datetime = field(default_factory=datetime.now)
    last_activity: datetime = field(default_factory=datetime.now)
    
    # 語義分析結果
    semantic_analysis: Optional[Dict[str, Any]] = None
    
    # 動作執行結果
    action_results: List[ActionResult] = field(default_factory=list)
    
    # 上下文信息
    context_messages: List[Dict[str, str]] = field(default_factory=list)
    retrieved_documents: List[Dict[str, Any]] = field(default_factory=list)
    
    # 配置參數
    config: Dict[str, Any] = field(default_factory=dict)
    
    # 元數據
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class FrameworkConfig:
    """框架配置"""
    # 核心組件配置
    enable_semantic_analysis: bool = True
    enable_action_dispatch: bool = True
    enable_context_memory: bool = True
    enable_streaming: bool = True
    
    # 性能配置
    max_concurrent_conversations: int = 100
    conversation_timeout: float = 300.0  # 5分鐘
    max_context_messages: int = 20
    max_retrieved_documents: int = 10
    
    # 成本控制
    max_tokens_per_request: int = 4000
    cost_budget_per_session: float = 1.0  # 美元
    enable_token_tracking: bool = True
    
    # 企業功能
    enable_enterprise_features: bool = True
    enable_audit_logging: bool = True
    enable_performance_monitoring: bool = True
    
    # 擴展點
    custom_handlers: Dict[str, Callable] = field(default_factory=dict)
    middleware_pipeline: List[Callable] = field(default_factory=list)

class EnterpriseChatFramework:
    """企業級對話框架"""
    
    def __init__(self, config: Optional[FrameworkConfig] = None):
        """初始化框架"""
        self.config = config or FrameworkConfig()
        self.conversations: Dict[str, ConversationContext] = {}
        self.active_conversations = 0
        
        # 初始化核心組件
        self._init_core_components()
        
        # 初始化企業功能
        if self.config.enable_enterprise_features:
            self._init_enterprise_features()
        
        # 初始化擴展點
        self._init_extension_points()
        
        logger.info("企業級對話框架初始化完成")
    
    def _init_core_components(self):
        """初始化核心組件"""
        # 語義分析器
        if self.config.enable_semantic_analysis:
            self.semantic_analyzer = SemanticAnalyzer()
            logger.info("語義分析器初始化完成")
        
        # 動作分發器
        if self.config.enable_action_dispatch:
            self.action_dispatcher = ActionDispatcher()
            self.action_handlers = ActionHandlers()
            logger.info("動作分發器初始化完成")
        
        # 上下文記憶管理器
        if self.config.enable_context_memory:
            self.context_manager = ContextMemoryManager()
            logger.info("上下文記憶管理器初始化完成")
        
        # 過濾管理器
        self.filter_manager = FilterManager()
        logger.info("過濾管理器初始化完成")
    
    def _init_enterprise_features(self):
        """初始化企業功能"""
        # 審計日誌
        if self.config.enable_audit_logging:
            self.audit_logger = self._create_audit_logger()
        
        # 性能監控
        if self.config.enable_performance_monitoring:
            self.performance_monitor = self._create_performance_monitor()
        
        # 成本追蹤
        if self.config.enable_token_tracking:
            self.cost_tracker = self._create_cost_tracker()
    
    def _init_extension_points(self):
        """初始化擴展點"""
        self.middleware_pipeline = self.config.middleware_pipeline.copy()
        self.custom_handlers = self.config.custom_handlers.copy()
        
        # 註冊默認中間件
        self._register_default_middleware()
    
    def _create_audit_logger(self):
        """創建審計日誌器"""
        # 實現審計日誌功能
        pass
    
    def _create_performance_monitor(self):
        """創建性能監控器"""
        # 實現性能監控功能
        pass
    
    def _create_cost_tracker(self):
        """創建成本追蹤器"""
        # 實現成本追蹤功能
        pass
    
    def _register_default_middleware(self):
        """註冊默認中間件"""
        # 輸入驗證中間件
        self.add_middleware(self._input_validation_middleware)
        
        # 會話管理中間件
        self.add_middleware(self._session_management_middleware)
        
        # 成本控制中間件
        if self.config.enable_token_tracking:
            self.add_middleware(self._cost_control_middleware)
    
    def add_middleware(self, middleware_func: Callable):
        """添加中間件"""
        self.middleware_pipeline.append(middleware_func)
    
    def register_custom_handler(self, name: str, handler: Callable):
        """註冊自定義處理器"""
        self.custom_handlers[name] = handler
    
    async def _input_validation_middleware(self, context: ConversationContext, message: str) -> Union[str, None]:
        """輸入驗證中間件"""
        if not message or not message.strip():
            raise ValueError("消息不能為空")
        
        if len(message) > 10000:  # 限制消息長度
            raise ValueError("消息長度超過限制")
        
        return message
    
    async def _session_management_middleware(self, context: ConversationContext, message: str) -> str:
        """會話管理中間件"""
        context.last_activity = datetime.now()
        
        # 檢查會話超時
        if (datetime.now() - context.start_time).total_seconds() > self.config.conversation_timeout:
            context.state = ConversationState.TIMEOUT
            raise TimeoutError("會話超時")
        
        return message
    
    async def _cost_control_middleware(self, context: ConversationContext, message: str) -> str:
        """成本控制中間件"""
        # 檢查成本預算
        if hasattr(self, 'cost_tracker'):
            current_cost = self.cost_tracker.get_session_cost(context.session_id)
            if current_cost > self.config.cost_budget_per_session:
                raise ValueError("超出成本預算")
        
        return message
    
    async def create_conversation(
        self,
        user_id: str,
        room_id: str,
        user_role: str = "user",
        config: Optional[Dict[str, Any]] = None
    ) -> str:
        """創建新對話"""
        session_id = str(uuid.uuid4())
        
        # 檢查並發限制
        if self.active_conversations >= self.config.max_concurrent_conversations:
            raise RuntimeError("達到最大並發對話數限制")
        
        # 創建對話上下文
        context = ConversationContext(
            session_id=session_id,
            user_id=user_id,
            room_id=room_id,
            user_role=user_role,
            config=config or {}
        )
        
        self.conversations[session_id] = context
        self.active_conversations += 1
        
        logger.info(f"創建新對話: {session_id}, 用戶: {user_id}")
        return session_id
    
    async def process_message(
        self,
        session_id: str,
        message: str,
        response_type: ResponseType = ResponseType.TEXT,
        **kwargs
    ) -> Union[str, AsyncGenerator[str, None], Dict[str, Any]]:
        """處理用戶消息"""
        start_time = time.time()
        
        try:
            # 獲取對話上下文
            context = self.conversations.get(session_id)
            if not context:
                raise ValueError(f"對話不存在: {session_id}")
            
            context.state = ConversationState.PROCESSING
            
            # 執行中間件管道
            processed_message = message
            for middleware in self.middleware_pipeline:
                processed_message = await middleware(context, processed_message)
            
            # 執行核心處理流程
            result = await self._execute_core_pipeline(context, processed_message, response_type, **kwargs)
            
            # 記錄性能指標
            processing_time = time.time() - start_time
            log_performance("消息處理", processing_time)
            
            return result
            
        except Exception as e:
            logger.error(f"處理消息失敗: {e}")
            if session_id in self.conversations:
                self.conversations[session_id].state = ConversationState.ERROR
            raise
    
    async def _execute_core_pipeline(
        self,
        context: ConversationContext,
        message: str,
        response_type: ResponseType,
        **kwargs
    ) -> Union[str, AsyncGenerator[str, None], Dict[str, Any]]:
        """執行核心處理管道"""
        
        # 階段1: 語義分析
        if self.config.enable_semantic_analysis:
            context.semantic_analysis = await self.semantic_analyzer.analyze_semantics(
                message, context.user_role
            )
            logger.info(f"語義分析完成: {context.semantic_analysis.get('actions', [])}")
        
        # 階段2: 動作分發和執行
        if self.config.enable_action_dispatch and context.semantic_analysis:
            actions = self.action_dispatcher.get_actions_from_semantic(context.semantic_analysis)
            if actions:
                context.state = ConversationState.WAITING_FOR_ACTION
                context.action_results = await self.action_dispatcher.execute_actions(
                    actions, {
                        'message': message,
                        'context': context,
                        'user_id': context.user_id,
                        'room_id': context.room_id
                    }
                )
                logger.info(f"動作執行完成: {len(context.action_results)} 個動作")
        
        # 階段3: 上下文檢索
        if self.config.enable_context_memory:
            # 檢索相關文檔
            if hasattr(self, 'context_manager'):
                context.retrieved_documents = await self.context_manager.search_similar_contexts(
                    query=message,
                    role=context.user_role,
                    k=self.config.max_retrieved_documents
                )
            
            # 獲取歷史消息
            if hasattr(self, 'context_manager'):
                recent_messages = await self.context_manager.get_recent_messages(
                    context.user_id,
                    limit=self.config.max_context_messages
                )
                context.context_messages = recent_messages
        
        # 階段4: 生成響應
        context.state = ConversationState.GENERATING_RESPONSE
        
        if response_type == ResponseType.STREAM:
            return self._generate_streaming_response(context, message, **kwargs)
        elif response_type == ResponseType.STRUCTURED:
            return await self._generate_structured_response(context, message, **kwargs)
        else:
            return await self._generate_text_response(context, message, **kwargs)
    
    async def _generate_text_response(
        self,
        context: ConversationContext,
        message: str,
        **kwargs
    ) -> str:
        """生成文本響應"""
        # 構建系統提示詞
        system_prompt = self._build_enhanced_system_prompt(context, message)
        
        # 構建消息列表
        messages = self._build_messages(context, system_prompt, message)
        
        # 調用LLM
        response = await self._call_llm(messages, context, **kwargs)
        
        # 保存對話記錄
        await self._save_conversation(context, message, response)
        
        context.state = ConversationState.COMPLETED
        return response
    
    async def _generate_streaming_response(
        self,
        context: ConversationContext,
        message: str,
        **kwargs
    ) -> AsyncGenerator[str, None]:
        """生成流式響應"""
        # 構建系統提示詞
        system_prompt = self._build_enhanced_system_prompt(context, message)
        
        # 構建消息列表
        messages = self._build_messages(context, system_prompt, message)
        
        # 流式調用LLM
        async for chunk in self._call_llm_stream(messages, context, **kwargs):
            yield chunk
        
        # 保存對話記錄（在流式完成後）
        await self._save_conversation(context, message, "".join(chunk for chunk in self._stream_buffer))
        
        context.state = ConversationState.COMPLETED
    
    async def _generate_structured_response(
        self,
        context: ConversationContext,
        message: str,
        **kwargs
    ) -> Dict[str, Any]:
        """生成結構化響應"""
        response_text = await self._generate_text_response(context, message, **kwargs)
        
        return {
            'response': response_text,
            'semantic_analysis': context.semantic_analysis,
            'action_results': [result.__dict__ for result in context.action_results],
            'retrieved_documents': context.retrieved_documents,
            'context_messages': context.context_messages,
            'metadata': {
                'session_id': context.session_id,
                'processing_time': time.time(),
                'state': context.state.value
            }
        }
    
    def _build_enhanced_system_prompt(self, context: ConversationContext, message: str) -> str:
        """構建增強的系統提示詞"""
        prompt_parts = []
        
        # 基礎角色定義
        prompt_parts.append(f"你是一個專業的AI助手，專門為{context.user_role}提供服務。")
        
        # 動作結果整合
        if context.action_results:
            action_summary = self.action_dispatcher.get_action_summary(context.action_results)
            prompt_parts.append(f"\n執行的動作結果：\n{json.dumps(action_summary, ensure_ascii=False)}")
        
        # 檢索文檔整合
        if context.retrieved_documents:
            docs_text = "\n".join([doc.get('content', '') for doc in context.retrieved_documents[:3]])
            prompt_parts.append(f"\n相關參考資料：\n{docs_text}")
        
        # 企業特定指令
        if self.config.enable_enterprise_features:
            prompt_parts.append("\n請提供準確、專業的回答，並考慮企業環境的特殊需求。")
        
        return "\n".join(prompt_parts)
    
    def _build_messages(
        self,
        context: ConversationContext,
        system_prompt: str,
        user_message: str
    ) -> List[Dict[str, str]]:
        """構建消息列表"""
        messages = [{"role": "system", "content": system_prompt}]
        
        # 添加歷史消息
        for msg in context.context_messages[-self.config.max_context_messages:]:
            if msg.get('content', '').strip():
                messages.append({
                    "role": msg['role'],
                    "content": msg['content']
                })
        
        # 添加當前用戶消息
        messages.append({"role": "user", "content": user_message})
        
        return messages
    
    async def _call_llm(self, messages: List[Dict[str, str]], context: ConversationContext, **kwargs) -> str:
        """調用LLM"""
        # 這裡應該調用實際的LLM服務
        # 暫時返回模擬響應
        return f"這是對消息的回應。會話ID: {context.session_id}"
    
    async def _call_llm_stream(
        self,
        messages: List[Dict[str, str]],
        context: ConversationContext,
        **kwargs
    ) -> AsyncGenerator[str, None]:
        """流式調用LLM"""
        # 這裡應該調用實際的流式LLM服務
        # 暫時返回模擬流式響應
        response = f"這是流式回應。會話ID: {context.session_id}"
        for char in response:
            yield char
            await asyncio.sleep(0.05)
    
    async def _save_conversation(self, context: ConversationContext, user_message: str, ai_response: str):
        """保存對話記錄"""
        if hasattr(self, 'context_manager'):
            try:
                # 保存用戶消息
                await self.context_manager.save_message_async(
                    user_id=context.user_id,
                    room_id=context.room_id,
                    role="user",
                    content=user_message,
                    tags=context.semantic_analysis.get('tags', []) if context.semantic_analysis else None
                )
                
                # 保存AI響應
                await self.context_manager.save_message_async(
                    user_id=context.user_id,
                    room_id=context.room_id,
                    role="assistant",
                    content=ai_response,
                    tags=context.semantic_analysis.get('tags', []) if context.semantic_analysis else None
                )
                
                logger.info(f"對話記錄已保存: {context.session_id}")
            except Exception as e:
                logger.error(f"保存對話記錄失敗: {e}")
    
    async def get_conversation_status(self, session_id: str) -> Optional[Dict[str, Any]]:
        """獲取對話狀態"""
        context = self.conversations.get(session_id)
        if not context:
            return None
        
        return {
            'session_id': session_id,
            'state': context.state.value,
            'start_time': context.start_time.isoformat(),
            'last_activity': context.last_activity.isoformat(),
            'user_id': context.user_id,
            'room_id': context.room_id,
            'user_role': context.user_role
        }
    
    async def close_conversation(self, session_id: str):
        """關閉對話"""
        if session_id in self.conversations:
            context = self.conversations[session_id]
            context.state = ConversationState.COMPLETED
            
            # 清理資源
            del self.conversations[session_id]
            self.active_conversations -= 1
            
            logger.info(f"對話已關閉: {session_id}")
    
    async def cleanup_expired_conversations(self):
        """清理過期對話"""
        current_time = datetime.now()
        expired_sessions = []
        
        for session_id, context in self.conversations.items():
            if (current_time - context.last_activity).total_seconds() > self.config.conversation_timeout:
                expired_sessions.append(session_id)
        
        for session_id in expired_sessions:
            await self.close_conversation(session_id)
        
        if expired_sessions:
            logger.info(f"清理了 {len(expired_sessions)} 個過期對話")
    
    def get_framework_stats(self) -> Dict[str, Any]:
        """獲取框架統計信息"""
        return {
            'active_conversations': self.active_conversations,
            'total_conversations': len(self.conversations),
            'max_concurrent': self.config.max_concurrent_conversations,
            'framework_config': {
                'enable_semantic_analysis': self.config.enable_semantic_analysis,
                'enable_action_dispatch': self.config.enable_action_dispatch,
                'enable_context_memory': self.config.enable_context_memory,
                'enable_streaming': self.config.enable_streaming
            }
        }
    
    async def shutdown(self):
        """關閉框架"""
        # 關閉所有對話
        for session_id in list(self.conversations.keys()):
            await self.close_conversation(session_id)
        
        # 關閉核心組件
        if hasattr(self, 'context_manager'):
            await self.context_manager.close()
        
        logger.info("企業級對話框架已關閉")

# 工廠函數
def create_enterprise_chat_framework(
    config: Optional[FrameworkConfig] = None,
    custom_handlers: Optional[Dict[str, Callable]] = None,
    middleware: Optional[List[Callable]] = None
) -> EnterpriseChatFramework:
    """創建企業級對話框架實例"""
    if config is None:
        config = FrameworkConfig()
    
    if custom_handlers:
        config.custom_handlers.update(custom_handlers)
    
    if middleware:
        config.middleware_pipeline.extend(middleware)
    
    return EnterpriseChatFramework(config) 