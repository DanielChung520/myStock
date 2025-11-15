"""
語義分析模組
使用便宜的模型進行高效的語義分析
"""

import json
import logging
import time
import re
import tiktoken
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path
import configparser

# 導入同目錄下的過濾管理器 - 更新路徑
from .filter_manager import FilterManager

# 導入專門的日誌系統 - 更新路徑
from ..logs.semantic_logger import (
    get_semantic_logger, 
    log_semantic_analysis, 
    log_filtered_input, 
    log_token_stats, 
    log_error, 
    log_performance,
    log_ai_meaningless
)

# 使用專門的語義分析日誌器
logger = get_semantic_logger("semantic_analyzer")

class SemanticAnalyzer:
    """語義分析器 - 使用便宜的模型"""
    
    def __init__(self, config_path: Optional[str] = None):
        """初始化語義分析器"""
        start_time = time.time()
        
        self.config = self._load_config(config_path)
        self.ai_model = None
        self._cache = {}
        self._last_analysis = {}
        self._token_stats = {
            'total_requests': 0,
            'total_tokens': 0,
            'total_cost': 0.0,
            'requests_by_model': {},
            'cost_by_model': {}
        }
        
        # 初始化過濾管理器
        self.filter_manager = FilterManager()
        
        # 初始化tokenizer
        self.tokenizer = self._init_tokenizer()
        
        # 語義分析配置
        self.semantic_config = {
            'model': 'gpt-3.5-turbo',  # 使用便宜的模型
            'max_tokens': 150,  # 限制輸出長度
            'temperature': 0.1,  # 低溫度確保一致性
            'max_input_length': 500,  # 限制輸入長度
            'cache_duration': 3600,  # 緩存1小時
            'batch_size': 5,  # 批量處理大小
        }
        
        # Token價格配置 (每1000 tokens的美元價格)
        self.token_prices = {
            'gpt-3.5-turbo': {'input': 0.0005, 'output': 0.0015},  # $0.0005/1K input, $0.0015/1K output
            'gpt-4-turbo': {'input': 0.01, 'output': 0.03},        # $0.01/1K input, $0.03/1K output
            'gpt-4': {'input': 0.03, 'output': 0.06},              # $0.03/1K input, $0.06/1K output
        }
        
        init_duration = time.time() - start_time
        logger.info(f"語義分析器初始化完成，耗時: {init_duration:.3f}秒")
        log_performance("語義分析器初始化", init_duration)
    
    def _init_tokenizer(self):
        """初始化tokenizer"""
        try:
            # 使用cl100k_base編碼器，適用於GPT-3.5和GPT-4
            tokenizer = tiktoken.get_encoding("cl100k_base")
            logger.info("Token計算器初始化成功")
            return tokenizer
        except Exception as e:
            logger.warning(f"無法初始化tokenizer: {e}")
            log_error("Token計算器初始化失敗", str(e))
            return None
    
    def _count_tokens(self, text: str) -> int:
        """計算文本的token數量"""
        if not self.tokenizer:
            # 如果tokenizer不可用，使用簡單的字符估算
            return len(text) // 4  # 粗略估算：1個token約等於4個字符
        
        try:
            return len(self.tokenizer.encode(text))
        except Exception as e:
            logger.warning(f"Token計算失敗: {e}")
            log_error("Token計算失敗", str(e))
            return len(text) // 4
    
    def _calculate_token_usage(self, messages: List[Dict[str, str]], response_text: str = "") -> Dict[str, Any]:
        """計算token使用量和成本"""
        try:
            # 計算輸入tokens
            input_text = ""
            for message in messages:
                input_text += message.get('content', '') + "\n"
            
            input_tokens = self._count_tokens(input_text)
            output_tokens = self._count_tokens(response_text) if response_text else 0
            total_tokens = input_tokens + output_tokens
            
            # 計算成本
            model = self.semantic_config['model']
            prices = self.token_prices.get(model, {'input': 0.0005, 'output': 0.0015})
            
            input_cost = (input_tokens / 1000) * prices['input']
            output_cost = (output_tokens / 1000) * prices['output']
            total_cost = input_cost + output_cost
            
            return {
                'input_tokens': input_tokens,
                'output_tokens': output_tokens,
                'total_tokens': total_tokens,
                'input_cost': input_cost,
                'output_cost': output_cost,
                'total_cost': total_cost,
                'model': model
            }
        except Exception as e:
            logger.error(f"Token使用量計算失敗: {e}")
            log_error("Token使用量計算失敗", str(e))
            return {
                'input_tokens': 0,
                'output_tokens': 0,
                'total_tokens': 0,
                'input_cost': 0.0,
                'output_cost': 0.0,
                'total_cost': 0.0,
                'model': self.semantic_config['model']
            }
    
    def _update_token_stats(self, token_usage: Dict[str, Any]):
        """更新token統計信息"""
        self._token_stats['total_requests'] += 1
        self._token_stats['total_tokens'] += token_usage['total_tokens']
        self._token_stats['total_cost'] += token_usage['total_cost']
        
        model = token_usage['model']
        if model not in self._token_stats['requests_by_model']:
            self._token_stats['requests_by_model'][model] = 0
            self._token_stats['cost_by_model'][model] = 0.0
        
        self._token_stats['requests_by_model'][model] += 1
        self._token_stats['cost_by_model'][model] += token_usage['total_cost']
    
    def _load_config(self, config_path: Optional[str] = None) -> configparser.ConfigParser:
        """載入配置"""
        config = configparser.ConfigParser()
        
        if config_path and Path(config_path).exists():
            config.read(config_path, encoding='utf-8')
        else:
            # 默認配置
            config['SEMANTIC_ANALYSIS'] = {
                'model': 'gpt-3.5-turbo',
                'max_tokens': '150',
                'temperature': '0.1',
                'max_input_length': '500',
                'cache_duration': '3600',
                'enabled': 'true'
            }
        
        return config
    
    def _init_ai_model(self):
        """初始化AI模型"""
        if self.ai_model is None:
            try:
                # 動態導入以避免循環依賴
                from pysrc.ai.core.ai_model import AIModel
                self.ai_model = AIModel()
                logger.info("AI模型初始化成功")
            except Exception as e:
                logger.error(f"AI模型初始化失敗: {e}")
                self.ai_model = None
    
    def _get_system_prompt(self) -> str:
        """獲取系統提示詞"""
        return """語義分析專家。分析文本並標記動作。

輸出JSON格式：
{
    "topics": "主題1,主題2",
    "entities": "實體1,實體2", 
    "sentiment": "positive/negative/neutral",
    "tag": "簡短標籤",
    "actions": "action1,action2"
}

動作枚舉：
meaningless(無意義), general_chat(一般對話), web_search(網路搜索), kb_search(知識庫), 
doc_search(文檔), news_search(新聞), data_analysis(資料分析), chart_gen(圖表), 
report_gen(報告), stock_analysis(股票), financial_analysis(財務), technical_analysis(技術), 
api_call(API), db_query(資料庫), system_config(系統), user_pref(偏好), session_mgmt(會話), 
feedback(反饋), perf_monitor(監控)

規則：
- 無意義輸入(你好/謝謝/嗯等)直接回復"meaningless"
- 動作按重要性排序
- 只返回JSON，無其他文字"""
    
    def _truncate_content(self, content: str, max_length: int = 500) -> str:
        """截斷內容到指定長度"""
        if len(content) <= max_length:
            return content
        
        # 嘗試在句子邊界截斷
        truncated = content[:max_length]
        last_period = truncated.rfind('。')
        last_exclamation = truncated.rfind('！')
        last_question = truncated.rfind('？')
        
        # 找到最後的句子結束標點
        last_sentence_end = max(last_period, last_exclamation, last_question)
        
        if last_sentence_end > max_length * 0.7:  # 如果句子結束在70%位置之後
            return truncated[:last_sentence_end + 1]
        else:
            return truncated + "..."
    
    def _check_cache(self, content: str, role: str) -> Optional[Dict[str, Any]]:
        """檢查緩存"""
        import hashlib
        content_hash = hashlib.md5(f"{content}_{role}".encode()).hexdigest()
        current_time = time.time()
        
        if content_hash in self._cache:
            cached_data = self._cache[content_hash]
            if current_time - cached_data['timestamp'] < self.semantic_config['cache_duration']:
                logger.info(f"使用語義分析緩存: {role}")
                return cached_data['result']
        
        return None
    
    def _save_cache(self, content: str, role: str, result: Dict[str, Any]):
        """保存到緩存"""
        import hashlib
        content_hash = hashlib.md5(f"{content}_{role}".encode()).hexdigest()
        current_time = time.time()
        
        self._cache[content_hash] = {
            'result': result,
            'timestamp': current_time
        }
        
        # 清理過期緩存
        expired_keys = [
            key for key, data in self._cache.items()
            if current_time - data['timestamp'] > self.semantic_config['cache_duration']
        ]
        for key in expired_keys:
            del self._cache[key]
    
    async def analyze_semantics(self, content: str, role: str = "user") -> Dict[str, Any]:
        """執行語義分析"""
        start_time = time.time()
        
        try:
            # 檢查是否為空內容
            if not content or not content.strip():
                result = self._get_default_result(role)
                duration = time.time() - start_time
                log_performance("語義分析(空內容)", duration, f"角色:{role}")
                return result
            
            # 檢查緩存
            cached_result = self._check_cache(content, role)
            if cached_result:
                cached_result['cached'] = True
                duration = time.time() - start_time
                log_performance("語義分析(緩存)", duration, f"角色:{role}")
                log_semantic_analysis(content, role, cached_result)
                return cached_result
            
            # 檢查是否為無謂輸入
            is_meaningless, filter_reason, filter_info = self.filter_manager.is_meaningless_input(content)
            if is_meaningless:
                if self.filter_manager.filter_config["semantic_filter"].get("log_filtered", True):
                    logger.info(f"過濾無謂輸入: {role} - {filter_reason} - '{content[:20]}...'")
                    log_filtered_input(content, role, filter_reason, filter_info)
                
                filtered_result = self.filter_manager.get_filtered_result(content, role, filter_reason, filter_info)
                
                # 如果配置了緩存過濾結果
                if self.filter_manager.filter_config["semantic_filter"].get("cache_filtered_results", True):
                    self._save_cache(content, role, filtered_result)
                
                duration = time.time() - start_time
                log_performance("語義分析(過濾)", duration, f"角色:{role} 原因:{filter_reason}")
                log_semantic_analysis(content, role, filtered_result)
                return filtered_result
            
            # 初始化AI模型
            self._init_ai_model()
            if not self.ai_model:
                logger.warning("AI模型不可用，返回默認結果")
                result = self._get_default_result(role)
                duration = time.time() - start_time
                log_performance("語義分析(AI模型不可用)", duration, f"角色:{role}")
                log_error("AI模型不可用", f"角色:{role}")
                return result
            
            # 截斷內容
            truncated_content = self._truncate_content(content, self.semantic_config['max_input_length'])
            
            # 構建消息
            messages = [
                {"role": "system", "content": self._get_system_prompt()},
                {"role": "user", "content": f"請分析以下{role}消息：\n{truncated_content}"}
            ]
            
            # 預先計算輸入tokens
            input_token_usage = self._calculate_token_usage(messages)
            
            # 調用AI模型
            logger.info(f"開始語義分析: {role} (長度: {len(truncated_content)}, 預估輸入tokens: {input_token_usage['input_tokens']})")
            
            ai_start_time = time.time()
            response = self.ai_model.create_chat_completion(
                messages=messages,
                provider_name="openai",
                model_id=self.semantic_config['model'],
                temperature=self.semantic_config['temperature'],
                max_tokens=self.semantic_config['max_tokens']
            )
            ai_duration = time.time() - ai_start_time
            
            # 解析響應
            if response and hasattr(response, 'choices') and response.choices:
                content_text = response.choices[0].message.content.strip()
                
                # 計算完整token使用量
                token_usage = self._calculate_token_usage(messages, content_text)
                self._update_token_stats(token_usage)
                
                result = self._parse_response(content_text, role, content)
                result['token_usage'] = token_usage
                
                # 保存緩存
                self._save_cache(content, role, result)
                
                total_duration = time.time() - start_time
                logger.info(f"語義分析完成: {role} - 標籤: {result.get('tag', 'N/A')} - Tokens: {token_usage['total_tokens']} (${token_usage['total_cost']:.6f})")
                
                # 記錄詳細日誌
                log_performance("語義分析(AI)", total_duration, f"角色:{role} AI耗時:{ai_duration:.3f}秒")
                log_semantic_analysis(content, role, result, token_usage)
                
                return result
            else:
                logger.warning("AI模型響應為空")
                result = self._get_default_result(role)
                duration = time.time() - start_time
                log_performance("語義分析(AI響應為空)", duration, f"角色:{role}")
                log_error("AI模型響應為空", f"角色:{role}")
                return result
                
        except Exception as e:
            error_msg = f"語義分析失敗: {str(e)}"
            logger.error(error_msg)
            log_error("語義分析失敗", str(e))
            
            result = self._get_default_result(role)
            duration = time.time() - start_time
            log_performance("語義分析(錯誤)", duration, f"角色:{role}")
            return result
    
    def _parse_response(self, content_text: str, role: str, original_content: str = "") -> Dict[str, Any]:
        """解析AI響應"""
        try:
            # 檢查是否為meaningless響應
            if content_text.strip().lower() == "meaningless":
                logger.info(f"AI識別為無意義輸入: {role}")
                log_ai_meaningless(original_content, role)
                return {
                    "topics": ["general"],
                    "entities": [],
                    "sentiment": "neutral",
                    "tag": "無意義",
                    "tags": ["general", "neutral", "無意義", f"{role}消息"],
                    "method": "ai_meaningless",
                    "actions": ["meaningless"],
                    "cached": False
                }
            
            # 提取JSON部分
            json_start = content_text.find('{')
            json_end = content_text.rfind('}') + 1
            
            if json_start >= 0 and json_end > json_start:
                json_text = content_text[json_start:json_end]
                result = json.loads(json_text)
                
                # 確保所有必要字段存在
                result.setdefault("topics", "general")
                result.setdefault("entities", "")
                result.setdefault("sentiment", "neutral")
                result.setdefault("tag", "一般對話")
                result.setdefault("actions", "general_chat")
                
                # 轉換為列表格式
                topics_list = [t.strip() for t in result["topics"].split(",") if t.strip()]
                entities_list = [e.strip() for e in result["entities"].split(",") if e.strip()]
                actions_list = [a.strip() for a in result["actions"].split(",") if a.strip()]
                
                # 驗證動作枚舉
                valid_actions = self._validate_actions(actions_list)
                
                # 生成標籤列表
                tags = []
                if topics_list:
                    tags.extend(topics_list)
                if entities_list:
                    tags.extend(entities_list)
                tags.append(result["sentiment"])
                tags.append(result["tag"])
                tags.append(f"{role}消息")
                
                return {
                    "topics": topics_list,
                    "entities": entities_list,
                    "sentiment": result["sentiment"],
                    "tag": result["tag"],
                    "tags": tags,
                    "actions": valid_actions,
                    "method": "ai",
                    "cached": False
                }
            else:
                logger.warning("無法找到有效的JSON響應")
                return self._get_default_result(role)
                
        except json.JSONDecodeError as e:
            logger.error(f"JSON解析失敗: {e}")
            logger.error(f"原始響應: {content_text}")
            return self._get_default_result(role)
    
    def _validate_actions(self, actions_list: List[str]) -> List[str]:
        """驗證動作枚舉的有效性"""
        valid_action_mapping = {
            'meaningless': 'meaningless',
            'general_chat': 'general_chat',
            'web_search': 'web_search',
            'kb_search': 'knowledge_base_search',
            'doc_search': 'internal_doc_search',
            'news_search': 'news_search',
            'data_analysis': 'data_analysis',
            'chart_gen': 'chart_generation',
            'report_gen': 'report_generation',
            'stock_analysis': 'stock_analysis',
            'financial_analysis': 'financial_analysis',
            'technical_analysis': 'technical_analysis',
            'api_call': 'api_call',
            'db_query': 'database_query',
            'system_config': 'system_config',
            'user_pref': 'user_preference',
            'session_mgmt': 'session_management',
            'feedback': 'feedback_collection',
            'perf_monitor': 'performance_monitoring'
        }
        
        validated_actions = []
        for action in actions_list:
            action_lower = action.lower().strip()
            if action_lower in valid_action_mapping:
                validated_actions.append(valid_action_mapping[action_lower])
            else:
                logger.warning(f"無效的動作枚舉: {action}")
        
        # 如果沒有有效動作，返回默認動作
        if not validated_actions:
            validated_actions = ['general_chat']
        
        return validated_actions
    
    def _get_default_result(self, role: str) -> Dict[str, Any]:
        """獲取默認結果"""
        return {
            "topics": ["general"],
            "entities": [],
            "sentiment": "neutral",
            "tag": "一般對話",
            "tags": ["general", "neutral", f"{role}消息"],
            "actions": ["general_chat"],
            "method": "default",
            "cached": False
        }
    
    async def batch_analyze(self, contents: List[Dict[str, str]]) -> List[Dict[str, Any]]:
        """批量分析"""
        results = []
        
        for content_data in contents:
            content = content_data.get('content', '')
            role = content_data.get('role', 'user')
            
            result = await self.analyze_semantics(content, role)
            results.append({
                'content': content,
                'role': role,
                'analysis': result
            })
        
        return results
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """獲取緩存統計"""
        return {
            'cache_size': len(self._cache),
            'cache_keys': list(self._cache.keys())[:10]  # 只顯示前10個
        }
    
    def clear_cache(self):
        """清理緩存"""
        self._cache.clear()
        logger.info("語義分析緩存已清理")
    
    def get_token_stats(self) -> Dict[str, Any]:
        """獲取token統計信息"""
        stats = {
            'total_requests': self._token_stats['total_requests'],
            'total_tokens': self._token_stats['total_tokens'],
            'total_cost': self._token_stats['total_cost'],
            'average_tokens_per_request': self._token_stats['total_tokens'] / max(self._token_stats['total_requests'], 1),
            'average_cost_per_request': self._token_stats['total_cost'] / max(self._token_stats['total_requests'], 1),
            'requests_by_model': self._token_stats['requests_by_model'],
            'cost_by_model': self._token_stats['cost_by_model']
        }
        
        # 記錄統計信息
        log_token_stats(stats)
        
        return stats
    
    def reset_token_stats(self):
        """重置token統計"""
        self._token_stats = {
            'total_requests': 0,
            'total_tokens': 0,
            'total_cost': 0.0,
            'requests_by_model': {},
            'cost_by_model': {}
        }
        logger.info("Token統計已重置")
        log_performance("重置Token統計", 0.0)


# 測試函數
async def test_semantic_analyzer():
    """測試語義分析器"""
    analyzer = SemanticAnalyzer()
    
    # 測試用例
    test_cases = [
        {
            'content': '請幫我分析一下股票投資的風險和收益',
            'role': 'user'
        },
        {
            'content': 'Python的機器學習庫有哪些推薦的？',
            'role': 'user'
        },
        {
            'content': '這個系統運行得很好，謝謝你的幫助！',
            'role': 'user'
        },
        {
            'content': '根據您的問題，我建議使用scikit-learn進行機器學習開發。',
            'role': 'ai'
        }
    ]
    
    print("=== 語義分析測試 ===")
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n測試 {i}:")
        print(f"內容: {test_case['content']}")
        print(f"角色: {test_case['role']}")
        
        result = await analyzer.analyze_semantics(
            test_case['content'], 
            test_case['role']
        )
        
        print(f"分析結果:")
        print(f"  主題: {result.get('topics', [])}")
        print(f"  實體: {result.get('entities', [])}")
        print(f"  情感: {result.get('sentiment', 'N/A')}")
        print(f"  標籤: {result.get('tag', 'N/A')}")
        print(f"  方法: {result.get('method', 'N/A')}")
    
    # 測試緩存
    print(f"\n緩存統計: {analyzer.get_cache_stats()}")


if __name__ == "__main__":
    import asyncio
    asyncio.run(test_semantic_analyzer()) 