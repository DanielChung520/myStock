"""
過濾管理器
管理無意義輸入過濾規則
"""

import json
import logging
import re
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path

logger = logging.getLogger(__name__)

class FilterManager:
    """過濾規則管理器"""
    
    def __init__(self, config_path: Optional[str] = None):
        """初始化過濾管理器"""
        self.config_path = config_path or Path(__file__).parent / "filter_rules.json"
        self.filter_config = self._load_filter_config()
        self.compiled_patterns = {}
        self._compile_patterns()
        
        logger.info("過濾規則管理器初始化完成")
    
    def _load_filter_config(self) -> Dict[str, Any]:
        """載入過濾配置"""
        try:
            if self.config_path.exists():
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                logger.info(f"載入過濾配置: {self.config_path}")
                return config
            else:
                logger.warning(f"過濾配置文件不存在: {self.config_path}")
                return self._get_default_config()
        except Exception as e:
            logger.error(f"載入過濾配置失敗: {e}")
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """獲取默認配置"""
        return {
            "semantic_filter": {
                "enabled": True,
                "log_filtered": True,
                "cache_filtered_results": True,
                "patterns": {
                    "greetings": {
                        "enabled": True,
                        "patterns": ["^(你好|早上好|晚上好)$"],
                        "tag": "問候",
                        "sentiment": "neutral"
                    }
                }
            }
        }
    
    def _compile_patterns(self):
        """編譯正則表達式"""
        if not self.filter_config.get("semantic_filter", {}).get("enabled", False):
            return
        
        patterns = self.filter_config["semantic_filter"]["patterns"]
        for category, config in patterns.items():
            if config.get("enabled", True):
                self.compiled_patterns[category] = []
                for pattern in config.get("patterns", []):
                    try:
                        compiled = re.compile(pattern, re.IGNORECASE)
                        self.compiled_patterns[category].append(compiled)
                    except re.error as e:
                        logger.error(f"正則表達式編譯失敗: {pattern} - {e}")
    
    def is_meaningless_input(self, content: str) -> Tuple[bool, str, Dict[str, Any]]:
        """檢查是否為無謂輸入"""
        if not self.filter_config.get("semantic_filter", {}).get("enabled", False):
            return False, "", {}
        
        if not content or not content.strip():
            return True, "empty", {"tag": "空內容", "sentiment": "neutral"}
        
        content_clean = content.strip()
        
        # 檢查正則表達式模式
        for category, patterns in self.compiled_patterns.items():
            for pattern in patterns:
                if pattern.match(content_clean):
                    config = self.filter_config["semantic_filter"]["patterns"][category]
                    return True, category, {
                        "tag": config.get("tag", category),
                        "sentiment": config.get("sentiment", "neutral"),
                        "description": config.get("description", "")
                    }
        
        # 檢查自定義規則
        custom_checks = self.filter_config["semantic_filter"].get("custom_checks", {})
        
        # 檢查純符號
        if custom_checks.get("symbols_only", {}).get("enabled", False):
            if content_clean.isdigit() or all(not c.isalnum() for c in content_clean):
                return True, "symbols_only", {
                    "tag": "符號",
                    "sentiment": "neutral",
                    "description": "純數字或符號"
                }
        
        # 檢查重複字符
        if custom_checks.get("repeated_chars", {}).get("enabled", False):
            min_unique = custom_checks["repeated_chars"].get("min_unique_chars", 3)
            min_length = custom_checks["repeated_chars"].get("min_length", 4)
            
            if len(set(content_clean)) <= min_unique and len(content_clean) >= min_length:
                return True, "repeated_chars", {
                    "tag": "重複字符",
                    "sentiment": "neutral",
                    "description": "重複字符序列"
                }
        
        return False, "", {}
    
    def get_filtered_result(self, content: str, role: str, filter_reason: str, filter_info: Dict[str, Any]) -> Dict[str, Any]:
        """獲取過濾後的結果"""
        return {
            "topics": ["general"],
            "entities": [],
            "sentiment": filter_info.get("sentiment", "neutral"),
            "tag": filter_info.get("tag", "過濾內容"),
            "tags": [
                "general", 
                filter_info.get("sentiment", "neutral"), 
                filter_info.get("tag", "過濾內容"), 
                f"{role}消息", 
                "filtered"
            ],
            "method": "filtered",
            "cached": False,
            "filter_reason": filter_reason,
            "filter_description": filter_info.get("description", "")
        }
    
    def update_filter_config(self, new_config: Dict[str, Any]):
        """更新過濾配置"""
        try:
            self.filter_config = new_config
            self._compile_patterns()
            
            # 保存到文件
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(new_config, f, ensure_ascii=False, indent=2)
            
            logger.info("過濾配置更新成功")
            return True
        except Exception as e:
            logger.error(f"更新過濾配置失敗: {e}")
            return False
    
    def get_filter_stats(self) -> Dict[str, Any]:
        """獲取過濾統計信息"""
        if not self.filter_config.get("semantic_filter", {}).get("enabled", False):
            return {"enabled": False}
        
        patterns = self.filter_config["semantic_filter"]["patterns"]
        stats = {
            "enabled": True,
            "total_categories": len(patterns),
            "enabled_categories": sum(1 for p in patterns.values() if p.get("enabled", True)),
            "categories": {}
        }
        
        for category, config in patterns.items():
            stats["categories"][category] = {
                "enabled": config.get("enabled", True),
                "pattern_count": len(config.get("patterns", [])),
                "description": config.get("description", "")
            }
        
        return stats
    
    def test_filter(self, test_content: str) -> Dict[str, Any]:
        """測試過濾規則"""
        is_filtered, reason, info = self.is_meaningless_input(test_content)
        return {
            "content": test_content,
            "is_filtered": is_filtered,
            "filter_reason": reason,
            "filter_info": info,
            "result": self.get_filtered_result(test_content, "test", reason, info) if is_filtered else None
        } 