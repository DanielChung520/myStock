from typing import Dict, List, Union
import asyncio
from datetime import datetime
from pathlib import Path
import json
import numpy as np
import logging
import time
import os
import PyPDF2
import configparser
import shutil
import stat

# LangChain 相關導入
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
from langchain_community.document_loaders.pdf import PyPDFLoader as PDFLoader
from langchain_community.document_loaders import (
    TextLoader,
    UnstructuredFileLoader,
)
from langchain_chroma import Chroma

# ChromaDB 相關導入
import chromadb
from chromadb.config import Settings
from chromadb.api.types import Documents, EmbeddingFunction

from ..utils.text_extractor import TextExtractor
from ..utils.text_processor import TextProcessor
from pysrc.vector.vectorService import MLModel
from pysrc.ai.core.ai_model import AIModel

class SimpleEmbeddingFunction(EmbeddingFunction):
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.vector_dim = 384  # 使用固定維度

    def __call__(self, texts: Documents) -> List[List[float]]:
        embeddings = []
        for text in texts:
            try:
                # 使用隨機向量作為臨時解決方案
                vector = np.random.rand(self.vector_dim).astype(np.float32)
                embeddings.append(vector.tolist())
                self.logger.info(f"生成向量成功，維度: {self.vector_dim}")
            except Exception as e:
                self.logger.error(f"生成向量時發生錯誤: {str(e)}")
                embeddings.append([0.0] * self.vector_dim)
        return embeddings

class DocumentProcessorService:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.max_retries = 3
        self.retry_delay = 5  # 重試延遲（秒）
        self.batch_size = 1   # 減小批次大小到1
        
        # 使用 MLModel 來管理向量數據庫
        self.ml_model = MLModel(vector_db_name="vectorDB")
        self.vector_db_path = self.ml_model.vector_db_path
        self.logger.info(f"向量資料庫目錄: {self.vector_db_path}")
        
        # 加載配置文件
        self.config_path = Path(__file__).parent.parent.parent / "ai" / "config" / "config.ini"
        self.api_keys = self._load_api_keys()
        
        # 初始化 AI 模型
        self.ai_model = AIModel()
        
        try:
            # 使用 MLModel 的客戶端
            self.client = self.ml_model.client
            self.logger.info(f"ChromaDB 客戶端初始化成功，使用目錄: {self.vector_db_path}")
            
            # 使用 MLModel 的嵌入函數
            self.embedding_function = self.ml_model.embedding_function
            
            # 列出所有集合
            all_collections = self.client.list_collections()
            self.logger.info(f"現有集合列表: {[c.name for c in all_collections]}")
            
            # 初始化所需的集合
            self.collections = {}
            collections_config = {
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
            
            # 初始化或獲取每個集合
            for name, metadata in collections_config.items():
                try:
                    # 先嘗試獲取現有集合
                    try:
                        self.collections[name] = self.client.get_collection(name=name)
                        self.logger.info(f"獲取現有集合 {name} 成功")
                    except Exception:
                        # 如果集合不存在，則創建新集合
                        self.collections[name] = self.client.create_collection(
                            name=name,
                            embedding_function=self.embedding_function,
                            metadata=metadata
                        )
                        self.logger.info(f"創建新集合 {name} 成功")
                    
                    count = self.collections[name].count()
                    self.logger.info(f"集合 {name} 初始化成功，當前有 {count} 條記錄")
                except Exception as e:
                    self.logger.error(f"初始化集合 {name} 時發生錯誤: {str(e)}")
                    raise
            
        except Exception as e:
            self.logger.error(f"初始化向量資料庫時發生錯誤: {str(e)}")
            raise
            
    def _fix_directory_permissions(self, path: Path):
        """修復目錄權限"""
        try:
            # 設置目錄權限為 755 (rwxr-xr-x)
            path.chmod(0o755)
            self.logger.info(f"已修復目錄權限: {path}")
        except Exception as e:
            self.logger.error(f"修復目錄權限時發生錯誤: {str(e)}")

    def _fix_file_permissions(self, path: Path):
        """修復文件權限"""
        try:
            # 設置文件權限為 644 (rw-r--r--)
            path.chmod(0o644)
            self.logger.info(f"已修復文件權限: {path}")
        except Exception as e:
            self.logger.error(f"修復文件權限時發生錯誤: {str(e)}")

    def _load_api_keys(self):
        """從配置文件加載 API keys"""
        try:
            config = configparser.ConfigParser()
            config.read(self.config_path)
            
            if 'api_keys' not in config:
                raise ValueError("配置文件中找不到 api_keys 部分")
                
            return dict(config['api_keys'])
            
        except Exception as e:
            self.logger.error(f"加載 API keys 時發生錯誤: {str(e)}")
            return {}

    def _get_collection(self):
        """獲取集合的輔助方法，包含重試邏輯"""
        for attempt in range(self.max_retries):
            try:
                # 檢查客戶端是否需要重新初始化
                if not hasattr(self, 'client') or self.client is None:
                    self.client = chromadb.PersistentClient(path=str(self.vector_db_path))
                    self.logger.info("重新初始化 ChromaDB 客戶端")
                
                # 嘗試獲取現有集合
                collection = self.client.get_collection(
                    name=self.collection_name,
                    embedding_function=self.embedding_function
                )
                self.logger.info(f"成功獲取集合: {self.collection_name}")
                return collection
            except Exception as e:
                if attempt < self.max_retries - 1:
                    self.logger.warning(f"獲取集合失敗，重試 {attempt + 1}/{self.max_retries}: {str(e)}")
                    time.sleep(self.retry_delay)
                else:
                    self.logger.error(f"獲取集合失敗，已重試 {self.max_retries} 次: {str(e)}")
                    raise
        return None
            
    async def process_document(self, doc_id: str, role: str, doc_info: Dict) -> Dict:
        """處理文檔"""
        success_count = 0
        error_count = 0
        skipped_count = 0
        
        try:
            self.logger.info("\n開始處理文檔: " + doc_id)
            self.logger.info("文檔信息: " + json.dumps(doc_info, ensure_ascii=False, indent=2))
            
            # 1. 提取文本
            self.logger.info("\n1. 開始提取文本...")
            text = await self._extract_text(doc_info)
            
            # 2. 分段處理
            self.logger.info("\n2. 開始分段處理...")
            chunks = self._split_text(text)
            self.logger.info(f"- 總共分成 {len(chunks)} 段")
            
            # 3. 創建文檔對象
            self.logger.info("\n3. 開始創建文檔對象...")
            documents = self._create_documents(chunks, doc_info)
            
            # 4. 存儲到向量數據庫
            self.logger.info("\n4. 開始存儲到向量數據庫...")
            
            # 計算批次數量
            total_docs = len(documents)
            self.logger.info(f"準備存儲 {total_docs} 個文檔")
            
            # 存儲文檔主體
            try:
                self.logger.info(f"存儲文檔主體: {doc_id}")
                doc_description = f"""
                Title: {doc_info.get('title', '')}
                Category: {doc_info.get('category', '')}
                Description: {doc_info.get('description', '')}
                Source Type: {doc_info.get('source_type', '')}
                Tags: {', '.join(doc_info.get('tags', []))}
                Content: {text[:1000]}...
                """
                
                # 清理 metadata
                cleaned_doc_info = {}
                for key, value in doc_info.items():
                    if isinstance(value, list):
                        cleaned_doc_info[key] = ", ".join(map(str, value))
                    else:
                        cleaned_doc_info[key] = str(value)
                
                # 檢查並刪除現有文檔
                try:
                    existing_docs = self.collections["knowledge_docs"].get(
                        where={"doc_id": str(doc_id)}
                    )
                    if existing_docs and existing_docs['ids']:
                        self.logger.info(f"文檔 {doc_id} 已存在，先刪除舊記錄")
                        self.collections["knowledge_docs"].delete(
                            ids=existing_docs['ids']
                        )
                except Exception as e:
                    self.logger.warning(f"檢查文檔存在時發生錯誤: {str(e)}")
                
                # 生成向量
                doc_embedding = await self.ai_model.get_embedding(
                    doc_description,
                    collection_type="knowledge"
                )
                
                # 添加文檔主體
                self.collections["knowledge_docs"].add(
                    documents=[doc_description],
                    metadatas=[cleaned_doc_info],
                    embeddings=[doc_embedding.tolist()],
                    ids=[f"doc_{doc_id}"]
                )
                self.logger.info("文檔主體存儲成功")
                success_count += 1
                
            except Exception as e:
                self.logger.error(f"存儲文檔主體時發生錯誤: {str(e)}")
                error_count += 1
            
            # 存儲文檔分段
            try:
                self.logger.info(f"開始存儲 {len(chunks)} 個文檔分段")
                
                # 檢查並刪除現有分段
                try:
                    existing_chunks = self.collections["knowledge_chunks"].get(
                        where={"doc_id": str(doc_id)}
                    )
                    if existing_chunks and existing_chunks['ids']:
                        self.logger.info(f"刪除文檔 {doc_id} 的 {len(existing_chunks['ids'])} 個舊分段")
                        self.collections["knowledge_chunks"].delete(
                            ids=existing_chunks['ids']
                        )
                except Exception as e:
                    self.logger.warning(f"刪除舊分段時發生錯誤: {str(e)}")
                
                # 逐個處理分段
                for idx, doc in enumerate(documents):
                    try:
                        # 生成向量
                        chunk_embedding = await self.ai_model.get_embedding(
                            doc.page_content,
                            collection_type="knowledge"
                        )
                        
                        # 清理 metadata
                        cleaned_metadata = {}
                        for key, value in doc.metadata.items():
                            if isinstance(value, list):
                                cleaned_metadata[key] = ", ".join(map(str, value))
                            else:
                                cleaned_metadata[key] = str(value)
                        
                        # 添加分段
                        self.collections["knowledge_chunks"].add(
                            documents=[doc.page_content],
                            metadatas=[cleaned_metadata],
                            embeddings=[chunk_embedding.tolist()],
                            ids=[f"chunk_{doc_id}_{idx}"]
                        )
                        success_count += 1
                        self.logger.info(f"- 成功存儲第 {idx + 1} 個分段")
                        
                    except Exception as e:
                        self.logger.error(f"存儲分段 {idx + 1} 時發生錯誤: {str(e)}")
                        error_count += 1
                        continue
                
            except Exception as e:
                self.logger.error(f"存儲文檔分段時發生錯誤: {str(e)}")
                error_count += 1
                
            # 5. 更新文檔狀態
            total_success = success_count
            status = "completed" if error_count == 0 else "partial"
            await self.update_document_status(doc_id, role, status)
            self.logger.info(f"\n5. 文檔處理完成 (成功: {success_count}, 跳過: {skipped_count}, 失敗: {error_count})")
            
            return {
                "status": status,
                "message": f"文檔處理完成 (成功: {success_count}, 跳過: {skipped_count}, 失敗: {error_count})",
                "doc_id": doc_id,
                "chunks_count": len(chunks),
                "success_count": total_success,
                "error_count": error_count
            }
            
        except Exception as e:
            error_msg = f"處理文檔時發生錯誤: {str(e)}"
            self.logger.error(error_msg)
            self.logger.error(f"錯誤類型: {type(e).__name__}")
            
            # 更新文檔狀態和錯誤信息
            await self.update_document_status(
                doc_id=doc_id, 
                role=role, 
                status="error",
                error_msg=str(e)  # 添加錯誤信息
            )
            
            return {
                "status": "error",
                "message": error_msg,
                "doc_id": doc_id,
                "success_count": success_count,
                "error_count": error_count
            }

    async def update_document_status(self, doc_id: str, role: str, status: str, error_msg: str = None):
        """更新文檔狀態"""
        try:
            # 讀取角色文檔列表
            role_list_path = Path(__file__).parent.parent / "knowledge" / "metadata" / f"{role}_list.json"
            
            if not role_list_path.exists():
                self.logger.error(f"找不到角色文檔列表: {role_list_path}")
                return
                
            with open(role_list_path, "r", encoding="utf-8") as f:
                role_docs = json.load(f)
                
            # 更新文檔狀態
            for doc in role_docs.get("km_list", []):
                if doc["id"] == doc_id:
                    doc["status"] = status
                    doc["updated_at"] = datetime.now().isoformat()
                    if error_msg:
                        doc["error_msg"] = error_msg
                    break
                    
            # 保存更新後的列表
            with open(role_list_path, "w", encoding="utf-8") as f:
                json.dump(role_docs, f, ensure_ascii=False, indent=2)
                
        except Exception as e:
            self.logger.error(f"更新文檔狀態時發生錯誤: {str(e)}")
            raise

    async def search_similar_chunks(self, query: str, k: int = 5) -> List[Dict]:
        """搜索相似的文本片段"""
        try:
            self.logger.info(f"開始搜索文本: {query}")
            
            # 檢查集合是否存在
            if "knowledge_chunks" not in self.collections:
                self.logger.error("knowledge_chunks 集合不存在")
                return []
                
            try:
                # 生成查詢向量
                query_embedding = await self.ai_model.get_embedding(
                    query,
                    collection_type="knowledge"
                )
                
                if query_embedding is None:
                    self.logger.error("生成查詢向量失敗")
                    return []
                
                # 搜索文檔分段
                results = self.collections["knowledge_chunks"].query(
                    query_embeddings=[query_embedding.tolist()],
                    n_results=k,
                    include=["documents", "metadatas", "distances"]
                )
                
                # 檢查結果
                if not results or not results["documents"] or not results["documents"][0]:
                    self.logger.info("沒有找到相關文檔")
                    return []
                
                # 格式化結果
                similar_chunks = []
                for i in range(len(results["documents"][0])):
                    try:
                        chunk = {
                            "content": results["documents"][0][i],
                            "metadata": results["metadatas"][0][i],
                            "similarity_score": float(results["distances"][0][i])
                        }
                        similar_chunks.append(chunk)
                        self.logger.info(f"找到相關文檔 {i+1}: {chunk['content'][:100]}...")
                    except Exception as e:
                        self.logger.error(f"處理搜索結果 {i+1} 時發生錯誤: {str(e)}")
                        continue
                
                return similar_chunks
                
            except Exception as e:
                self.logger.error(f"執行向量搜索時發生錯誤: {str(e)}")
                return []
                
        except Exception as e:
            self.logger.error(f"搜索相似文本時發生錯誤: {str(e)}")
            return []

    async def _extract_text(self, doc_info: Dict) -> str:
        """從文檔中提取文本"""
        try:
            file_path = doc_info.get("file_path")
            source_type = doc_info.get("source_type")
            
            if not file_path or not source_type:
                raise ValueError("文檔路徑或類型不存在")
            
            if source_type.lower() != 'pdf':
                raise ValueError(f"不支持的文件類型: {source_type}")
            
            # 確保文件路徑存在
            if not os.path.exists(file_path):
                raise ValueError(f"文件不存在: {file_path}")
            
            self.logger.info(f"開始處理 PDF 文件: {file_path}")
            
            # 使用 PyPDF2 處理 PDF
            with open(file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                num_pages = len(reader.pages)
                self.logger.info(f"PDF 頁數: {num_pages}")
                
                # 提取每頁的文本
                page_texts = []
                for i in range(num_pages):
                    try:
                        page = reader.pages[i]
                        page_text = page.extract_text()
                        if page_text:
                            page_texts.append(page_text)
                        else:
                            self.logger.warning(f"頁面 {i+1} 沒有文本內容")
                    except Exception as e:
                        self.logger.error(f"處理頁面 {i+1} 時出錯: {str(e)}")
                        
                if not page_texts:
                    raise ValueError("無法從 PDF 提取文本內容")
                
                text = "\n\n".join(page_texts)
                self.logger.info(f"成功提取 PDF 文本，共 {len(page_texts)} 頁")
                return text
                
        except Exception as e:
            self.logger.error(f"提取文本時發生錯誤: {str(e)}")
            raise

    def _split_text(self, text: str) -> List[str]:
        """將文本分段"""
        try:
            # 簡單的分段策略：按段落分割
            chunks = [chunk.strip() for chunk in text.split('\n\n') if chunk.strip()]
            
            if not chunks:
                raise ValueError("文本分段失敗")
                
            self.logger.info(f"- 分段數量: {len(chunks)}")
            self.logger.info(f"- 第一段預覽: {chunks[0][:100]}...")
            
            return chunks
            
        except Exception as e:
            self.logger.error(f"文本分段時發生錯誤: {str(e)}")
            raise

    def _create_documents(self, chunks: List[str], doc_info: Dict) -> List[Document]:
        """創建文檔對象"""
        try:
            documents = []
            for i, chunk in enumerate(chunks):
                try:
                    # 處理標籤列表，將其轉換為字符串
                    tags = doc_info.get("tags", [])
                    if isinstance(tags, list):
                        tags = ", ".join(tags)
                    
                    # 創建 metadata 字典，確保所有值都是基本類型
                    metadata = {
                        "doc_id": str(doc_info["id"]),
                        "chunk_index": str(i),
                        "source_type": str(doc_info["source_type"]),
                        "file_path": str(doc_info["file_path"]),
                        "title": str(doc_info.get("title", "")),
                        "description": str(doc_info.get("description", "")),
                        "category": str(doc_info.get("category", "")),
                        "tags": tags,
                        "created_at": datetime.now().isoformat()
                    }
                    
                    # 創建文檔對象
                    doc = Document(
                        page_content=chunk,
                        metadata=metadata
                    )
                    documents.append(doc)
                    
                    if i % 10 == 0:  # 每處理10個文檔記錄一次日誌
                        self.logger.info(f"- 已創建 {i+1}/{len(chunks)} 個文檔對象")
                except Exception as e:
                    self.logger.error(f"創建第 {i+1} 個文檔對象時出錯: {str(e)}")
                    continue
            
            self.logger.info(f"- 成功創建 {len(documents)} 個文檔對象")
            return documents
            
        except Exception as e:
            self.logger.error(f"創建文檔對象時發生錯誤: {str(e)}")
            raise
