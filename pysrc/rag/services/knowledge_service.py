from pathlib import Path
from typing import List, Dict, Optional, Union
from datetime import datetime
import json
import shutil
import os
import asyncio
from .document_processor_service import DocumentProcessorService
from flask import current_app
from extensions import db

class DocumentProcessor:
    """文檔處理類：負責文檔的存儲和文本提取"""
    def __init__(self, base_path: str = "../knowledge"):
        # 使用相對路徑，相對於 services 目錄
        current_file = Path(__file__)
        self.base_path = (current_file.parent.parent / "knowledge").resolve()
        print(f"Document processor base path: {self.base_path}")  # 調試日誌
        
        # 確保必要的目錄存在
        self.base_path.mkdir(parents=True, exist_ok=True)
        (self.base_path / "documents").mkdir(parents=True, exist_ok=True)
        (self.base_path / "text").mkdir(parents=True, exist_ok=True)
        
        # 創建默認的角色目錄
        for role in ['admin', 'user', 'guest', 'default']:
            (self.base_path / "documents" / role).mkdir(parents=True, exist_ok=True)

    async def save_document(self, doc_id: str, file_data: Union[bytes, str], source_type: str, original_name: str, role: str = 'default') -> Dict:
        """保存文檔"""
        try:
            # 使用 role 作為目錄
            role_dir = self.base_path / "documents" / role
            role_dir.mkdir(parents=True, exist_ok=True)
            
            # 直接在角色目錄下保存文件，使用 doc_id 作為前綴避免文件名衝突
            file_name = f"{doc_id}_{original_name}"
            file_path = role_dir / file_name
            print(f"Saving file to: {file_path}")  # 調試日誌
            
            try:
                # 二進制寫入
                with open(file_path, "wb") as f:
                    if isinstance(file_data, str):
                        f.write(file_data.encode('utf-8'))
                    else:
                        f.write(file_data)
                print(f"File saved successfully: {file_path}")  # 調試日誌
            except Exception as e:
                print(f"Error saving file: {str(e)}")  # 調試日誌
                raise
                    
            return {
                "file_path": str(file_path),
                "status": "success"
            }
        except Exception as e:
            print(f"Error in save_document: {str(e)}")  # 調試日誌
            return {
                "status": "error",
                "error": str(e)
            }
            
    async def extract_text(self, doc_id: str, source_type: str) -> Dict:
        """提取文本"""
        try:
            # 創建文本存儲目錄
            text_dir = self.base_path / "text" / doc_id
            text_dir.mkdir(parents=True, exist_ok=True)
            
            if source_type == "pdf":
                # PDF文本提取邏輯
                pass
            else:
                # URL文本提取邏輯
                pass
                
            return {
                "text_path": str(text_dir / "full.txt"),
                "status": "success"
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }

class MetadataManager:
    """元數據管理類：負責文檔元數據的管理"""
    def __init__(self, base_path: str = "../knowledge"):
        # 使用相對路徑，相對於 services 目錄
        current_file = Path(__file__)
        self.base_path = (current_file.parent.parent / "knowledge").resolve()
        print(f"Metadata manager base path: {self.base_path}")  # 調試日誌
            
        # 確保必要的目錄存在
        self.base_path.mkdir(parents=True, exist_ok=True)
        (self.base_path / "metadata").mkdir(parents=True, exist_ok=True)

    async def create_metadata(self, doc_id: str, doc_info: Dict) -> Dict:
        """創建文檔元數據"""
        try:
            # 獲取角色
            role = doc_info.get("role", "default")
            role_list_path = self.base_path / "metadata" / f"{role}_list.json"
            
            try:
                # 讀取或創建角色文檔列表
                if role_list_path.exists():
                    with open(role_list_path, "r", encoding="utf-8") as f:
                        role_docs = json.load(f)
                else:
                    role_docs = {
                        "role": role,
                        "user_id": doc_info.get("user_id", "1"),
                        "catalog": doc_info.get("catalog", ""),
                        "km_list": []
                    }

                # 創建新文檔記錄
                new_doc = {
                    "id": doc_id,
                    "title": doc_info["title"],
                    "description": doc_info["description"],
                    "category": doc_info.get("category", ""),
                    "source_type": doc_info["source_type"],
                    "original_name": doc_info.get("original_name", ""),
                    "created_at": datetime.now().isoformat(),
                    "updated_at": datetime.now().isoformat(),
                    "status": "processing",
                    "tags": doc_info.get("tags", [])
                }

                # 檢查是否已存在相同ID的文檔
                role_docs["km_list"] = [doc for doc in role_docs["km_list"] if doc["id"] != doc_id]
                role_docs["km_list"].append(new_doc)
                role_docs["catalog"] = doc_info.get("catalog", role_docs.get("catalog", ""))
                role_docs["user_id"] = doc_info.get("user_id", role_docs.get("user_id", "1"))

                # 保存更新後的角色文檔列表
                with open(role_list_path, "w", encoding="utf-8") as f:
                    json.dump(role_docs, f, ensure_ascii=False, indent=2)

                return {"status": "success", "metadata": role_docs}

            except Exception as e:
                print(f"更新角色文檔列表失敗: {e}")
                raise

        except Exception as e:
            return {"status": "error", "error": str(e)}

class KnowledgeService:
    """知識庫服務主類"""
    def __init__(self, base_path: str = "../knowledge"):
        # 使用相對路徑，相對於 services 目錄
        current_file = Path(__file__)
        self.base_path = (current_file.parent.parent / "knowledge").resolve()
        print(f"Knowledge service base path: {self.base_path}")  # 調試日誌
            
        self.doc_processor = DocumentProcessor(str(self.base_path))
        self.meta_manager = MetadataManager(str(self.base_path))
        self.document_processor_service = DocumentProcessorService()
        
        # 確保基礎目錄存在
        self.base_path.mkdir(parents=True, exist_ok=True)

    async def add_document(
        self,
        title: str,
        description: str,
        source_type: str,
        source: Union[bytes, str],
        category: Optional[str] = None,
        tags: Optional[List[str]] = None,
        original_name: Optional[str] = None,
        role: str = 'default',
        user_id: str = '1',
        catalog: str = ''
    ) -> Dict:
        """添加新文檔"""
        try:
            print(f"Adding document: {title}, type: {source_type}, role: {role}")  # 調試日誌
            print(f"Current working directory: {os.getcwd()}")  # 調試日誌
            print(f"File will be saved in: {self.base_path}")  # 調試日誌
            
            # 生成文檔ID
            doc_id = self._generate_id()
            print(f"Generated doc_id: {doc_id}")  # 調試日誌
            
            # 1. 保存文檔
            doc_result = await self.doc_processor.save_document(
                doc_id, 
                source, 
                source_type,
                original_name or f"document.{source_type}",
                role
            )
            if doc_result["status"] == "error":
                raise Exception(doc_result["error"])
                
            # 2. 創建元數據
            meta_result = await self.meta_manager.create_metadata(
                doc_id,
                {
                    "title": title,
                    "description": description,
                    "source_type": source_type,
                    "category": category or "",
                    "tags": tags,
                    "original_name": original_name,
                    "file_path": doc_result["file_path"],
                    "role": role,
                    "user_id": user_id,
                    "catalog": catalog
                }
            )
            if meta_result["status"] == "error":
                raise Exception(meta_result["error"])
            
            print(f"Document saved successfully: {doc_id}")  # 調試日誌
            
            # 3. 異步觸發文檔處理
            asyncio.create_task(self._process_document(doc_id, role))
            
            return {
                "status": "success",
                "doc_id": doc_id,
                "metadata": meta_result["metadata"]
            }
            
        except Exception as e:
            print(f"Error in add_document: {str(e)}")  # 調試日誌
            # 清理失敗的文檔
            await self._cleanup_failed_document(doc_id, role)
            return {
                "status": "error",
                "error": str(e)
            }

    async def _process_document(self, doc_id: str, role: str):
        """異步處理文檔"""
        try:
            print(f"Starting document processing: {doc_id}")  # 調試日誌
            
            # 獲取文檔信息
            doc_info = await self.get_document(doc_id)
            if doc_info["status"] != "success":
                raise Exception("無法獲取文檔信息")
                
            result = await self.document_processor_service.process_document(
                doc_id, 
                role,
                doc_info["document"]
            )
            print(f"Document processing completed: {result}")  # 調試日誌
        except Exception as e:
            print(f"Error processing document {doc_id}: {str(e)}")  # 調試日誌
            # 更新文檔狀態為錯誤
            await self.document_processor_service.update_document_status(
                doc_id, 
                role, 
                "error",
                str(e)
            )

    async def get_document(self, doc_id: str) -> Dict:
        """根據ID獲取文檔信息"""
        try:
            # 遍歷所有角色目錄尋找文檔
            metadata_dir = self.base_path / "metadata"
            if not metadata_dir.exists():
                return {"status": "error", "error": "metadata 目錄不存在"}

            # 遍歷所有角色文件
            for role_file in metadata_dir.glob("*_list.json"):
                try:
                    with open(role_file, "r", encoding="utf-8") as f:
                        role_docs = json.load(f)
                        # 在角色文檔列表中查找指定ID的文檔
                        for doc in role_docs.get("km_list", []):
                            if doc["id"] == doc_id:
                                # 找到文檔後，添加文件路徑
                                role = role_docs["role"]
                                doc["file_path"] = str(self.base_path / "documents" / role / f"{doc_id}_{doc['original_name']}")
                                # 確保返回的是字典格式
                                return {
                                    "status": "success",
                                    "document": doc
                                }
                except Exception as e:
                    print(f"讀取角色文件 {role_file} 時出錯: {str(e)}")
                    continue

            return {"status": "error", "error": "文檔不存在"}
        except Exception as e:
            print(f"獲取文檔信息時出錯: {str(e)}")
            return {"status": "error", "error": str(e)}

    async def search_documents(
        self,
        query: Optional[str] = None,
        category: Optional[str] = None,
        tags: Optional[List[str]] = None,
        source_type: Optional[str] = None,
        status: Optional[str] = None,
        role: str = 'default'
    ) -> Dict:
        """搜索文檔"""
        try:
            results = []
            
            # 1. 首先進行向量搜索
            if query:
                try:
                    # 使用 DocumentProcessorService 的向量搜索
                    vector_results = await self.document_processor_service.search_similar_chunks(query)
                    if vector_results:
                        # 收集所有相關文檔的ID
                        doc_ids = set()
                        for chunk in vector_results:
                            if 'doc_id' in chunk['metadata']:
                                doc_ids.add(chunk['metadata']['doc_id'])
                        
                        # 讀取角色文檔列表
                        role_list_path = self.base_path / "metadata" / f"{role}_list.json"
                        if role_list_path.exists():
                            with open(role_list_path, "r", encoding="utf-8") as f:
                                role_docs = json.load(f)
                                
                            # 找到對應的完整文檔信息
                            for doc in role_docs.get("km_list", []):
                                if doc["id"] in doc_ids:
                                    # 添加相關度信息
                                    doc["search_type"] = "vector"
                                    results.append(doc)
                except Exception as e:
                    print(f"向量搜索時出錯: {str(e)}")
            
            # 2. 然後進行元數據搜索
            try:
                role_list_path = self.base_path / "metadata" / f"{role}_list.json"
                if role_list_path.exists():
                    with open(role_list_path, "r", encoding="utf-8") as f:
                        role_docs = json.load(f)
                        
                    for doc in role_docs.get("km_list", []):
                        # 檢查是否已經在結果中
                        if any(r["id"] == doc["id"] for r in results):
                            continue
                            
                        # 根據條件過濾
                        if query and (
                            query.lower() in doc["title"].lower() or
                            query.lower() in doc.get("description", "").lower()
                        ):
                            doc["search_type"] = "metadata"
                            results.append(doc)
                            continue
                            
                        # 其他過濾條件
                        if category and doc.get("category") != category:
                            continue
                        if source_type and doc["source_type"] != source_type:
                            continue
                        if status and doc["status"] != status:
                            continue
                        if tags:
                            doc_tags = doc.get("tags", [])
                            if not all(tag in doc_tags for tag in tags):
                                continue
                                
                        # 如果通過了所有過濾條件且不是通過query匹配的
                        if not query:
                            doc["search_type"] = "filter"
                            results.append(doc)
            except Exception as e:
                print(f"元數據搜索時出錯: {str(e)}")
            
            # 對結果進行排序（向量搜索結果優先）
            results.sort(key=lambda x: (
                0 if x.get("search_type") == "vector" else
                1 if x.get("search_type") == "metadata" else 2
            ))
            
            return {
                "status": "success",
                "total": len(results),
                "documents": results,
                "role": role,
                "catalog": role_docs.get("catalog", "") if "role_docs" in locals() else ""
            }
        except Exception as e:
            print(f"搜索文檔時出錯: {str(e)}")
            return {"status": "error", "error": str(e)}

    def _get_document_tags(self, doc_id: str) -> List[str]:
        """獲取文檔的標籤"""
        tags_path = self.base_path / "metadata" / doc_id / "tags.json"
        if not tags_path.exists():
            return []
        
        with open(tags_path, "r", encoding="utf-8") as f:
            tags_info = json.load(f)
        return [tag["name"] for tag in tags_info["tags"]]

    async def update_document(
        self,
        doc_id: str,
        title: Optional[str] = None,
        description: Optional[str] = None,
        category: Optional[str] = None,
        tags: Optional[List[str]] = None,
        status: Optional[str] = None
    ) -> Dict:
        """更新文檔信息"""
        try:
            meta_path = self.base_path / "metadata" / doc_id / "info.json"
            if not meta_path.exists():
                return {"status": "error", "error": "文檔不存在"}

            # 讀取當前信息
            with open(meta_path, "r", encoding="utf-8") as f:
                doc_info = json.load(f)

            # 更新信息
            if title:
                doc_info["title"] = title
            if description:
                doc_info["description"] = description
            if category:
                doc_info["category"] = category
            if status:
                doc_info["status"] = status
            
            doc_info["updated_at"] = datetime.now().isoformat()

            # 保存更新後的信息
            with open(meta_path, "w", encoding="utf-8") as f:
                json.dump(doc_info, f, ensure_ascii=False, indent=2)

            # 更新標籤
            if tags is not None:
                tags_path = self.base_path / "metadata" / doc_id / "tags.json"
                tags_data = {
                    "updated_at": datetime.now().isoformat(),
                    "tags": [{"name": tag, "added_at": datetime.now().isoformat()} 
                            for tag in tags]
                }
                with open(tags_path, "w", encoding="utf-8") as f:
                    json.dump(tags_data, f, ensure_ascii=False, indent=2)

            # 更新文檔列表
            await self.meta_manager.update_doc_list(doc_info)

            return {"status": "success", "document": doc_info}
        except Exception as e:
            return {"status": "error", "error": str(e)}

    async def delete_document(self, doc_id: str) -> Dict:
        """刪除文檔"""
        try:
            # 檢查文檔是否存在
            meta_path = self.base_path / "metadata" / doc_id / "info.json"
            if not meta_path.exists():
                return {"status": "error", "error": "文檔不存在"}

            # 讀取文檔信息以獲取source_type
            with open(meta_path, "r", encoding="utf-8") as f:
                doc_info = json.load(f)

            # 刪除所有相關文件和目錄
            await self._cleanup_failed_document(doc_id)

            # 從文檔列表中移除
            with open(self.meta_manager.doc_list_path, "r", encoding="utf-8") as f:
                doc_list = json.load(f)
            
            doc_list["documents"] = [doc for doc in doc_list["documents"] if doc["id"] != doc_id]
            doc_list["total_documents"] = len(doc_list["documents"])
            doc_list["last_updated"] = datetime.now().isoformat()

            with open(self.meta_manager.doc_list_path, "w", encoding="utf-8") as f:
                json.dump(doc_list, f, ensure_ascii=False, indent=2)

            return {"status": "success", "message": "文檔已成功刪除"}
        except Exception as e:
            return {"status": "error", "error": str(e)}

    async def get_document_status(self, doc_id: str) -> Dict:
        """獲取文檔處理狀態"""
        try:
            # 遍歷所有角色目錄尋找文檔
            metadata_dir = self.base_path / "metadata"
            if not metadata_dir.exists():
                return {"status": "error", "error": "metadata 目錄不存在"}

            # 遍歷所有角色文件
            for role_file in metadata_dir.glob("*_list.json"):
                try:
                    with open(role_file, "r", encoding="utf-8") as f:
                        role_docs = json.load(f)
                        # 在角色文檔列表中查找指定ID的文檔
                        for doc in role_docs.get("km_list", []):
                            if doc["id"] == doc_id:
                                return {
                                    "status": "success",
                                    "doc_id": doc_id,
                                    "processing_status": doc["status"],
                                    "last_updated": doc["updated_at"]
                                }
                except Exception as e:
                    print(f"讀取角色文件 {role_file} 時出錯: {str(e)}")
                    continue

            return {"status": "error", "error": "文檔不存在"}
        except Exception as e:
            print(f"獲取文檔狀態時出錯: {str(e)}")
            return {"status": "error", "error": str(e)}
            
    def _generate_id(self) -> str:
        """生成唯一文檔ID"""
        return f"doc_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
    async def _cleanup_failed_document(self, doc_id: str, role: str = 'default'):
        """清理失敗的文檔"""
        try:
            # 清理文檔文件
            doc_paths = [
                self.base_path / "documents" / role / f"{doc_id}_*",  # 使用通配符匹配文件
                self.base_path / "text" / doc_id,
                self.base_path / "metadata" / doc_id
            ]
            
            for path in doc_paths:
                if isinstance(path, str) and '*' in path:
                    # 處理通配符路徑
                    import glob
                    for p in glob.glob(str(path)):
                        if os.path.exists(p):
                            if os.path.isdir(p):
                                shutil.rmtree(p)
                            else:
                                os.remove(p)
                elif path.exists():
                    if path.is_dir():
                        shutil.rmtree(path)
                    else:
                        path.unlink()
                        
        except Exception as e:
            print(f"清理失敗文檔時發生錯誤: {str(e)}")
