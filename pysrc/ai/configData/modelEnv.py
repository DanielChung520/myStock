# 強化學習模型環境配置
model_config = {
    # 數據設置
    "data_settings": {
        # 股票選擇設置
        "stock_selection": {
            "mode": "single",  # 選擇模式：single(單一股票) 或 multiple(多股票)
            "stock_symbol": "2468.TW",  # 股票代碼
            "industry_code": ""  # 產業代碼，用於多股票模式
        },
        "data_frequency": "daily",  # 數據頻率：daily(日線) 或 minute(分鐘線)
        "backtest_ratio": 0.2,  # 回測數據比例（20%）
        "training_days": 1000  # 訓練數據總天數
    },

    # 初始資金設置
    "initial_capital": {
        "initial_cash": 1000000,  # 初始資金金額
        "commission_rate": 0.0014249999999999998,  # 交易手續費率（千分之1.425）
        "slippage": 0.0001,  # 滑點率
        "min_trade_unit": 1000,  # 最小交易單位
        "max_position_ratio": 0.5,  # 最大持倉比例
        # 停損停利設置
        "stop_settings": {
            "stop_loss": {
                "enabled": True,  # 是否啟用停損
                "threshold": 0.1  # 停損閾值（5%）
            },
            "take_profit": {
                "enabled": True,  # 是否啟用停利
                "threshold": 0.30  # 停利閾值（10%）
            },
            "trailing_stop": {
                "enabled": False,  # 是否啟用追蹤止損
                "threshold": 0.03  # 追蹤止損閾值（3%）
            }
        },
        # 融資融券設置
        "margin_trading": {
            "enabled": False,  # 是否啟用融資融券
            "margin_rate": 0.6,  # 融資保證金率
            "margin_interest_rate": 0.0008,  # 融資利率
            # 融券設置
            "short_selling": {
                "enabled": False,  # 是否啟用融券
                "short_interest_rate": 0.0008,  # 融券利率
                "short_margin_rate": 0.9  # 融券保證金率
            }
        }
    },

    # 動作空間設置
    "action_space": {
        "action_type": "discrete",  # 動作類型：discrete(離散) 或 continuous(連續)
        "action_levels": 5  # 動作等級數量：買入(1)、持有(0)、賣出(-1)
    },

    # 獎勵設置
    "reward_settings": {
        "reward_type": "risk_adjusted",  # 獎勵類型：simple(簡單) 或 risk_adjusted(風險調整)
        "risk_adjustment": 0.001,  # 風險調整係數
        "trade_penalty": 0.001,  # 交易懲罰係數
        "max_drawdown_penalty": 0.03  # 最大回撤懲罰係數
    },

    # 訓練參數設置
    "training_parameters": {
        "algorithm": "DQN",  # 使用的算法：DQN, DDPG, PPO等
        "episodes": 1000,  # 訓練回合數
        "learning_rate": 0.0003,  # 學習率
        "discount_factor": 0.99,  # 折扣因子
        "batch_size": 64,  # 批次大小
        "memory_size": 100000,  # 記憶體大小
        "target_update": 1000,  # 目標網絡更新頻率
        "exploration_rate": 1,  # 初始探索率
        "min_exploration_rate": 0.1  # 最小探索率
    }
}

class ModelConfigManager:
    @staticmethod
    def get_config():
        """獲取當前配置"""
        return model_config

    @staticmethod
    def update_config(updates):
        """更新配置
        
        Args:
            updates (dict): 要更新的配置項
            
        Returns:
            dict: 更新後的完整配置
        """
        def deep_update(d, u):
            for k, v in u.items():
                if isinstance(v, dict):
                    d[k] = deep_update(d.get(k, {}), v)
                else:
                    d[k] = v
            return d
        
        try:
            # 更新全局配置
            global model_config
            model_config = deep_update(model_config, updates)
            
            # 更新文件內容
            import inspect
            import re
            
            # 獲取當前文件路徑
            current_file = inspect.getfile(ModelConfigManager)
            
            with open(current_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 使用正則表達式找到 model_config 的定義部分
            pattern = r'model_config = \{[\s\S]*?\n\}'
            
            # 生成新的配置字符串，保持格式和註釋
            new_config_str = 'model_config = {\n'
            new_config_str += '    # 數據設置\n'
            new_config_str += '    "data_settings": {\n'
            new_config_str += '        # 股票選擇設置\n'
            new_config_str += f'        "stock_selection": {{\n'
            new_config_str += f'            "mode": "{model_config["data_settings"]["stock_selection"]["mode"]}",  # 選擇模式：single(單一股票) 或 multiple(多股票)\n'
            new_config_str += f'            "stock_symbol": "{model_config["data_settings"]["stock_selection"]["stock_symbol"]}",  # 股票代碼\n'
            new_config_str += f'            "industry_code": "{model_config["data_settings"]["stock_selection"]["industry_code"]}"  # 產業代碼，用於多股票模式\n'
            new_config_str += '        },\n'
            new_config_str += f'        "data_frequency": "{model_config["data_settings"]["data_frequency"]}",  # 數據頻率：daily(日線) 或 minute(分鐘線)\n'
            new_config_str += f'        "backtest_ratio": {model_config["data_settings"]["backtest_ratio"]},  # 回測數據比例（20%）\n'
            new_config_str += f'        "training_days": {model_config["data_settings"]["training_days"]}  # 訓練數據總天數\n'
            new_config_str += '    },\n\n'
            
            new_config_str += '    # 初始資金設置\n'
            new_config_str += '    "initial_capital": {\n'
            new_config_str += f'        "initial_cash": {model_config["initial_capital"]["initial_cash"]},  # 初始資金金額\n'
            new_config_str += f'        "commission_rate": {model_config["initial_capital"]["commission_rate"]},  # 交易手續費率（千分之1.425）\n'
            new_config_str += f'        "slippage": {model_config["initial_capital"]["slippage"]},  # 滑點率\n'
            new_config_str += f'        "min_trade_unit": {model_config["initial_capital"]["min_trade_unit"]},  # 最小交易單位\n'
            new_config_str += f'        "max_position_ratio": {model_config["initial_capital"]["max_position_ratio"]},  # 最大持倉比例\n'
            new_config_str += '        # 停損停利設置\n'
            new_config_str += '        "stop_settings": {\n'
            new_config_str += f'            "stop_loss": {{\n'
            new_config_str += f'                "enabled": {str(model_config["initial_capital"]["stop_settings"]["stop_loss"]["enabled"])},  # 是否啟用停損\n'
            new_config_str += f'                "threshold": {model_config["initial_capital"]["stop_settings"]["stop_loss"]["threshold"]}  # 停損閾值（5%）\n'
            new_config_str += '            },\n'
            new_config_str += f'            "take_profit": {{\n'
            new_config_str += f'                "enabled": {str(model_config["initial_capital"]["stop_settings"]["take_profit"]["enabled"])},  # 是否啟用停利\n'
            new_config_str += f'                "threshold": {model_config["initial_capital"]["stop_settings"]["take_profit"]["threshold"]}  # 停利閾值（10%）\n'
            new_config_str += '            },\n'
            new_config_str += f'            "trailing_stop": {{\n'
            new_config_str += f'                "enabled": {str(model_config["initial_capital"]["stop_settings"]["trailing_stop"]["enabled"])},  # 是否啟用追蹤止損\n'
            new_config_str += f'                "threshold": {model_config["initial_capital"]["stop_settings"]["trailing_stop"]["threshold"]}  # 追蹤止損閾值（3%）\n'
            new_config_str += '            }}\n'
            new_config_str += '        },\n'
            new_config_str += '        # 融資融券設置\n'
            new_config_str += '        "margin_trading": {\n'
            new_config_str += f'            "enabled": {str(model_config["initial_capital"]["margin_trading"]["enabled"])},  # 是否啟用融資融券\n'
            new_config_str += f'            "margin_rate": {model_config["initial_capital"]["margin_trading"]["margin_rate"]},  # 融資保證金率\n'
            new_config_str += f'            "margin_interest_rate": {model_config["initial_capital"]["margin_trading"]["margin_interest_rate"]},  # 融資利率\n'
            new_config_str += '            # 融券設置\n'
            new_config_str += '            "short_selling": {\n'
            new_config_str += f'                "enabled": {str(model_config["initial_capital"]["margin_trading"]["short_selling"]["enabled"])},  # 是否啟用融券\n'
            new_config_str += f'                "short_interest_rate": {model_config["initial_capital"]["margin_trading"]["short_selling"]["short_interest_rate"]},  # 融券利率\n'
            new_config_str += f'                "short_margin_rate": {model_config["initial_capital"]["margin_trading"]["short_selling"]["short_margin_rate"]}  # 融券保證金率\n'
            new_config_str += '            }\n'
            new_config_str += '        }\n'
            new_config_str += '    },\n\n'
            
            new_config_str += '    # 動作空間設置\n'
            new_config_str += '    "action_space": {\n'
            new_config_str += f'        "action_type": "{model_config["action_space"]["action_type"]}",  # 動作類型：discrete(離散) 或 continuous(連續)\n'
            new_config_str += f'        "action_levels": {model_config["action_space"]["action_levels"]}  # 動作等級數量：買入(1)、持有(0)、賣出(-1)\n'
            new_config_str += '    },\n\n'
            
            new_config_str += '    # 獎勵設置\n'
            new_config_str += '    "reward_settings": {\n'
            new_config_str += f'        "reward_type": "{model_config["reward_settings"]["reward_type"]}",  # 獎勵類型：simple(簡單) 或 risk_adjusted(風險調整)\n'
            new_config_str += f'        "risk_adjustment": {model_config["reward_settings"]["risk_adjustment"]},  # 風險調整係數\n'
            new_config_str += f'        "trade_penalty": {model_config["reward_settings"]["trade_penalty"]},  # 交易懲罰係數\n'
            new_config_str += f'        "max_drawdown_penalty": {model_config["reward_settings"]["max_drawdown_penalty"]}  # 最大回撤懲罰係數\n'
            new_config_str += '    },\n\n'
            
            new_config_str += '    # 訓練參數設置\n'
            new_config_str += '    "training_parameters": {\n'
            new_config_str += f'        "algorithm": "{model_config["training_parameters"]["algorithm"]}",  # 使用的算法：DQN, DDPG, PPO等\n'
            new_config_str += f'        "episodes": {model_config["training_parameters"]["episodes"]},  # 訓練回合數\n'
            new_config_str += f'        "learning_rate": {model_config["training_parameters"]["learning_rate"]},  # 學習率\n'
            new_config_str += f'        "discount_factor": {model_config["training_parameters"]["discount_factor"]},  # 折扣因子\n'
            new_config_str += f'        "batch_size": {model_config["training_parameters"]["batch_size"]},  # 批次大小\n'
            new_config_str += f'        "memory_size": {model_config["training_parameters"]["memory_size"]},  # 記憶體大小\n'
            new_config_str += f'        "target_update": {model_config["training_parameters"]["target_update"]},  # 目標網絡更新頻率\n'
            new_config_str += f'        "exploration_rate": {model_config["training_parameters"]["exploration_rate"]},  # 初始探索率\n'
            new_config_str += f'        "min_exploration_rate": {model_config["training_parameters"]["min_exploration_rate"]}  # 最小探索率\n'
            new_config_str += '    }\n'
            new_config_str += '}'
            
            # 替換配置
            new_content = re.sub(pattern, new_config_str, content)
            
            # 寫入更新後的內容
            with open(current_file, 'w', encoding='utf-8') as f:
                f.write(new_content)
            
            return model_config
            
        except Exception as e:
            raise Exception(f"更新配置失敗: {str(e)}")

    @staticmethod
    def get_section(section):
        """獲取特定部分的配置
        
        Args:
            section (str): 配置部分名稱
            
        Returns:
            dict: 該部分的配置
        """
        return model_config.get(section)

    @staticmethod
    def update_section(section, updates):
        """更新特定部分的配置
        
        Args:
            section (str): 配置部分名稱
            updates (dict): 要更新的配置項
            
        Returns:
            dict: 更新後的完整配置
        """
        if section not in model_config:
            model_config[section] = {}
        
        return ModelConfigManager.update_config({section: updates})
