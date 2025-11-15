import csv
import json
from pathlib import Path
from typing import Dict, List

class AIModelList:
    def __init__(self):
        self.models_file = Path(__file__).parent / 'modelsList.csv'
        self.models_data = self._load_models()

    def _load_models(self) -> Dict:
        """從 CSV 文件加載模型數據"""
        models = {
            'providers': {}
        }
        
        try:
            with open(self.models_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    provider = row['Provider'].lower()
                    if provider not in models['providers']:
                        models['providers'][provider] = {
                            'name': row['Provider'],
                            'models': []
                        }
                    
                    model_data = {
                        'id': row['Model ID'],
                        'name': row['Model Name'],
                        'version': row['Version'],
                        'release_date': row['Release Date'],
                        'context_length': int(row['Context Length'])
                    }
                    models['providers'][provider]['models'].append(model_data)
        except Exception as e:
            print(f"Error loading models: {e}")
            return models
            
        return models

    def get_all_models(self) -> Dict:
        """獲取所有模型數據"""
        return self.models_data

    def get_provider_models(self, provider: str) -> List[Dict]:
        """獲取特定提供商的模型列表"""
        provider = provider.lower()
        if provider in self.models_data['providers']:
            return self.models_data['providers'][provider]['models']
        return []

    def get_model_info(self, provider: str, model_id: str) -> Dict:
        """獲取特定模型的詳細信息"""
        provider = provider.lower()
        if provider in self.models_data['providers']:
            for model in self.models_data['providers'][provider]['models']:
                if model['id'] == model_id:
                    return model
        return None

    def get_providers(self) -> List[str]:
        """獲取所有提供商列表"""
        return list(self.models_data['providers'].keys())

    def to_json(self) -> str:
        """將模型數據轉換為 JSON 格式"""
        return json.dumps(self.models_data, ensure_ascii=False, indent=2)

# 創建全局實例
model_list = AIModelList()

if __name__ == '__main__':
    # 測試代碼
    print("All Providers:", model_list.get_providers())
    print("\nOpenAI Models:")
    print(json.dumps(model_list.get_provider_models('openai'), indent=2))
    print("\nGPT-4 Turbo Info:")
    print(json.dumps(model_list.get_model_info('openai', 'gpt-4-turbo'), indent=2)) 