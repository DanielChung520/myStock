import json
import os

class JsonHandle:
    def __init__(self, file_path):
        # 獲取當前文件的目錄
        current_dir = os.path.dirname(os.path.abspath(__file__))
        # 構建絕對路徑
        self.file_path = os.path.join(os.path.dirname(current_dir), file_path)
        self.data = None
        print(f"初始化 JsonHandle，文件路徑: {self.file_path}")  # 調試信息
        self.load()  # 在初始化時就加載數據

    def load(self):
        """讀取 JSON 文件並加載資料"""
        try:
            print(f"嘗試讀取文件: {self.file_path}")  # 調試信息
            with open(self.file_path, 'r', encoding='utf-8') as f:
                self.data = json.load(f)
            print(f"成功加載 JSON 文件: {self.file_path}")
            return self.data
        except FileNotFoundError:
            print(f"文件未找到: {self.file_path}")
            raise FileNotFoundError(f"文件未找到: {self.file_path}")
        except json.JSONDecodeError:
            print(f"文件格式錯誤: {self.file_path}")
            raise

    def save(self, data=None):
        """將資料保存到 JSON 文件"""
        if data is not None:
            self.data = data
        try:
            with open(self.file_path, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=4, ensure_ascii=False)
            print(f"成功保存 JSON 文件: {self.file_path}")
        except Exception as e:
            print(f"保存文件時發生錯誤: {e}")

    def get_data(self):
        """獲取加載的 JSON 資料"""
        return self.data

    def update_data(self, key, value):
        """更新 JSON 資料中的某個鍵值"""
        if self.data is not None:
            self.data[key] = value
            print(f"已更新鍵值: {key} -> {value}")
        else:
            print("未加載任何資料，無法更新")

    def delete_key(self, key):
        """刪除 JSON 資料中的某個鍵"""
        if self.data is not None and key in self.data:
            del self.data[key]
            print(f"已刪除鍵: {key}")
        else:
            print(f"鍵不存在或未加載任何資料: {key}")

    def get_data_split(self):
        """取得 data_split 參數"""
        if self.data is not None and "data_split" in self.data:
            return self.data["data_split"]
        else:
            print("未加載任何資料或 data_split 不存在")
            return None

    def get_model_parameters(self, model_name):
        """根據模型名稱取得模型參數"""
        if self.data is not None and model_name in self.data:
            return self.data[model_name]["parameters"]
        else:
            print(f"未加載任何資料或模型 {model_name} 不存在")
            return None

    @staticmethod
    def get_myList(portfolio_name):
        """獲取指定 portfolio 的股票清單"""
        json_handle = JsonHandle("stkSeeks/data/myList.json")
        return json_handle.get_portfolio_stocks(portfolio_name)
    
    def get_portfolio_stocks(self, portfolio_name):
        """實際獲取股票清單的實例方法"""
        if self.data is None:
            self.load()
        
        # 檢查 portfolio 層級
        if "portfolio" in self.data:
            concept = self.data["portfolio"].get("concept")
            if concept and concept.get("name") == portfolio_name:
                stocks = concept.get("stocks", [])
                return [stock["symbol"] for stock in stocks]
        
        # 檢查根層級的 concept
        if "concept" in self.data and self.data["concept"].get("name") == portfolio_name:
            stocks = self.data["concept"].get("stocks", [])
            return [stock["symbol"] for stock in stocks]
        
        return []

    @staticmethod
    def get_training_days():
        """獲取訓練天數"""
        json_handle = JsonHandle("stkSeeks/data/settingConfig.json")
        data = json_handle.get_data()
        if data and "traning_days" in data:
            return data["traning_days"]
        return 1000  # 默認值

class ModelLoader:
    def __init__(self, model_directory: str):
        """初始化模型加載器
        
        Args:
            model_directory: 模型文件所在的目錄
        """
        self.model_directory = model_directory

    def get_stk_model_data(self, model_timestamp_id: str) -> dict:
        """
        讀取指定的 seeks 訓練模型 JSON 檔案。
        
        Args:
            model_timestamp_id (str): 模型的時間戳 ID (例如 '20250507_213827')。
        
        Returns:
            dict: 加載的模型 JSON 資料。
            None: 如果文件未找到或解析失敗。
        """
        model_filename = f"model_{model_timestamp_id}.json"
        # 使用 os.path.join 动态构建模型文件路径
        model_file_path = os.path.join(self.model_directory, model_filename)
        print(f"嘗試讀取模型文件: {model_file_path}")
        try:
            with open(model_file_path, 'r', encoding='utf-8') as f:
                model_data = json.load(f)
            print(f"成功加載模型 JSON 文件: {model_file_path}")
            return model_data
        except FileNotFoundError:
            print(f"模型文件未找到: {model_file_path}")
            return None
        except json.JSONDecodeError:
            print(f"模型文件格式錯誤: {model_file_path}")
            return None
        except Exception as e:
            print(f"讀取模型文件時發生其他錯誤: {str(e)}")
            return None
