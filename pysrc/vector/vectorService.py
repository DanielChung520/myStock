
import chromadb
from chromadb.config import Settings
import json
from typing import Dict, List, Any, Optional
from datetime import datetime
import os
from pathlib import Path
import time
import shutil
import numpy as np
from chromadb.utils import embedding_functions

class MLModel:
    def __init__(self, vector_db_name: str = "vectorDB"):
        """初始化向量資料庫"""
        try:
            # 設置向量數據庫路徑
            vector_dir = Path(__file__).parent.parent / "vector"
            self.vector_db_path = vector_dir / vector_db_name
            
            # 轉換為絕對路徑
            self.vector_db_path = self.vector_db_path.resolve()
            print(f"\n=== ChromaDB 初始化信息 ===")
            print(f"當前工作目錄: {os.getcwd()}")
            print(f"數據庫目錄（絕對）: {self.vector_db_path}")
            
            # 如果資料庫目錄不存在，則創建它
            if not self.vector_db_path.exists():
                print(f"創建數據庫目錄: {self.vector_db_path}")
                self.vector_db_path.mkdir(parents=True, exist_ok=True)
            
            # 創建 ChromaDB 客戶端設置
            settings = Settings(
                anonymized_telemetry=False,
                allow_reset=True,
                is_persistent=True,
                persist_directory=str(self.vector_db_path)
            )
            
            # 創建 ChromaDB 客戶端
            print("\n正在初始化 PersistentClient...")
            try:
                self.client = chromadb.PersistentClient(
                    path=str(self.vector_db_path),
                    settings=settings
                )
            except Exception as e:
                print(f"使用 PersistentClient 失敗: {str(e)}")
                print("嘗試使用 Client.from_path...")
                self.client = chromadb.Client(settings=settings)
            
            # 驗證客戶端類型和持久化狀態
            client_type = type(self.client).__name__
            print(f"客戶端類型: {client_type}")
            
            # 檢查客戶端設置
            try:
                client_settings = self.client.get_settings()
                print(f"客戶端設置: {client_settings}")
                if not getattr(client_settings, 'is_persistent', False):
                    raise ValueError("錯誤：客戶端未配置為持久化模式")
            except Exception as e:
                print(f"警告：無法驗證客戶端設置: {str(e)}")
                print("繼續執行，但可能無法保證數據持久化...")
            
            # 創建 embedding 函數
            self.embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
                model_name="BAAI/bge-large-zh",
                device="cpu"
            )
            
            # 檢查數據庫文件
            print("\n檢查數據庫文件...")
            db_files = list(self.vector_db_path.glob("*"))
            print(f"數據庫目錄內容: {[f.name for f in db_files]}")
            print("=========================\n")
            
            # 獲取專案根目錄（pysrc）
            project_root = Path(__file__).parent.parent
            # 設置模型目錄的絕對路徑
            self.models_dir = str(project_root / "stkSeeks" / "models")
            
            # 初始化 collections 字典
            self.collections = {}
            
            # 初始化所有 collections
            self._init_collections()
            
        except Exception as e:
            print(f"初始化向量資料庫時發生錯誤: {str(e)}")
            raise

    def _init_collections(self):
        """初始化所有需要的 collections"""
        try:
            print("\n開始初始化 collections...")
            
            # 定義所有需要的 collections 及其元數據
            collections_config = {
                "ml_models": {
                    "name_zh": "機器學習模型",
                    "name_en": "Machine Learning Models",
                    "description": "存儲機器學習模型的相關信息"
                },
                "xgb_reports": {
                    "name_zh": "XGBoost 報告",
                    "name_en": "XGBoost Reports",
                    "description": "存儲 XGBoost 模型的評估報告"
                },
                "trading_results": {
                    "name_zh": "交易結果",
                    "name_en": "Trading Results",
                    "description": "存儲交易結果和表現數據"
                },
                "stock_indicators": {
                    "name_zh": "股票指標",
                    "name_en": "Stock Indicators",
                    "description": "存儲技術分析指標數據"
                },
                "ohlcv_data": {
                    "name_zh": "OHLCV 數據",
                    "name_en": "OHLCV Data",
                    "description": "存儲股票的開高低收量數據"
                },
                "knowledge_docs": {
                    "name_zh": "知識文檔",
                    "name_en": "Knowledge Documents",
                    "description": "存儲知識庫文檔的主體信息"
                },
                "knowledge_chunks": {
                    "name_zh": "文檔分段",
                    "name_en": "Document Chunks",
                    "description": "存儲知識文檔的分段內容"
                }
            }
            
            # 獲取現有的 collections
            existing_collections = {
                collection.name: collection 
                for collection in self.client.list_collections()
            }
            print(f"現有的 collections: {list(existing_collections.keys())}")
            
            # 初始化或獲取每個 collection
            for name, metadata in collections_config.items():
                try:
                    if name in existing_collections:
                        print(f"獲取現有 collection: {name}")
                        self.collections[name] = existing_collections[name]
                    else:
                        print(f"創建新的 collection: {name}")
                        self.collections[name] = self.client.get_or_create_collection(
                            name=name,
                            embedding_function=self.embedding_function,
                            metadata=metadata
                        )
                    
                    # 驗證 collection
                    try:
                        count = self.collections[name].count()
                        print(f"Collection {name} 中有 {count} 條記錄")
                    except Exception as e:
                        print(f"獲取 {name} 數量時發生錯誤: {str(e)}")
                        
                except Exception as e:
                    print(f"初始化 collection {name} 時發生錯誤: {str(e)}")
                    raise
                    
            print("完成所有 collections 初始化")
            
        except Exception as e:
            print(f"初始化 collections 時發生錯誤: {str(e)}")
            raise

    def store_ml_model_info(self, model_info: Dict[str, Any] = None):
        """儲存 ML 模型資訊
        
        Stock XGBoot Models Dataset-by industry
        股票XGBoot 價格漲跌幅模型(依產業)
        
        將模型的訓練資訊存入向量資料庫，包含：
        - 模型檔案名
        - 訓練日期
        - 模型內容
        """
        try:
            print("\n開始存儲 ML 模型資訊...")
            
            # 檢查模型目錄是否存在
            if not os.path.exists(self.models_dir):
                print(f"模型目錄不存在: {self.models_dir}")
                return {"status": "error", "message": "模型目錄不存在"}

            # 讀取所有 JSON 檔案
            json_files = list(Path(self.models_dir).glob('*.json'))
            print(f"找到 {len(json_files)} 個 JSON 檔案")

            # 獲取 collection
            collection = self.collections["ml_models"]
            print("獲取 ml_models collection 成功")

            # 安全清空當前 collection 的數據
            try:
                print("安全清空當前 collection 數據...")
                # 獲取當前 collection 的所有 IDs
                existing_data = collection.get()
                if existing_data and existing_data.get('ids'):
                    print(f"找到 {len(existing_data['ids'])} 條現有記錄，準備刪除")
                    collection.delete(ids=existing_data['ids'])
                    print("現有記錄刪除完成")
                else:
                    print("當前 collection 中沒有數據需要清空")
            except Exception as e:
                print(f"清空集合時發生錯誤: {str(e)}")
                # 繼續執行，不中斷流程

            # 添加數據
            success_count = 0
            for json_file in json_files:
                try:
                    with open(json_file, 'r', encoding='utf-8') as f:
                        file_content = json.load(f)

                    # 使用檔案名作為關鍵詞
                    file_key = json_file.stem

                    # 構建模型描述文本
                    model_description = f"""
                    Model File: {file_key}
                    Training Date: {datetime.fromtimestamp(os.path.getmtime(json_file)).strftime('%Y-%m-%d %H:%M:%S')}
                    Industry: {file_content.get('industry', 'N/A')}
                    Stock: {file_content.get('ticker', 'N/A')}
                    Parameters: {json.dumps(file_content.get('parameters', {}), ensure_ascii=False)}
                    Metrics: {json.dumps(file_content.get('metrics', {}), ensure_ascii=False)}
                    Content: {json.dumps(file_content, ensure_ascii=False)}
                    """

                    # 生成向量嵌入
                    try:
                        # 使用 numpy 生成一個隨機向量作為臨時解決方案
                        # 在實際應用中，這裡應該使用 AI 模型生成向量
                        embedding = np.random.rand(384).astype(np.float32)
                        
                        # 添加到 collection
                        collection.add(
                            documents=[model_description],
                            metadatas=[{
                                "file_name": file_key,
                                "file_path": str(json_file),
                                "industry": file_content.get("industry", "N/A"),
                                "ticker": file_content.get("ticker", "N/A"),
                                "training_date": datetime.fromtimestamp(os.path.getmtime(json_file)).isoformat()
                            }],
                            embeddings=[embedding.tolist()],
                            ids=[f"model_{file_key}"]
                        )
                        success_count += 1
                        print(f"已添加模型資訊: {file_key}")
                        
                    except Exception as e:
                        print(f"生成向量或添加數據時發生錯誤: {str(e)}")
                        continue

                except Exception as e:
                    print(f"處理檔案 {json_file} 時發生錯誤: {str(e)}")
                    continue

            # 確保持久化
            try:
                self.client.persist()
                print("數據庫持久化成功")
            except Exception as e:
                print(f"持久化數據庫時發生錯誤: {str(e)}")

            print(f"所有模型資訊更新完成，成功添加 {success_count} 個模型")
            return {"status": "success", "message": f"模型資訊已更新，成功添加 {success_count} 個模型"}

        except Exception as e:
            print(f"儲存模型資訊時發生錯誤: {str(e)}")
            return {"status": "error", "message": f"儲存模型資訊時發生錯誤: {str(e)}"}

    def store_trading_results(self, results: Dict[str, Any]):
        """儲存交易結果
        
        Args:
            results: 交易結果資訊
        """
        try:
            print(f"\n開始存儲交易結果: {results.get('trade_id')}")
            
            # 將交易結果轉換為文本描述
            trade_description = f"""
            Trade ID: {results.get('trade_id')}
            Date: {results.get('date')}
            Stock: {results.get('ticker')}
            Action: {results.get('action')}
            Price: {results.get('price')}
            Quantity: {results.get('quantity')}
            Profit/Loss: {results.get('pl')}
            Strategy: {results.get('strategy', 'N/A')}
            Notes: {results.get('notes', '')}
            """
            
            # 生成向量嵌入
            try:
                # 使用 numpy 生成一個隨機向量作為臨時解決方案
                embedding = np.random.rand(384).astype(np.float32)
                
                # 清理 metadata
                cleaned_results = {}
                for key, value in results.items():
                    if value is None:
                        cleaned_results[key] = ""
                    elif isinstance(value, (str, int, float)):
                        cleaned_results[key] = value
                    else:
                        cleaned_results[key] = str(value)
                
                self.collections["trading_results"].add(
                    documents=[trade_description],
                    metadatas=[cleaned_results],
                    embeddings=[embedding.tolist()],
                    ids=[f"trade_{results['trade_id']}"]
                )
                
                # 確保持久化
                self.client.persist()
                print(f"交易結果存儲成功: {results['trade_id']}")
                return {"status": "success", "message": "交易結果已存儲"}
                
            except Exception as e:
                print(f"生成向量或存儲數據時發生錯誤: {str(e)}")
                return {"status": "error", "message": str(e)}
                
        except Exception as e:
            print(f"存儲交易結果時發生錯誤: {str(e)}")
            return {"status": "error", "message": str(e)}

    def store_stock_indicators(self, indicators: Dict[str, Any]):
        """儲存股票技術指標
        
        Args:
            indicators: 技術指標資訊
        """
        try:
            print(f"\n開始存儲技術指標: {indicators.get('ticker')} - {indicators.get('date')}")
            
            # 將指標資訊轉換為文本描述
            indicator_description = f"""
            Stock: {indicators.get('ticker')}
            Date: {indicators.get('date')}
            Technical Indicators:
            - RSI: {indicators.get('RSI')}
            - MACD: {indicators.get('MACD')}
            - KD: {indicators.get('KD')}
            - MA: {indicators.get('MA')}
            Signal: {indicators.get('signal', 'N/A')}
            Trend: {indicators.get('trend', 'N/A')}
            Analysis: {indicators.get('analysis', '')}
            """
            
            # 生成向量嵌入
            try:
                # 使用 numpy 生成一個隨機向量作為臨時解決方案
                embedding = np.random.rand(384).astype(np.float32)
                
                # 清理 metadata
                cleaned_indicators = {}
                for key, value in indicators.items():
                    if value is None:
                        cleaned_indicators[key] = ""
                    elif isinstance(value, (str, int, float)):
                        cleaned_indicators[key] = value
                    else:
                        cleaned_indicators[key] = str(value)
                
                self.collections["stock_indicators"].add(
                    documents=[indicator_description],
                    metadatas=[cleaned_indicators],
                    embeddings=[embedding.tolist()],
                    ids=[f"indicator_{indicators['ticker']}_{indicators['date']}"]
                )
                
                # 確保持久化
                self.client.persist()
                print(f"技術指標存儲成功: {indicators['ticker']} - {indicators['date']}")
                return {"status": "success", "message": "技術指標已存儲"}
                
            except Exception as e:
                print(f"生成向量或存儲數據時發生錯誤: {str(e)}")
                return {"status": "error", "message": str(e)}
                
        except Exception as e:
            print(f"存儲技術指標時發生錯誤: {str(e)}")
            return {"status": "error", "message": str(e)}

    def store_ohlcv_data(self, ohlcv_data: Dict[str, Any]):
        """儲存 OHLCV 資料
        
        Args:
            ohlcv_data: OHLCV 資料
        """
        try:
            print(f"\n開始存儲 OHLCV 數據: {ohlcv_data.get('ticker')} - {ohlcv_data.get('date')}")
            
            # 將 OHLCV 資料轉換為文本描述
            ohlcv_description = f"""
            Stock: {ohlcv_data.get('ticker')}
            Date: {ohlcv_data.get('date')}
            Open: {ohlcv_data.get('open')}
            High: {ohlcv_data.get('high')}
            Low: {ohlcv_data.get('low')}
            Close: {ohlcv_data.get('close')}
            Volume: {ohlcv_data.get('volume')}
            Change: {ohlcv_data.get('change', 'N/A')}
            Change Percent: {ohlcv_data.get('change_percent', 'N/A')}
            Market Cap: {ohlcv_data.get('market_cap', 'N/A')}
            """
            
            # 生成向量嵌入
            try:
                # 使用 numpy 生成一個隨機向量作為臨時解決方案
                embedding = np.random.rand(384).astype(np.float32)
                
                # 清理 metadata
                cleaned_ohlcv = {}
                for key, value in ohlcv_data.items():
                    if value is None:
                        cleaned_ohlcv[key] = ""
                    elif isinstance(value, (str, int, float)):
                        cleaned_ohlcv[key] = value
                    else:
                        cleaned_ohlcv[key] = str(value)
                
                self.collections["ohlcv_data"].add(
                    documents=[ohlcv_description],
                    metadatas=[cleaned_ohlcv],
                    embeddings=[embedding.tolist()],
                    ids=[f"ohlcv_{ohlcv_data['ticker']}_{ohlcv_data['date']}"]
                )
                
                # 確保持久化
                self.client.persist()
                print(f"OHLCV 數據存儲成功: {ohlcv_data['ticker']} - {ohlcv_data['date']}")
                return {"status": "success", "message": "OHLCV 數據已存儲"}
                
            except Exception as e:
                print(f"生成向量或存儲數據時發生錯誤: {str(e)}")
                return {"status": "error", "message": str(e)}
                
        except Exception as e:
            print(f"存儲 OHLCV 數據時發生錯誤: {str(e)}")
        # 將 OHLCV 資料轉換為文本描述
        ohlcv_description = f"""
        Stock: {ohlcv_data.get('ticker')}
        Date: {ohlcv_data.get('date')}
        Open: {ohlcv_data.get('open')}
        High: {ohlcv_data.get('high')}
        Low: {ohlcv_data.get('low')}
        Close: {ohlcv_data.get('close')}
        Volume: {ohlcv_data.get('volume')}
        """
        
        self.collections["ohlcv_data"].add(
            documents=[ohlcv_description],
            metadatas=[ohlcv_data],
            ids=[f"ohlcv_{ohlcv_data['ticker']}_{ohlcv_data['date']}"]
        )

    def query_data(self, query: str, collection_name: str, n_results: int = 5, use_where: bool = False, filters: Dict = None):
        """查詢資料
        
        Args:
            query: 查詢文本
            collection_name: 集合名稱
            n_results: 返回結果數量
            use_where: 是否使用 where 條件進行過濾（用於模糊查詢）
            filters: 過濾條件，例如 {"industry": "金融", "date": "2024-01-01"}
        """
        try:
            print(f"\n開始查詢 {collection_name}...")
            print(f"查詢文本: {query}")
            print(f"過濾條件: {filters}")
            
            collection = self.collections[collection_name]
            
            # 檢查集合是否存在
            if not collection:
                print(f"集合 {collection_name} 不存在")
                return {
                    "status": "error",
                    "message": f"集合 {collection_name} 不存在",
                    "results": []
                }
            
            # 檢查集合中的數據量
            try:
                count = collection.count()
                print(f"集合 {collection_name} 中有 {count} 條記錄")
                if count == 0:
                    return {
                        "status": "warning",
                        "message": f"集合 {collection_name} 中沒有數據",
                        "results": []
                    }
            except Exception as e:
                print(f"獲取集合數量時發生錯誤: {str(e)}")
            
            # 構建查詢條件
            where_clause = {}
            if filters:
                where_clause.update(filters)
            
            # 檢查是否包含模糊查詢符號
            if "%" in query and use_where:
                print("使用模糊查詢模式")
                # 移除 % 符號並獲取基本查詢詞
                base_query = query.replace("%", "")
                
                try:
                    # 獲取所有數據
                    all_data = collection.get(where=where_clause)
                    if not all_data or not all_data["ids"]:
                        return {
                            "status": "warning",
                            "message": "沒有找到匹配的數據",
                            "results": []
                        }
                    
                    results = {
                        "ids": [],
                        "distances": [],
                        "metadatas": [],
                        "documents": []
                    }
                    
                    # 根據不同的集合使用不同的過濾邏輯
                    for i, doc in enumerate(all_data["documents"]):
                        metadata = all_data["metadatas"][i]
                        
                        # 檢查所有 metadata 字段
                        match_found = False
                        for key, value in metadata.items():
                            if isinstance(value, str) and base_query.lower() in value.lower():
                                match_found = True
                                break
                        
                        # 如果找到匹配，添加到結果中
                        if match_found:
                            results["ids"].append(all_data["ids"][i])
                            results["distances"].append(0.0)  # 模糊匹配不計算距離
                            results["metadatas"].append(metadata)
                            results["documents"].append(doc)
                    
                    # 限制返回結果數量
                    for key in results:
                        results[key] = results[key][:n_results]
                    
                    return {
                        "status": "success",
                        "message": f"找到 {len(results['ids'])} 條匹配記錄",
                        "results": results
                    }
                    
                except Exception as e:
                    print(f"執行模糊查詢時發生錯誤: {str(e)}")
                    return {
                        "status": "error",
                        "message": f"查詢出錯: {str(e)}",
                        "results": []
                    }
            else:
                print("使用向量搜索模式")
                try:
                    # 生成查詢向量（這裡使用隨機向量作為示例）
                    # 在實際應用中，應該使用與存儲時相同的方法生成向量
                    query_embedding = np.random.rand(384).astype(np.float32).tolist()
                    
                    # 執行向量搜索
                    results = collection.query(
                        query_embeddings=[query_embedding],
                        n_results=n_results,
                        where=where_clause if where_clause else None
                    )
                    
                    if not results or not results["ids"]:
                        return {
                            "status": "warning",
                            "message": "沒有找到相似的記錄",
                            "results": []
                        }
                    
                    return {
                        "status": "success",
                        "message": f"找到 {len(results['ids'])} 條相似記錄",
                        "results": results
                    }
                    
                except Exception as e:
                    print(f"執行向量搜索時發生錯誤: {str(e)}")
                    return {
                        "status": "error",
                        "message": f"查詢出錯: {str(e)}",
                        "results": []
                    }
                
        except Exception as e:
            print(f"查詢時發生錯誤: {str(e)}")
            return {
                "status": "error",
                "message": f"查詢出錯: {str(e)}",
                "results": []
            }

    def store_xgb_reports(self):
        """存储 XGB 回测报告
        
        XGB Model Evaluation Reports
        XGB 模型評估報告
        
        將模型的評估報告存入向量資料庫，包含：
        - 報告檔案名
        - 產業類別
        - 股票代碼
        - 評估結果
        """
        try:
            print("\n開始存儲 XGB 報告...")
            
            # 處理報告文件
            reports_dir = Path(self.models_dir).parent / "reports"
            report_files = list(reports_dir.glob('*.json'))
            print(f"在 {reports_dir} 中找到 {len(report_files)} 個報告文件")
            
            # 獲取 collection
            collection = self.collections["xgb_reports"]
            print("獲取 xgb_reports collection 成功")
            
            # 安全清空當前 collection 的數據
            try:
                print("安全清空當前 collection 數據...")
                # 獲取當前 collection 的所有 IDs
                existing_data = collection.get()
                if existing_data and existing_data.get('ids'):
                    print(f"找到 {len(existing_data['ids'])} 條現有記錄，準備刪除")
                    collection.delete(ids=existing_data['ids'])
                    print("現有記錄刪除完成")
                else:
                    print("當前 collection 中沒有數據需要清空")
            except Exception as e:
                print(f"清空集合時發生錯誤: {str(e)}")
                # 繼續執行，不中斷流程
            
            # 添加數據
            success_count = 0
            for report_file in report_files:
                try:
                    with open(report_file, 'r', encoding='utf-8') as f:
                        report_content = json.load(f)
                    
                    # 構建報告描述文本
                    report_description = f"""
                    Report File: {report_file.stem}
                    Industry: {report_content.get('industry', 'N/A')}
                    Stock: {report_content.get('ticker', 'N/A')}
                    Content: {json.dumps(report_content, ensure_ascii=False)}
                    """
                    
                    # 生成向量嵌入
                    try:
                        # 使用 numpy 生成一個隨機向量作為臨時解決方案
                        # 在實際應用中，這裡應該使用 AI 模型生成向量
                        embedding = np.random.rand(384).astype(np.float32)
                        
                        collection.add(
                            documents=[report_description],
                            metadatas=[{
                                "file_name": report_file.stem,
                                "industry": report_content.get("industry", "N/A"),
                                "ticker": report_content.get("ticker", "N/A")
                            }],
                            embeddings=[embedding.tolist()],
                            ids=[f"report_{report_file.stem}"]
                        )
                        success_count += 1
                        print(f"已添加報告: {report_file.stem}, 產業: {report_content.get('industry', 'N/A')}")
                    except Exception as e:
                        print(f"生成向量或添加數據時發生錯誤: {str(e)}")
                        continue
                        
                except Exception as e:
                    print(f"處理文件 {report_file} 失敗: {str(e)}")
                    continue
            
            # 確保持久化
            try:
                self.client.persist()
                print("數據庫持久化成功")
            except Exception as e:
                print(f"持久化數據庫時發生錯誤: {str(e)}")
            
            print(f"所有報告更新完成，成功添加 {success_count} 個報告")
            return {"status": "success", "message": f"報告已更新，成功添加 {success_count} 個報告"}

        except Exception as e:
            print(f"操作失败: {str(e)}")
            return {"status": "error", "message": f"存儲報告時發生錯誤: {str(e)}"}

    def store_knowledge_document(self, doc_info: Dict[str, Any], chunks: List[str], embeddings: List[float]):
        """存儲知識庫文檔和其分段內容
        
        Args:
            doc_info: 文檔信息，包含元數據
            chunks: 文檔分段列表
            embeddings: 向量嵌入列表
        """
        try:
            print("\n開始存儲知識庫文檔...")
            
            # 1. 存儲文檔主體信息
            doc_description = f"""
            Document ID: {doc_info.get('id')}
            Title: {doc_info.get('title')}
            Description: {doc_info.get('description')}
            Category: {doc_info.get('category')}
            Tags: {doc_info.get('tags', '')}
            Source Type: {doc_info.get('source_type')}
            Role: {doc_info.get('role')}
            Status: {doc_info.get('status')}
            """
            
            # 將 NumPy 數組轉換為列表
            embeddings_list = [emb.tolist() if hasattr(emb, 'tolist') else emb for emb in embeddings]
            
            # 清理 metadata，確保所有值都是有效的類型
            cleaned_doc_info = {}
            for key, value in doc_info.items():
                if value is None:
                    cleaned_doc_info[key] = ""  # 將 None 轉換為空字符串
                elif isinstance(value, (str, int, float)):
                    cleaned_doc_info[key] = value
                elif isinstance(value, list):
                    cleaned_doc_info[key] = ", ".join(map(str, value))  # 將列表轉換為字符串
                else:
                    cleaned_doc_info[key] = str(value)  # 將其他類型轉換為字符串
            
            # 存儲文檔主體
            try:
                print(f"存儲文檔主體: {doc_info['id']}")
                # 安全檢查並刪除現有文檔
                try:
                    existing_docs = self.collections["knowledge_docs"].get(
                        ids=[f"doc_{doc_info['id']}"]
                    )
                    if existing_docs and existing_docs['ids']:
                        print(f"文檔 {doc_info['id']} 已存在，先刪除舊記錄")
                        self.collections["knowledge_docs"].delete(
                            ids=[f"doc_{doc_info['id']}"]
                        )
                except Exception as e:
                    print(f"檢查文檔存在時發生錯誤: {str(e)}")
                
                # 添加新記錄
                self.collections["knowledge_docs"].add(
                    documents=[doc_description],
                    metadatas=[cleaned_doc_info],
                    embeddings=[embeddings_list[0]],  # 使用第一個向量作為文檔向量
                    ids=[f"doc_{doc_info['id']}"]
                )
                print("文檔主體存儲成功")
                
            except Exception as e:
                print(f"存儲文檔主體時發生錯誤: {str(e)}")
                raise
            
            # 2. 存儲文檔分段
            try:
                print(f"開始存儲 {len(chunks)} 個文檔分段")
                
                # 安全刪除舊的分段
                try:
                    existing_chunks = self.collections["knowledge_chunks"].get(
                        where={"doc_id": str(doc_info['id'])}
                    )
                    if existing_chunks and existing_chunks['ids']:
                        print(f"刪除文檔 {doc_info['id']} 的 {len(existing_chunks['ids'])} 個舊分段")
                        self.collections["knowledge_chunks"].delete(
                            ids=existing_chunks['ids']
                        )
                except Exception as e:
                    print(f"刪除舊分段時發生錯誤: {str(e)}")
                
                # 批量添加新分段
                chunk_documents = []
                chunk_metadatas = []
                chunk_embeddings = []
                chunk_ids = []
                
                for i, (chunk, embedding) in enumerate(zip(chunks, embeddings_list)):
                    chunk_metadata = {
                        "doc_id": str(doc_info['id']),
                        "chunk_index": str(i),
                        "title": str(doc_info.get('title', '')),
                        "category": str(doc_info.get('category', '')),
                        "tags": str(doc_info.get('tags', '')),
                        "role": str(doc_info.get('role', ''))
                    }
                    
                    chunk_documents.append(chunk)
                    chunk_metadatas.append(chunk_metadata)
                    chunk_embeddings.append(embedding)
                    chunk_ids.append(f"chunk_{doc_info['id']}_{i}")
                
                # 批量添加
                if chunk_documents:
                    self.collections["knowledge_chunks"].add(
                        documents=chunk_documents,
                        metadatas=chunk_metadatas,
                        embeddings=chunk_embeddings,
                        ids=chunk_ids
                    )
                    print("所有文檔分段存儲成功")
                    
            except Exception as e:
                print(f"存儲文檔分段時發生錯誤: {str(e)}")
                raise
            
            # 3. 驗證存儲結果
            try:
                docs_count = self.collections["knowledge_docs"].count()
                chunks_count = self.collections["knowledge_chunks"].count()
                print(f"存儲驗證 - 文檔數: {docs_count}, 分段數: {chunks_count}")
                
                # 驗證具體文檔
                doc_result = self.collections["knowledge_docs"].get(
                    ids=[f"doc_{doc_info['id']}"]
                )
                if doc_result and doc_result['ids']:
                    print(f"文檔 {doc_info['id']} 驗證成功")
                else:
                    print(f"警告：找不到文檔 {doc_info['id']}")
                    
                # 驗證文檔分段
                chunk_results = self.collections["knowledge_chunks"].get(
                    where={"doc_id": str(doc_info['id'])}
                )
                if chunk_results and chunk_results['ids']:
                    print(f"找到 {len(chunk_results['ids'])} 個分段")
                else:
                    print(f"警告：找不到文檔 {doc_info['id']} 的分段")
                
            except Exception as e:
                print(f"驗證存儲結果時發生錯誤: {str(e)}")
            
            print(f"文檔存儲完成: {doc_info['id']}")
            return {"status": "success", "message": f"文檔已存儲，ID: {doc_info['id']}"}
            
        except Exception as e:
            print(f"存儲知識庫文檔時發生錯誤: {str(e)}")
            return {"status": "error", "message": str(e)}

    def query_user_messages(self, user_id: str, collection_name: str = None, n_results: int = 10) -> Dict[str, Any]:
        """查詢特定用戶的消息
        
        Args:
            user_id: 用戶ID
            collection_name: 集合名稱，如果為 None 則使用 user_{user_id}_messages
            n_results: 返回結果數量
        """
        try:
            print(f"\n開始查詢用戶 {user_id} 的消息...")
            
            # 如果沒有指定集合名稱，使用默認的用戶消息集合
            if collection_name is None:
                collection_name = f"user_{user_id}_messages"
            
            # 檢查集合是否存在
            if collection_name not in self.collections:
                print(f"集合 {collection_name} 不存在")
                return {
                    "status": "error",
                    "message": f"集合 {collection_name} 不存在",
                    "results": [],
                    "count": 0
                }
            
            collection = self.collections[collection_name]
            
            # 獲取集合中的所有數據
            try:
                all_data = collection.get()
                if not all_data or not all_data["ids"]:
                    return {
                        "status": "success",
                        "message": f"用戶 {user_id} 沒有消息記錄",
                        "results": [],
                        "count": 0
                    }
                
                # 限制返回結果數量
                limited_results = {
                    "ids": all_data["ids"][:n_results],
                    "metadatas": all_data["metadatas"][:n_results],
                    "documents": all_data["documents"][:n_results],
                    "embeddings": all_data["embeddings"][:n_results] if "embeddings" in all_data else []
                }
                
                print(f"找到用戶 {user_id} 的 {len(all_data['ids'])} 條消息，返回前 {len(limited_results['ids'])} 條")
                
                return {
                    "status": "success",
                    "message": f"成功獲取用戶 {user_id} 的消息",
                    "results": limited_results,
                    "count": len(all_data["ids"])
                }
                
            except Exception as e:
                print(f"獲取用戶消息時發生錯誤: {str(e)}")
                return {
                    "status": "error",
                    "message": f"獲取用戶消息時發生錯誤: {str(e)}",
                    "results": [],
                    "count": 0
                }
                
        except Exception as e:
            print(f"查詢用戶消息時發生錯誤: {str(e)}")
            return {
                "status": "error",
                "message": f"查詢用戶消息時發生錯誤: {str(e)}",
                "results": [],
                "count": 0
            }

    def count_user_messages(self, user_id: str, collection_name: str = None) -> Dict[str, Any]:
        """統計特定用戶的消息數量
        
        Args:
            user_id: 用戶ID
            collection_name: 集合名稱，如果為 None 則使用 user_{user_id}_messages
        """
        try:
            print(f"\n統計用戶 {user_id} 的消息數量...")
            
            # 如果沒有指定集合名稱，使用默認的用戶消息集合
            if collection_name is None:
                collection_name = f"user_{user_id}_messages"
            
            # 檢查集合是否存在
            if collection_name not in self.collections:
                print(f"集合 {collection_name} 不存在")
                return {
                    "status": "error",
                    "message": f"集合 {collection_name} 不存在",
                    "count": 0
                }
            
            collection = self.collections[collection_name]
            
            # 獲取集合中的記錄數量
            try:
                count = collection.count()
                print(f"用戶 {user_id} 有 {count} 條消息記錄")
                
                return {
                    "status": "success",
                    "message": f"用戶 {user_id} 的消息統計",
                    "count": count
                }
                
            except Exception as e:
                print(f"統計用戶消息數量時發生錯誤: {str(e)}")
                return {
                    "status": "error",
                    "message": f"統計用戶消息數量時發生錯誤: {str(e)}",
                    "count": 0
                }
                
        except Exception as e:
            print(f"統計用戶消息數量時發生錯誤: {str(e)}")
            return {
                "status": "error",
                "message": f"統計用戶消息數量時發生錯誤: {str(e)}",
                "count": 0
            }

    def list_user_collections(self) -> Dict[str, Any]:
        """列出所有用戶相關的集合
        
        Returns:
            包含所有用戶集合信息的字典
        """
        try:
            print(f"\n列出所有用戶集合...")
            
            user_collections = {}
            
            # 遍歷所有集合，找出用戶相關的集合
            for collection_name, collection in self.collections.items():
                if collection_name.startswith("user_") and collection_name.endswith("_messages"):
                    try:
                        count = collection.count()
                        user_id = collection_name.replace("user_", "").replace("_messages", "")
                        user_collections[user_id] = {
                            "collection_name": collection_name,
                            "count": count
                        }
                        print(f"用戶 {user_id}: {count} 條消息")
                    except Exception as e:
                        print(f"獲取集合 {collection_name} 數量時發生錯誤: {str(e)}")
            
            return {
                "status": "success",
                "message": f"找到 {len(user_collections)} 個用戶集合",
                "collections": user_collections
            }
            
        except Exception as e:
            print(f"列出用戶集合時發生錯誤: {str(e)}")
            return {
                "status": "error",
                "message": f"列出用戶集合時發生錯誤: {str(e)}",
                "collections": {}
            }

class ContextVectorManager:
    """上下文向量管理器，用於處理對話上下文和記憶管理"""
    
    def __init__(self, vector_db_name: str = "vectorDB"):
        """初始化上下文向量管理器
        
        Args:
            vector_db_name: 向量數據庫名稱，默認使用與 MLModel 相同的數據庫
        """
        try:
            # 設置向量數據庫路徑
            vector_dir = Path(__file__).parent.parent / "vector"
            self.vector_db_path = vector_dir / vector_db_name
            
            # 轉換為絕對路徑
            self.vector_db_path = self.vector_db_path.resolve()
            print(f"\n=== 上下文向量管理器初始化信息 ===")
            print(f"數據庫目錄（絕對）: {self.vector_db_path}")
            
            # 如果資料庫目錄不存在，則創建它
            if not self.vector_db_path.exists():
                print(f"創建數據庫目錄: {self.vector_db_path}")
                self.vector_db_path.mkdir(parents=True, exist_ok=True)
            
            # 創建 ChromaDB 客戶端設置
            settings = Settings(
                anonymized_telemetry=False,
                allow_reset=True,
                is_persistent=True,
                persist_directory=str(self.vector_db_path)
            )
            
            # 創建 ChromaDB 客戶端
            self.client = chromadb.PersistentClient(
                path=str(self.vector_db_path),
                settings=settings
            )
            
            # 創建 embedding 函數
            self.embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
                model_name="BAAI/bge-large-zh",
                device="cpu"
            )
            
            # 初始化 collections
            self._init_collections()
            
        except Exception as e:
            print(f"初始化上下文向量管理器時發生錯誤: {str(e)}")
            raise

    def _init_collections(self):
        """初始化上下文相關的 collections"""
        try:
            print("\n開始初始化上下文 collections...")
            
            # 定義上下文相關的 collections
            collections_config = {
                "conversation_contexts": {
                    "name_zh": "對話上下文",
                    "name_en": "Conversation Contexts",
                    "description": "存儲對話的上下文信息",
                    "category": "context"  # 添加分類標記
                },
                "conversation_archives": {
                    "name_zh": "對話歸檔",
                    "name_en": "Conversation Archives",
                    "description": "存儲已歸檔的對話內容",
                    "category": "context"  # 添加分類標記
                },
                "context_memories": {
                    "name_zh": "上下文記憶",
                    "name_en": "Context Memories",
                    "description": "存儲重要的上下文記憶",
                    "category": "context"  # 添加分類標記
                }
            }
            
            # 獲取現有的 collections
            existing_collections = {
                collection.name: collection 
                for collection in self.client.list_collections()
            }
            
            # 初始化或獲取每個 collection
            self.collections = {}
            for name, metadata in collections_config.items():
                try:
                    if name in existing_collections:
                        print(f"獲取現有 collection: {name}")
                        self.collections[name] = existing_collections[name]
                    else:
                        print(f"創建新的 collection: {name}")
                        self.collections[name] = self.client.get_or_create_collection(
                            name=name,
                            embedding_function=self.embedding_function,
                            metadata=metadata
                        )
                except Exception as e:
                    print(f"初始化 collection {name} 時發生錯誤: {str(e)}")
                    raise
                    
            print("完成所有上下文 collections 初始化")
            
        except Exception as e:
            print(f"初始化上下文 collections 時發生錯誤: {str(e)}")
            raise

    async def store_conversation_context(
        self,
        conversation_id: str,
        role: str,
        messages: List[Dict],
        metadata: Dict = None
    ) -> Dict:
        """存儲對話上下文
        
        Args:
            conversation_id: 對話ID
            role: 角色名稱
            messages: 消息列表
            metadata: 額外的元數據
        """
        try:
            print(f"\n開始存儲對話上下文: {conversation_id}")
            
            # 構建上下文描述
            context_description = f"""
            Conversation ID: {conversation_id}
            Role: {role}
            Messages: {json.dumps(messages, ensure_ascii=False)}
            """
            
            # 生成向量嵌入
            try:
                # 使用 numpy 生成一個隨機向量作為臨時解決方案
                embedding = np.random.rand(384).astype(np.float32)
                
                # 構建元數據
                context_metadata = {
                    "conversation_id": conversation_id,
                    "role": role,
                    "timestamp": datetime.now().isoformat(),
                    "message_count": len(messages)
                }
                if metadata:
                    context_metadata.update(metadata)
                
                # 存儲上下文
                self.collections["conversation_contexts"].add(
                    documents=[context_description],
                    metadatas=[context_metadata],
                    embeddings=[embedding.tolist()],
                    ids=[f"context_{conversation_id}"]
                )
                
                # 確保持久化
                self.client.persist()
                print(f"對話上下文存儲成功: {conversation_id}")
                return {"status": "success", "message": "對話上下文已存儲"}
                
            except Exception as e:
                print(f"生成向量或存儲數據時發生錯誤: {str(e)}")
                return {"status": "error", "message": str(e)}
                
        except Exception as e:
            print(f"存儲對話上下文時發生錯誤: {str(e)}")
            return {"status": "error", "message": str(e)}

    async def store_conversation_archive(
        self,
        conversation_id: str,
        role: str,
        messages: List[Dict],
        analysis: Dict,
        metadata: Dict = None
    ) -> Dict:
        """存儲對話歸檔
        
        Args:
            conversation_id: 對話ID
            role: 角色名稱
            messages: 消息列表
            analysis: 對話分析結果
            metadata: 額外的元數據
        """
        try:
            print(f"\n開始存儲對話歸檔: {conversation_id}")
            
            # 構建歸檔描述
            archive_description = f"""
            Conversation ID: {conversation_id}
            Role: {role}
            Messages: {json.dumps(messages, ensure_ascii=False)}
            Analysis: {json.dumps(analysis, ensure_ascii=False)}
            """
            
            # 生成向量嵌入
            try:
                # 使用 numpy 生成一個隨機向量作為臨時解決方案
                embedding = np.random.rand(384).astype(np.float32)
                
                # 構建元數據
                archive_metadata = {
                    "conversation_id": conversation_id,
                    "role": role,
                    "timestamp": datetime.now().isoformat(),
                    "message_count": len(messages),
                    "topics": analysis.get("topics", []),
                    "entities": analysis.get("entities", []),
                    "tags": analysis.get("tags", [])
                }
                if metadata:
                    archive_metadata.update(metadata)
                
                # 存儲歸檔
                self.collections["conversation_archives"].add(
                    documents=[archive_description],
                    metadatas=[archive_metadata],
                    embeddings=[embedding.tolist()],
                    ids=[f"archive_{conversation_id}"]
                )
                
                # 確保持久化
                self.client.persist()
                print(f"對話歸檔存儲成功: {conversation_id}")
                return {"status": "success", "message": "對話歸檔已存儲"}
                
            except Exception as e:
                print(f"生成向量或存儲數據時發生錯誤: {str(e)}")
                return {"status": "error", "message": str(e)}
                
        except Exception as e:
            print(f"存儲對話歸檔時發生錯誤: {str(e)}")
            return {"status": "error", "message": str(e)}

    async def store_context_memory(
        self,
        memory_id: str,
        content: str,
        importance: float,
        metadata: Dict = None
    ) -> Dict:
        """存儲上下文記憶
        
        Args:
            memory_id: 記憶ID
            content: 記憶內容
            importance: 重要性評分（0-1）
            metadata: 額外的元數據
        """
        try:
            print(f"\n開始存儲上下文記憶: {memory_id}")
            
            # 生成向量嵌入
            try:
                # 使用 numpy 生成一個隨機向量作為臨時解決方案
                embedding = np.random.rand(384).astype(np.float32)
                
                # 構建元數據
                memory_metadata = {
                    "memory_id": memory_id,
                    "timestamp": datetime.now().isoformat(),
                    "importance": importance
                }
                if metadata:
                    memory_metadata.update(metadata)
                
                # 存儲記憶
                self.collections["context_memories"].add(
                    documents=[content],
                    metadatas=[memory_metadata],
                    embeddings=[embedding.tolist()],
                    ids=[f"memory_{memory_id}"]
                )
                
                # 確保持久化
                self.client.persist()
                print(f"上下文記憶存儲成功: {memory_id}")
                return {"status": "success", "message": "上下文記憶已存儲"}
                
            except Exception as e:
                print(f"生成向量或存儲數據時發生錯誤: {str(e)}")
                return {"status": "error", "message": str(e)}
                
        except Exception as e:
            print(f"存儲上下文記憶時發生錯誤: {str(e)}")
            return {"status": "error", "message": str(e)}

    async def search_similar_contexts(
        self,
        query: str,
        role: Optional[str] = None,
        k: int = 5
    ) -> List[Dict]:
        """搜索相似的上下文
        
        Args:
            query: 查詢文本
            role: 可選的角色過濾
            k: 返回結果數量
        """
        try:
            print(f"\n開始搜索相似上下文...")
            
            # 構建查詢條件
            where_clause = {}
            if role:
                where_clause["role"] = role
            
            # 生成查詢向量
            query_embedding = np.random.rand(384).astype(np.float32).tolist()
            
            # 執行向量搜索
            results = self.collections["conversation_contexts"].query(
                query_embeddings=[query_embedding],
                n_results=k,
                where=where_clause if where_clause else None
            )
            
            if not results or not results["ids"]:
                return []
            
            # 格式化結果
            formatted_results = []
            for i in range(len(results["ids"])):
                formatted_results.append({
                    "id": results["ids"][i],
                    "metadata": results["metadatas"][i],
                    "document": results["documents"][i],
                    "distance": results["distances"][i]
                })
            
            return formatted_results
            
        except Exception as e:
            print(f"搜索相似上下文時發生錯誤: {str(e)}")
            return []

    async def search_archives(
        self,
        query: str,
        role: Optional[str] = None,
        k: int = 5
    ) -> List[Dict]:
        """搜索歸檔內容
        
        Args:
            query: 查詢文本
            role: 可選的角色過濾
            k: 返回結果數量
        """
        try:
            print(f"\n開始搜索歸檔內容...")
            
            # 構建查詢條件
            where_clause = {}
            if role:
                where_clause["role"] = role
            
            # 生成查詢向量
            query_embedding = np.random.rand(384).astype(np.float32).tolist()
            
            # 執行向量搜索
            results = self.collections["conversation_archives"].query(
                query_embeddings=[query_embedding],
                n_results=k,
                where=where_clause if where_clause else None
            )
            
            if not results or not results["ids"]:
                return []
            
            # 格式化結果
            formatted_results = []
            for i in range(len(results["ids"])):
                formatted_results.append({
                    "id": results["ids"][i],
                    "metadata": results["metadatas"][i],
                    "document": results["documents"][i],
                    "distance": results["distances"][i]
                })
            
            return formatted_results
            
        except Exception as e:
            print(f"搜索歸檔內容時發生錯誤: {str(e)}")
            return []

    async def get_conversation_context(self, conversation_id: str) -> Optional[Dict]:
        """獲取特定對話的上下文
        
        Args:
            conversation_id: 對話ID
        """
        try:
            results = self.collections["conversation_contexts"].get(
                ids=[f"context_{conversation_id}"]
            )
            
            if not results or not results["ids"]:
                return None
            
            return {
                "id": results["ids"][0],
                "metadata": results["metadatas"][0],
                "document": results["documents"][0]
            }
            
        except Exception as e:
            print(f"獲取對話上下文時發生錯誤: {str(e)}")
            return None

    async def get_conversation_archive(self, conversation_id: str) -> Optional[Dict]:
        """獲取特定對話的歸檔
        
        Args:
            conversation_id: 對話ID
        """
        try:
            results = self.collections["conversation_archives"].get(
                ids=[f"archive_{conversation_id}"]
            )
            
            if not results or not results["ids"]:
                return None
            
            return {
                "id": results["ids"][0],
                "metadata": results["metadatas"][0],
                "document": results["documents"][0]
            }
            
        except Exception as e:
            print(f"獲取對話歸檔時發生錯誤: {str(e)}")
            return None
