import os
from pathlib import Path
from datetime import datetime
from typing import Dict, Any

class RLConfigHandler:
    def __init__(self, config_path: str = None):
        if config_path is None:
            # 使用默認配置文件路徑
            base_dir = Path(__file__).parent.parent
            self.config_path = str(base_dir / "data" / "RL_EnvConfig.json")
        else:
            self.config_path = config_path
        self._ensure_config_exists()

    def _ensure_config_exists(self) -> None:
        """確保配置文件存在，如果不存在則創建基礎版本配置"""
        config_dir = os.path.dirname(self.config_path)
        if not os.path.exists(config_dir):
            os.makedirs(config_dir)
        
        if not os.path.exists(self.config_path):
            default_config = {
                "configs": [
                    {
                        "version": "v0.0.1",
                        "name": "基礎版本",
                        "description": "基於 modelEnv.py 的基礎配置",
                        "created_at": datetime.now().strftime("%Y-%m-%d"),
                        "task": "",
                        "active": True,
                        "parameters": {
                            "data_settings": {
                                "data_frequency": "daily",
                                "backtest_ratio": 0.2,
                                "training_days": 1000,
                                "portfolio": {
                                    "stocks": [
                                        {
                                            "symbol": "2330.TW",
                                            "weight": 100
                                        }
                                    ]
                                }
                            },
                            "initial_capital": {
                                "initial_cash": 1000000,
                                "commission_rate": 0.001425,
                                "slippage": 0.0001,
                                "min_trade_unit": 1000,
                                "max_position_ratio": 0.5,
                                "stop_settings": {
                                    "stop_loss": {
                                        "enabled": True,
                                        "threshold": 0.05
                                    },
                                    "take_profit": {
                                        "enabled": True,
                                        "threshold": 0.30
                                    },
                                    "trailing_stop": {
                                        "enabled": False,
                                        "threshold": 0.03
                                    }
                                }
                            },
                            "action_space": {
                                "action_type": "discrete",
                                "action_levels": 5
                            },
                            "reward_settings": {
                                "reward_type": "risk_adjusted",
                                "risk_adjustment": 0.001,
                                "trade_penalty": 0.001,
                                "max_drawdown_penalty": 0.03
                            },
                            "training_parameters": {
                                "algorithm": "DQN",
                                "episodes": 1000,
                                "learning_rate": 0.0003,
                                "discount_factor": 0.99,
                                "batch_size": 64,
                                "memory_size": 100000,
                                "target_update": 1000,
                                "exploration_rate": 1.0,
                                "min_exploration_rate": 0.1
                            }
                        }
                    }
                ],
                "schema_version": "1.0.0",
                "last_updated": datetime.now().strftime("%Y-%m-%d"),
                "config_history": []
            }
            self._write_config(default_config)

    def create_config(self, name: str, description: str, base_version: str = "v0.0.1") -> Dict[str, Any]:
        """創建新的配置版本
        
        Args:
            name: 新配置的名稱
            description: 新配置的描述
            base_version: 基礎版本號，默認使用 v0.0.1
            
        Returns:
            新創建的配置詳情
        """
        config = self._read_config()
        
        # 查找基礎版本配置
        base_config = None
        for c in config["configs"]:
            if c["version"] == base_version:
                base_config = c.copy()
                break
                
        if base_config is None:
            raise ValueError(f"未找到基礎版本 {base_version} 的配置")
        
        # 生成新版本號
        new_version = self._generate_new_version(base_version)
        
        # 創建新配置
        new_config = {
            "version": new_version,
            "name": name,
            "description": description,
            "created_at": datetime.now().strftime("%Y-%m-%d"),
            "active": True,
            "parameters": {
                **base_config["parameters"],
                "data_settings": {
                    **base_config["parameters"]["data_settings"],
                    "portfolio": {
                        "stocks": [
                            {
                                "symbol": "2330.TW",
                                "weight": 100
                            }
                        ]
                    }
                }
            }
        }
        
        # 添加新配置
        config["configs"].append(new_config)
        config["last_updated"] = datetime.now().strftime("%Y-%m-%d")
        self._write_config(config)
        
        return new_config

    def duplicate_config(self, version: str) -> Dict[str, Any]:
        """複製指定版本的配置
        
        Args:
            version: 要複製的配置版本號
            
        Returns:
            新創建的配置詳情
            
        Raises:
            ValueError: 如果源版本不存在
        """
        # 獲取源配置
        source_config = self.get_config_detail(version)
        if source_config is None:
            raise ValueError(f"未找到版本 {version} 的配置")
            
        # 創建新配置
        new_name = f"{source_config['name']} (複製)"
        new_description = f"從 {version} 複製的配置"
        
        config = self._read_config()
        
        # 生成新版本號
        new_version = self._generate_new_version(version)
        
        # 創建新配置，完整複製所有參數
        new_config = {
            "version": new_version,
            "name": new_name,
            "description": new_description,
            "created_at": datetime.now().strftime("%Y-%m-%d"),
            "active": True,
            "task": source_config.get('task', ''),
            "parameters": source_config['parameters']
        }
        
        # 添加新配置
        config["configs"].append(new_config)
        config["last_updated"] = datetime.now().strftime("%Y-%m-%d")
        self._write_config(config)
        
        return new_config

    def update_config(self, version: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        """更新指定版本的配置
        
        Args:
            version: 配置版本號
            updates: 要更新的配置項
            
        Returns:
            更新後的配置詳情
        """
        config = self._read_config()
        
        # 确保 config_history 字段存在
        if "config_history" not in config:
            config["config_history"] = []
        
        # 查找並更新指定版本的配置
        for i, c in enumerate(config["configs"]):
            if c["version"] == version:
                # 記錄更新歷史
                history_entry = {
                    "version": version,
                    "updated_at": datetime.now().strftime("%Y-%m-%d"),
                    "changes": updates
                }
                
                # 檢查是否有相同版本的最新更新
                if config["config_history"]:
                    latest_history = config["config_history"][-1]
                    if latest_history["version"] == version:
                        # 更新最新的歷史記錄
                        config["config_history"][-1] = history_entry
                    else:
                        # 添加新的歷史記錄
                        config["config_history"].append(history_entry)
                else:
                    # 如果沒有歷史記錄，直接添加
                    config["config_history"].append(history_entry)
                
                # 更新配置
                def deep_update(d: Dict[str, Any], u: Dict[str, Any]) -> Dict[str, Any]:
                    for k, v in u.items():
                        if isinstance(v, dict):
                            if k not in d:
                                d[k] = {}
                            d[k] = deep_update(d[k], v)
                        else:
                            d[k] = v
                    return d
                
                # 特別處理投資組合的更新
                if "parameters" in updates:
                    if "data_settings" in updates["parameters"]:
                        data_settings = updates["parameters"]["data_settings"]
                        if "portfolio" in data_settings:
                            # 驗證權重總和
                            stocks = data_settings["portfolio"]["stocks"]
                            total_weight = sum(stock["weight"] for stock in stocks)
                            if abs(total_weight - 100) > 0.01:
                                raise ValueError(f"投資組合權重總和必須為100%，當前為{total_weight}%")
                
                # 保持原有配置的結構，只更新提供的字段
                updated_config = c.copy()
                updated_config = deep_update(updated_config, updates)
                
                config["configs"][i] = updated_config
                config["last_updated"] = datetime.now().strftime("%Y-%m-%d")
                self._write_config(config)
                
                print(f"Updated config: {updated_config}")  # 添加日誌
                return updated_config
                
        raise ValueError(f"未找到版本 {version} 的配置")

    # ... 其他方法保持不變 ... 