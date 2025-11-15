import numpy as np
import pandas as pd
from datetime import datetime
import json
import os
from pathlib import Path

class VectorDBService:
    _instance = None
    _data_dir = Path("data/vectors")
    _vectors_file = _data_dir / "vectors.npy"
    _metadata_file = _data_dir / "metadata.json"
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(VectorDBService, cls).__new__(cls)
            cls._instance._init_storage()
        return cls._instance
    
    def _init_storage(self):
        """初始化存儲目錄和文件"""
        try:
            # 創建數據目錄
            self._data_dir.mkdir(parents=True, exist_ok=True)
            
            # 初始化向量存儲文件
            if not self._vectors_file.exists():
                np.save(self._vectors_file, np.array([]))
            
            # 初始化元數據文件
            if not self._metadata_file.exists():
                with open(self._metadata_file, 'w') as f:
                    json.dump([], f)
                    
        except Exception as e:
            print(f"初始化存儲時發生錯誤: {str(e)}")
            raise
    
    @classmethod
    def store_vector(cls, vector, metadata, collection_name='feature_analysis'):
        """存儲向量和元數據"""
        try:
            instance = cls()
            
            # 讀取現有數據
            vectors = np.load(instance._vectors_file, allow_pickle=True)
            with open(instance._metadata_file, 'r') as f:
                metadata_list = json.load(f)
            
            # 添加新數據
            vectors = np.append(vectors, [vector])
            metadata['id'] = len(metadata_list)  # 使用索引作為ID
            metadata['timestamp'] = datetime.now().isoformat()
            metadata_list.append(metadata)
            
            # 保存數據
            np.save(instance._vectors_file, vectors)
            with open(instance._metadata_file, 'w') as f:
                json.dump(metadata_list, f, ensure_ascii=False, indent=2)
            
            return metadata['id']
            
        except Exception as e:
            print(f"存儲向量時發生錯誤: {str(e)}")
            raise
    
    @classmethod
    def get_version_data(cls, version_id):
        """獲取特定版本的數據"""
        try:
            instance = cls()
            
            with open(instance._metadata_file, 'r') as f:
                metadata_list = json.load(f)
            
            # 查找指定ID的元數據
            for metadata in metadata_list:
                if metadata['id'] == version_id:
                    return metadata
            
            return None
            
        except Exception as e:
            print(f"獲取版本數據時發生錯誤: {str(e)}")
            raise
    
    @classmethod
    def get_all_versions(cls):
        """獲取所有版本的列表"""
        try:
            instance = cls()
            
            with open(instance._metadata_file, 'r') as f:
                metadata_list = json.load(f)
            
            return [
                {
                    'id': metadata['id'],
                    'name': metadata['name'],
                    'version': metadata['version'],
                    'timestamp': metadata['timestamp']
                }
                for metadata in metadata_list
            ]
            
        except Exception as e:
            print(f"獲取版本列表時發生錯誤: {str(e)}")
            raise
    
    @classmethod
    def search_similar(cls, vector, top_k=5):
        """搜索相似向量"""
        try:
            instance = cls()
            
            # 讀取所有向量
            vectors = np.load(instance._vectors_file, allow_pickle=True)
            with open(instance._metadata_file, 'r') as f:
                metadata_list = json.load(f)
            
            if len(vectors) == 0:
                return []
            
            # 計算歐氏距離
            distances = np.linalg.norm(vectors - vector, axis=1)
            
            # 獲取最相似的k個結果
            indices = np.argsort(distances)[:top_k]
            
            return [
                {
                    'id': metadata_list[idx]['id'],
                    'name': metadata_list[idx]['name'],
                    'version': metadata_list[idx]['version'],
                    'distance': float(distances[idx])
                }
                for idx in indices
            ]
            
        except Exception as e:
            print(f"搜索相似向量時發生錯誤: {str(e)}")
            raise