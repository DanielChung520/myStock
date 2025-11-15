import json
import os
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime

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
                                "portfolio": {
                                    "symbols": ["2330.TW"],
                                    "weights": [
                                        {
                                            "symbol": "2330.TW",
                                            "weight": 100
                                        }
                                    ]
                                },
                                "data_frequency": "daily",
                                "backtest_ratio": 0.2,
                                "training_days": 1000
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

    def _read_config(self) -> Dict[str, Any]:
        """讀取配置文件"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            raise Exception(f"讀取配置文件失敗: {str(e)}")

    def _write_config(self, config: Dict[str, Any]) -> None:
        """寫入配置文件"""
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
        except Exception as e:
            raise Exception(f"寫入配置文件失敗: {str(e)}")

    def _generate_new_version(self, base_version: str) -> str:
        """生成新的版本號"""
        # 從 base_version (例如 "v1.0.0") 解析版本號
        parts = base_version.lstrip('v').split('.')
        major, minor, patch = map(int, parts)
        # 增加次版本號
        return f"v{major}.{minor}.{patch + 1}"

    def get_config_list(self) -> List[Dict[str, Any]]:
        """獲取除基礎版本外的所有配置版本列表"""
        config = self._read_config()
        # 過濾掉基礎版本 (v0.0.1)，只返回其他版本
        return [
            {
                "version": c["version"],
                "name": c["name"],
                "description": c["description"],
                "created_at": c["created_at"],
                "active": c["active"]
            }
            for c in config["configs"]
            if c["version"] != "v0.0.1"
        ]

    def get_config_detail(self, version: str) -> Optional[Dict[str, Any]]:
        """獲取指定版本的配置詳情
        
        Args:
            version: 配置版本號
            
        Returns:
            配置詳情，如果版本不存在則返回 None
        """
        config = self._read_config()
        for c in config["configs"]:
            if c["version"] == version:
                return c
        return None

    def update_config(self, version: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        """更新指定版本的配置
        
        Args:
            version: 配置版本號
            updates: 要更新的配置項
            
        Returns:
            更新後的配置詳情
        """
        config = self._read_config()
        
        # 查找並更新指定版本的配置
        for i, c in enumerate(config["configs"]):
            if c["version"] == version:
                # 如果更新中包含 active 且設置為 true，則將其他版本設置為 false
                if "active" in updates and updates["active"] is True:
                    for other_config in config["configs"]:
                        if other_config["version"] != version:
                            other_config["active"] = False
                
                # 更新配置
                def deep_update(d: Dict[str, Any], u: Dict[str, Any]) -> Dict[str, Any]:
                    for k, v in u.items():
                        if isinstance(v, dict):
                            d[k] = deep_update(d.get(k, {}), v)
                        else:
                            d[k] = v
                    return d
                
                config["configs"][i] = deep_update(c, updates)
                config["last_updated"] = datetime.now().strftime("%Y-%m-%d")
                self._write_config(config)
                return config["configs"][i]
                
        raise ValueError(f"未找到版本 {version} 的配置")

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
            "parameters": base_config["parameters"].copy()
        }
        
        # 添加新配置
        config["configs"].append(new_config)
        config["last_updated"] = datetime.now().strftime("%Y-%m-%d")
        self._write_config(config)
        
        return new_config

    def get_active_config(self) -> Optional[Dict[str, Any]]:
        """獲取當前激活的配置"""
        config = self._read_config()
        for c in config["configs"]:
            if c.get("active", False):
                return c
        return None

    def set_active_config(self, version: str) -> Dict[str, Any]:
        """設置指定版本為激活狀態
        
        Args:
            version: 要激活的配置版本號
            
        Returns:
            激活的配置詳情
        """
        config = self._read_config()
        
        # 先將所有配置設為非激活
        for c in config["configs"]:
            c["active"] = False
            
        # 設置指定版本為激活狀態
        activated_config = None
        for c in config["configs"]:
            if c["version"] == version:
                c["active"] = True
                activated_config = c
                break
                
        if activated_config is None:
            raise ValueError(f"未找到版本 {version} 的配置")
            
        self._write_config(config)
        return activated_config

    def delete_config(self, version: str) -> None:
        """刪除指定版本的配置
        
        Args:
            version: 要刪除的配置版本號
            
        Raises:
            ValueError: 如果版本不存在或是基礎版本
        """
        if version == "v0.0.1":
            raise ValueError("不能刪除基礎版本配置")
            
        config = self._read_config()
        original_length = len(config["configs"])
        
        # 過濾掉要刪除的版本
        config["configs"] = [c for c in config["configs"] if c["version"] != version]
        
        if len(config["configs"]) == original_length:
            raise ValueError(f"未找到版本 {version} 的配置")
            
        config["last_updated"] = datetime.now().strftime("%Y-%m-%d")
        self._write_config(config)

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
        
        return self.create_config(
            name=new_name,
            description=new_description,
            base_version=version
        )

    def set_config_active(self, version: str, active: bool = True) -> None:
        """設置指定版本配置的激活狀態
        
        Args:
            version: 配置版本號
            active: 是否激活，默認為 True
        """
        config = self._read_config()
        
        # 先將所有配置設為非激活
        for c in config["configs"]:
            c["active"] = False
            
        # 設置指定版本為激活狀態
        version_found = False
        for c in config["configs"]:
            if c["version"] == version:
                c["active"] = active
                version_found = True
                break
                
        if not version_found:
            raise ValueError(f"未找到版本 {version} 的配置")
            
        config["last_updated"] = datetime.now().strftime("%Y-%m-%d")
        self._write_config(config)
        
    def get_all_configs(self) -> List[Dict[str, Any]]:
        """獲取所有配置版本的基本信息
        
        Returns:
            配置列表，每個配置包含 version、name、description、active 等基本信息
        """
        config = self._read_config()
        return [{
            "version": c["version"],
            "name": c["name"],
            "description": c["description"],
            "created_at": c["created_at"],
            "active": c.get("active", False)
        } for c in config["configs"]]
