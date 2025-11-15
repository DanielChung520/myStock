"""
動作分發器
根據語義分析結果觸發不同的預備動作
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional, Callable, Awaitable
from enum import Enum
from dataclasses import dataclass
from pathlib import Path

logger = logging.getLogger(__name__)

class ActionType(Enum):
    """動作類型枚舉"""
    # 基礎動作
    MEANINGLESS = "meaningless"           # 無意義，跳過上下文
    GENERAL_CHAT = "general_chat"         # 一般對話
    
    # 資訊檢索動作
    WEB_SEARCH = "web_search"             # 網路搜索
    KNOWLEDGE_BASE_SEARCH = "kb_search"   # 知識庫搜索
    INTERNAL_DOC_SEARCH = "doc_search"    # 內部文檔搜索
    NEWS_SEARCH = "news_search"           # 新聞搜索
    
    # 資料處理動作
    DATA_ANALYSIS = "data_analysis"       # 資料分析
    CHART_GENERATION = "chart_gen"        # 圖表生成
    REPORT_GENERATION = "report_gen"      # 報告生成
    
    # 系統動作
    SYSTEM_CONFIG = "system_config"       # 系統配置
    USER_PREFERENCE = "user_pref"         # 用戶偏好
    SESSION_MANAGEMENT = "session_mgmt"   # 會話管理
    
    # 專業領域動作
    STOCK_ANALYSIS = "stock_analysis"     # 股票分析
    FINANCIAL_ANALYSIS = "financial_analysis"  # 財務分析
    TECHNICAL_ANALYSIS = "technical_analysis"  # 技術分析
    
    # 多模態動作
    IMAGE_ANALYSIS = "image_analysis"     # 圖像分析
    AUDIO_PROCESSING = "audio_processing" # 音頻處理
    DOCUMENT_PARSING = "doc_parsing"      # 文檔解析
    
    # 外部集成動作
    API_CALL = "api_call"                 # API調用
    DATABASE_QUERY = "db_query"           # 資料庫查詢
    EMAIL_SEND = "email_send"             # 發送郵件
    
    # 學習和優化動作
    FEEDBACK_COLLECTION = "feedback"      # 反饋收集
    MODEL_TUNING = "model_tuning"         # 模型調優
    PERFORMANCE_MONITORING = "perf_monitor"  # 性能監控

@dataclass
class ActionConfig:
    """動作配置"""
    action_type: ActionType
    priority: int = 1  # 優先級 1-10，10最高
    parallel: bool = False  # 是否可並行執行
    timeout: float = 30.0  # 超時時間（秒）
    required_params: List[str] = None  # 必需參數
    optional_params: List[str] = None  # 可選參數
    dependencies: List[ActionType] = None  # 依賴的其他動作

@dataclass
class ActionResult:
    """動作執行結果"""
    action_type: ActionType
    success: bool
    data: Any = None
    error: str = None
    execution_time: float = 0.0
    metadata: Dict[str, Any] = None

class ActionDispatcher:
    """動作分發器"""
    
    def __init__(self):
        self.action_handlers: Dict[ActionType, Callable] = {}
        self.action_configs: Dict[ActionType, ActionConfig] = {}
        self._setup_default_configs()
        self._setup_default_handlers()
    
    def _setup_default_configs(self):
        """設置默認動作配置"""
        self.action_configs = {
            # 基礎動作
            ActionType.MEANINGLESS: ActionConfig(
                action_type=ActionType.MEANINGLESS,
                priority=10,
                parallel=False,
                timeout=1.0
            ),
            ActionType.GENERAL_CHAT: ActionConfig(
                action_type=ActionType.GENERAL_CHAT,
                priority=5,
                parallel=False,
                timeout=10.0
            ),
            
            # 資訊檢索動作
            ActionType.WEB_SEARCH: ActionConfig(
                action_type=ActionType.WEB_SEARCH,
                priority=8,
                parallel=True,
                timeout=15.0,
                required_params=['query']
            ),
            ActionType.KNOWLEDGE_BASE_SEARCH: ActionConfig(
                action_type=ActionType.KNOWLEDGE_BASE_SEARCH,
                priority=7,
                parallel=True,
                timeout=10.0,
                required_params=['query']
            ),
            ActionType.INTERNAL_DOC_SEARCH: ActionConfig(
                action_type=ActionType.INTERNAL_DOC_SEARCH,
                priority=8,
                parallel=True,
                timeout=12.0,
                required_params=['query']
            ),
            ActionType.NEWS_SEARCH: ActionConfig(
                action_type=ActionType.NEWS_SEARCH,
                priority=6,
                parallel=True,
                timeout=8.0,
                required_params=['query']
            ),
            
            # 資料處理動作
            ActionType.DATA_ANALYSIS: ActionConfig(
                action_type=ActionType.DATA_ANALYSIS,
                priority=7,
                parallel=False,
                timeout=20.0,
                required_params=['data_source']
            ),
            ActionType.CHART_GENERATION: ActionConfig(
                action_type=ActionType.CHART_GENERATION,
                priority=6,
                parallel=True,
                timeout=15.0,
                required_params=['data', 'chart_type']
            ),
            ActionType.REPORT_GENERATION: ActionConfig(
                action_type=ActionType.REPORT_GENERATION,
                priority=5,
                parallel=False,
                timeout=30.0,
                dependencies=[ActionType.DATA_ANALYSIS]
            ),
            
            # 專業領域動作
            ActionType.STOCK_ANALYSIS: ActionConfig(
                action_type=ActionType.STOCK_ANALYSIS,
                priority=8,
                parallel=True,
                timeout=20.0,
                required_params=['symbol']
            ),
            ActionType.FINANCIAL_ANALYSIS: ActionConfig(
                action_type=ActionType.FINANCIAL_ANALYSIS,
                priority=7,
                parallel=True,
                timeout=25.0,
                required_params=['company']
            ),
            ActionType.TECHNICAL_ANALYSIS: ActionConfig(
                action_type=ActionType.TECHNICAL_ANALYSIS,
                priority=7,
                parallel=True,
                timeout=18.0,
                required_params=['symbol', 'timeframe']
            ),
            
            # 外部集成動作
            ActionType.API_CALL: ActionConfig(
                action_type=ActionType.API_CALL,
                priority=6,
                parallel=True,
                timeout=10.0,
                required_params=['api_name', 'endpoint']
            ),
            ActionType.DATABASE_QUERY: ActionConfig(
                action_type=ActionType.DATABASE_QUERY,
                priority=7,
                parallel=True,
                timeout=8.0,
                required_params=['query']
            ),
            
            # 系統動作
            ActionType.SYSTEM_CONFIG: ActionConfig(
                action_type=ActionType.SYSTEM_CONFIG,
                priority=9,
                parallel=False,
                timeout=5.0
            ),
            ActionType.USER_PREFERENCE: ActionConfig(
                action_type=ActionType.USER_PREFERENCE,
                priority=8,
                parallel=False,
                timeout=3.0
            ),
            
            # 學習和優化動作
            ActionType.FEEDBACK_COLLECTION: ActionConfig(
                action_type=ActionType.FEEDBACK_COLLECTION,
                priority=3,
                parallel=True,
                timeout=2.0
            ),
            ActionType.PERFORMANCE_MONITORING: ActionConfig(
                action_type=ActionType.PERFORMANCE_MONITORING,
                priority=2,
                parallel=True,
                timeout=1.0
            )
        }
    
    def _setup_default_handlers(self):
        """設置默認動作處理器"""
        # 這裡可以註冊默認的處理器
        # 實際的處理器會在具體實現中註冊
        pass
    
    def register_handler(self, action_type: ActionType, handler: Callable):
        """註冊動作處理器"""
        self.action_handlers[action_type] = handler
        logger.info(f"註冊動作處理器: {action_type.value}")
    
    def get_actions_from_semantic(self, semantic_result: Dict[str, Any]) -> List[ActionType]:
        """根據語義分析結果確定需要的動作"""
        # 優先使用語義分析結果中的actions字段
        if 'actions' in semantic_result and semantic_result['actions']:
            actions = []
            for action_str in semantic_result['actions']:
                try:
                    action_type = ActionType(action_str)
                    actions.append(action_type)
                except ValueError:
                    logger.warning(f"無效的動作枚舉: {action_str}")
            
            if actions:
                # 按優先級排序
                actions.sort(key=lambda x: self.action_configs[x].priority, reverse=True)
                return actions
        
        # 如果沒有actions字段或為空，使用原有的邏輯判斷
        actions = []
        
        # 檢查是否為無意義輸入
        if semantic_result.get('method') == 'ai_meaningless':
            return [ActionType.MEANINGLESS]
        
        # 獲取主題和標籤
        topics = semantic_result.get('topics', [])
        entities = semantic_result.get('entities', [])
        tag = semantic_result.get('tag', '')
        sentiment = semantic_result.get('sentiment', 'neutral')
        
        # 根據主題判斷動作
        for topic in topics:
            topic_lower = topic.lower()
            
            # 股票相關
            if any(word in topic_lower for word in ['股票', '股價', '投資', '交易']):
                actions.extend([ActionType.STOCK_ANALYSIS, ActionType.TECHNICAL_ANALYSIS])
            
            # 財務相關
            if any(word in topic_lower for word in ['財務', '財報', '收入', '利潤']):
                actions.extend([ActionType.FINANCIAL_ANALYSIS, ActionType.DATA_ANALYSIS])
            
            # 新聞相關
            if any(word in topic_lower for word in ['新聞', '消息', '公告', '事件']):
                actions.append(ActionType.NEWS_SEARCH)
            
            # 資料分析相關
            if any(word in topic_lower for word in ['分析', '統計', '數據', '圖表']):
                actions.extend([ActionType.DATA_ANALYSIS, ActionType.CHART_GENERATION])
            
            # 報告相關
            if any(word in topic_lower for word in ['報告', '總結', '摘要']):
                actions.append(ActionType.REPORT_GENERATION)
            
            # 系統相關
            if any(word in topic_lower for word in ['設置', '配置', '偏好']):
                actions.append(ActionType.SYSTEM_CONFIG)
        
        # 根據實體判斷動作
        for entity in entities:
            entity_lower = entity.lower()
            
            # 股票代碼
            if len(entity) <= 6 and entity.isalnum():
                actions.append(ActionType.STOCK_ANALYSIS)
            
            # 公司名稱
            if any(word in entity_lower for word in ['公司', '集團', '股份', '有限']):
                actions.append(ActionType.FINANCIAL_ANALYSIS)
        
        # 根據標籤判斷動作
        tag_lower = tag.lower()
        if '查詢' in tag_lower or '搜索' in tag_lower:
            actions.extend([ActionType.WEB_SEARCH, ActionType.KNOWLEDGE_BASE_SEARCH])
        
        if '分析' in tag_lower:
            actions.append(ActionType.DATA_ANALYSIS)
        
        # 去重並排序
        unique_actions = list(set(actions))
        unique_actions.sort(key=lambda x: self.action_configs[x].priority, reverse=True)
        
        # 如果沒有特定動作，返回一般對話
        if not unique_actions:
            unique_actions = [ActionType.GENERAL_CHAT]
        
        return unique_actions
    
    async def execute_actions(self, actions: List[ActionType], context: Dict[str, Any]) -> List[ActionResult]:
        """執行動作列表"""
        results = []
        
        # 分離並行和串行動作
        parallel_actions = []
        sequential_actions = []
        
        for action in actions:
            config = self.action_configs.get(action)
            if config and config.parallel:
                parallel_actions.append(action)
            else:
                sequential_actions.append(action)
        
        # 執行並行動作
        if parallel_actions:
            logger.info(f"執行並行動作: {[a.value for a in parallel_actions]}")
            parallel_results = await self._execute_parallel_actions(parallel_actions, context)
            results.extend(parallel_results)
        
        # 執行串行動作
        for action in sequential_actions:
            logger.info(f"執行串行動作: {action.value}")
            result = await self._execute_single_action(action, context)
            results.append(result)
            
            # 如果動作失敗，可能需要調整後續動作
            if not result.success:
                logger.warning(f"動作執行失敗: {action.value} - {result.error}")
        
        return results
    
    async def _execute_parallel_actions(self, actions: List[ActionType], context: Dict[str, Any]) -> List[ActionResult]:
        """並行執行動作"""
        tasks = []
        for action in actions:
            task = asyncio.create_task(self._execute_single_action(action, context))
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # 處理結果
        action_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                action_results.append(ActionResult(
                    action_type=actions[i],
                    success=False,
                    error=str(result)
                ))
            else:
                action_results.append(result)
        
        return action_results
    
    async def _execute_single_action(self, action: ActionType, context: Dict[str, Any]) -> ActionResult:
        """執行單個動作"""
        start_time = asyncio.get_event_loop().time()
        
        try:
            config = self.action_configs.get(action)
            if not config:
                return ActionResult(
                    action_type=action,
                    success=False,
                    error="未找到動作配置"
                )
            
            # 檢查處理器是否存在
            handler = self.action_handlers.get(action)
            if not handler:
                return ActionResult(
                    action_type=action,
                    success=False,
                    error="未找到動作處理器"
                )
            
            # 檢查必需參數
            if config.required_params:
                missing_params = [param for param in config.required_params if param not in context]
                if missing_params:
                    return ActionResult(
                        action_type=action,
                        success=False,
                        error=f"缺少必需參數: {missing_params}"
                    )
            
            # 執行動作
            result_data = await handler(context)
            
            execution_time = asyncio.get_event_loop().time() - start_time
            
            return ActionResult(
                action_type=action,
                success=True,
                data=result_data,
                execution_time=execution_time
            )
            
        except asyncio.TimeoutError:
            return ActionResult(
                action_type=action,
                success=False,
                error="執行超時"
            )
        except Exception as e:
            execution_time = asyncio.get_event_loop().time() - start_time
            return ActionResult(
                action_type=action,
                success=False,
                error=str(e),
                execution_time=execution_time
            )
    
    def get_action_summary(self, results: List[ActionResult]) -> Dict[str, Any]:
        """獲取動作執行摘要"""
        summary = {
            'total_actions': len(results),
            'successful_actions': len([r for r in results if r.success]),
            'failed_actions': len([r for r in results if not r.success]),
            'total_execution_time': sum(r.execution_time for r in results),
            'action_breakdown': {},
            'errors': []
        }
        
        for result in results:
            action_name = result.action_type.value
            if action_name not in summary['action_breakdown']:
                summary['action_breakdown'][action_name] = {
                    'count': 0,
                    'success_count': 0,
                    'total_time': 0.0
                }
            
            summary['action_breakdown'][action_name]['count'] += 1
            summary['action_breakdown'][action_name]['total_time'] += result.execution_time
            
            if result.success:
                summary['action_breakdown'][action_name]['success_count'] += 1
            else:
                summary['errors'].append({
                    'action': action_name,
                    'error': result.error
                })
        
        return summary 