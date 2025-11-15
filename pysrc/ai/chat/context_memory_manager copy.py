import asyncio
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
import json
from pathlib import Path
import time
import os

# LangChain 兼容性導入
try:
    from langchain.schema import Document
    from langchain.text_splitter import RecursiveCharacterTextSplitter
    from langchain_community.embeddings import OpenAIEmbeddings
    from langchain_community.vectorstores import Chroma
    LANGCHAIN_AVAILABLE = True
except ImportError:
    try:
        from langchain_core.documents import Document
        from langchain_text_splitters import RecursiveCharacterTextSplitter
        from langchain_openai import OpenAIEmbeddings
        from langchain_chroma import Chroma
        LANGCHAIN_AVAILABLE = True
    except ImportError:
        LANGCHAIN_AVAILABLE = False
        print("警告: LangChain 未安裝，將使用簡化模式")

# 向量數據庫導入
try:
    from vector.vectorService import MLModel
    VECTOR_DB_AVAILABLE = True
except ImportError:
    VECTOR_DB_AVAILABLE = False
    print("警告: 向量數據庫模組不可用")

# AI模型導入
try:
    from ..core.ai_model import AIModel
    AI_MODEL_AVAILABLE = True
except ImportError:
    AI_MODEL_AVAILABLE = False
    print("警告: AI模型模組不可用")

# Task 系統導入
try:
    import sys
    # 添加 task 模組路徑
    task_path = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'task')
    if task_path not in sys.path:
        sys.path.append(task_path)
    
    from task.core.task_manager import task_manager
    TASK_SYSTEM_AVAILABLE = True
    logger = logging.getLogger(__name__)
    logger.info("Task 系統導入成功")
except ImportError as e:
    TASK_SYSTEM_AVAILABLE = False
    logger = logging.getLogger(__name__)
    logger.warning(f"Task 系統導入失敗: {e}")

logger = logging.getLogger(__name__)

class ContextMemoryManager:
    """上下文記憶管理器 - 支持 LangChain 和簡化模式"""
    
    def __init__(self, config=None):
        self.processing_queue = asyncio.Queue()
        self.is_running = False
        self.config = config  # 新增: 支援 config 注入
        
        # 延遲初始化向量數據庫
        self.vector_db = None
        self._vector_db_initialized = False
        
        # 延遲初始化AI模型
        self.ai_model = None
        self._ai_model_initialized = False
        
        # 初始化歷史記錄目錄 - 使用絕對路徑
        self.history_dir = Path(__file__).parent.parent / "data" / "history"
        self.history_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"歷史記錄目錄: {self.history_dir}")
        
    def _get_user_history_path(self, user_id: str) -> Path:
        """獲取用戶歷史記錄文件路徑"""
        return self.history_dir / f"{user_id}.json"
        
    async def save_message(self, user_id: str, room_id: str, role: str, content: str, tags: List[str] = None, status: str = "pending"):
        """儲存單條消息到用戶歷史記錄"""
        try:
            # 檢查內容是否為空或無效
            if not content or not content.strip():
                logger.warning(f"跳過儲存空內容消息: user_id={user_id}, role={role}")
                return
            
            history_file = self._get_user_history_path(user_id)
            
            # 讀取現有記錄或創建新記錄
            if history_file.exists() and history_file.stat().st_size > 0:
                try:
                    with open(history_file, 'r', encoding='utf-8') as f:
                        existing_data = json.load(f)
                    
                    # 檢查是否為舊格式（room_id 為 key 的格式）
                    if isinstance(existing_data, dict) and any(isinstance(v, dict) and 'messages' in v for v in existing_data.values()):
                        # 舊格式，轉換為新格式
                        logger.info(f"檢測到舊格式文件，正在轉換為 ICM 格式")
                        history_data = self._convert_old_format_to_icm(existing_data, room_id)
                    else:
                        # 新格式（ICM 格式）
                        history_data = existing_data
                        
                except (json.JSONDecodeError, FileNotFoundError):
                    logger.warning(f"文件 {history_file} 格式錯誤或為空，創建新的歷史記錄")
                    history_data = {
                        "room_id": room_id,
                        "messages": []
                    }
            else:
                history_data = {
                    "room_id": room_id,
                    "messages": []
                }
            
            # 進行語義分析
            logger.info(f"開始語義分析: {user_id} - {role}")
            semantic_analysis = await self.analyze_semantics_async(
                content=content,
                role=role
            )
            
            # 合併標籤
            base_tags = tags or []
            semantic_tags = semantic_analysis.get('tags', [])
            combined_tags = list(set(base_tags + semantic_tags))
            
            # 創建新消息記錄
            new_message = {
                "timestamp": datetime.now().isoformat(),
                "role": role,  # "user" 或 "ai"
                "content": content,
                "tags": combined_tags,
                "status": status,  # "pending", "processing", "vectorized", "completed", "error"
                "vectorized": False,  # 是否已向量化
                "vector_id": None,  # 向量化後的ID
                "metadata": {
                    "semantic_analysis": semantic_analysis,
                    "analyzed_at": datetime.now().isoformat()
                }  # 額外的元數據
            }
            
            # 添加消息到記錄
            history_data["messages"].append(new_message)
            
            # 寫入文件
            with open(history_file, 'w', encoding='utf-8') as f:
                json.dump(history_data, f, ensure_ascii=False, indent=2)
                
            logger.info(f"已儲存消息到 {history_file}")
            logger.info(f"語義標籤: {combined_tags}")
            
        except Exception as e:
            logger.error(f"儲存消息時發生錯誤: {str(e)}")
            raise
            
    async def get_recent_messages(self, user_id: str, limit: int = 15) -> List[Dict]:
        """提取最近15筆記錄"""
        try:
            history_file = self._get_user_history_path(user_id)
            
            if not history_file.exists() or history_file.stat().st_size == 0:
                return []
                
            try:
                with open(history_file, 'r', encoding='utf-8') as f:
                    history_data = json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                logger.warning(f"文件 {history_file} 格式錯誤，返回空列表")
                return []
                
            messages = history_data.get("messages", [])
            # 返回最近的limit筆記錄
            return messages[-limit:] if len(messages) > limit else messages
            
        except Exception as e:
            logger.error(f"讀取最近消息時發生錯誤: {str(e)}")
            return []
            
    async def get_user_history(self, user_id: str) -> Optional[Dict]:
        """獲取用戶完整歷史記錄"""
        try:
            history_file = self._get_user_history_path(user_id)
            
            if not history_file.exists() or history_file.stat().st_size == 0:
                return None
                
            try:
                with open(history_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                logger.warning(f"文件 {history_file} 格式錯誤，返回 None")
                return None
                
        except Exception as e:
            logger.error(f"讀取用戶歷史記錄時發生錯誤: {str(e)}")
            return None
        
    async def update_message_status(self, user_id: str, message_index: int, status: str, vector_id: str = None, metadata: Dict = None):
        """更新消息狀態"""
        try:
            history_file = self._get_user_history_path(user_id)
            
            if not history_file.exists() or history_file.stat().st_size == 0:
                logger.warning(f"用戶歷史記錄文件不存在或為空: {history_file}")
                return
                
            try:
                with open(history_file, 'r', encoding='utf-8') as f:
                    history_data = json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                logger.warning(f"文件 {history_file} 格式錯誤，無法更新狀態")
                return
                
            messages = history_data.get("messages", [])
            if 0 <= message_index < len(messages):
                messages[message_index]["status"] = status
                if vector_id:
                    messages[message_index]["vectorized"] = True
                    messages[message_index]["vector_id"] = vector_id
                if metadata:
                    messages[message_index]["metadata"].update(metadata)
                    
                # 寫入更新後的文件
                with open(history_file, 'w', encoding='utf-8') as f:
                    json.dump(history_data, f, ensure_ascii=False, indent=2)
                    
                logger.info(f"已更新消息狀態: user_id={user_id} - 索引{message_index} - 狀態{status}")
            else:
                logger.warning(f"消息索引超出範圍: {message_index}")
                
        except Exception as e:
            logger.error(f"更新消息狀態時發生錯誤: {str(e)}")
            
    async def get_unvectorized_messages(self, user_id: str) -> List[Dict]:
        """獲取未向量化的消息"""
        try:
            history_file = self._get_user_history_path(user_id)
            
            if not history_file.exists() or history_file.stat().st_size == 0:
                return []
                
            try:
                with open(history_file, 'r', encoding='utf-8') as f:
                    history_data = json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                logger.warning(f"文件 {history_file} 格式錯誤，返回空列表")
                return []
                
            messages = history_data.get("messages", [])
            # 返回未向量化的消息
            unvectorized = []
            for i, msg in enumerate(messages):
                if not msg.get("vectorized", False) and msg.get("status") != "error":
                    msg["index"] = i  # 添加索引以便後續更新
                    unvectorized.append(msg)
                    
            return unvectorized
            
        except Exception as e:
            logger.error(f"獲取未向量化消息時發生錯誤: {str(e)}")
            return []
        
    async def _init_vector_db(self):
        """延遲初始化向量數據庫"""
        if self._vector_db_initialized:
            return
            
        try:
            if VECTOR_DB_AVAILABLE and LANGCHAIN_AVAILABLE:
                self.vector_db = MLModel(vector_db_name="vectorDB")  # 使用現有的數據庫
                self._init_collections()
                logger.info("向量數據庫初始化成功")
                self._vector_db_initialized = True
            else:
                logger.info("向量數據庫不可用，將使用簡化模式")
        except Exception as e:
            logger.warning(f"向量數據庫初始化失敗: {e}")
            logger.info("將使用簡化模式")
        
    def _init_collections(self):
        """初始化对话上下文相关的集合"""
        if not self.vector_db:
            return
            
        try:
            # 確保必要的集合存在
            collections_config = {
                "chat_contexts": {
                    "name_zh": "对话上下文",
                    "name_en": "Chat Contexts",
                    "description": "存储对话的上下文信息"
                },
                "chat_archives": {
                    "name_zh": "对话归档",
                    "name_en": "Chat Archives",
                    "description": "存储对话的归档信息"
                }
            }
            
            # 初始化集合
            for name, metadata in collections_config.items():
                if name not in self.vector_db.collections:
                    self.vector_db.client.get_or_create_collection(
                        name=name,
                        embedding_function=self.vector_db.embedding_function,
                        metadata=metadata
                    )
                    self.vector_db.collections[name] = self.vector_db.client.get_collection(name)
            
        except Exception as e:
            logger.error(f"初始化集合时发生错误: {str(e)}")
            raise

    async def _ensure_user_collection(self, user_id: str):
        """確保用戶集合存在，若不存在則自動建立"""
        collection_name = f"user_{user_id}_messages"
        try:
            # 初始化向量數據庫
            await self._init_vector_db()
            if not self.vector_db:
                logger.error("向量數據庫初始化失敗")
                return None
            
            # 先檢查 vector_db.collections
            if hasattr(self.vector_db, 'collections') and collection_name in self.vector_db.collections:
                return self.vector_db.collections[collection_name]
            
            # 嘗試從 DB 取得或建立
            if hasattr(self.vector_db, 'client'):
                try:
                    collection = self.vector_db.client.get_or_create_collection(
                        name=collection_name,
                        embedding_function=self.vector_db.embedding_function,
                        metadata={"user_id": user_id, "desc": "user message collection"}
                    )
                    # 添加到 vector_db.collections
                    if hasattr(self.vector_db, 'collections'):
                        self.vector_db.collections[collection_name] = collection
                    logger.info(f"成功創建用戶集合: {collection_name}")
                    return collection
                except Exception as e:
                    logger.error(f"建立用戶集合 {collection_name} 失敗: {e}")
                    import traceback
                    logger.error(f"異常堆疊: {traceback.format_exc()}")
                    return None
            
            logger.error(f"無法建立或取得用戶集合: {collection_name}")
            return None
        except Exception as e:
            logger.error(f"_ensure_user_collection 發生異常: {e}")
            import traceback
            logger.error(f"異常堆疊: {traceback.format_exc()}")
            return None

    async def vectorize_message(self, user_id: str, message_index: int, message_data: Dict) -> bool:
        """向量化單條消息"""
        try:
            logger.info(f"開始向量化消息: user_id={user_id}, index={message_index}")
            
            # 檢查內容
            content = message_data.get("content", "")
            if not content or not content.strip():
                logger.warning(f"跳過空內容消息: user_id={user_id}, index={message_index}")
                return False
            
            # 確保用戶集合存在
            collection = await self._ensure_user_collection(user_id)
            if not collection:
                logger.error(f"無法建立用戶集合: user_{user_id}_messages")
                return False
            
            # 生成向量ID
            timestamp = int(time.time())
            vector_id = f"vec_{user_id}_{message_index}_{timestamp}"
            
            # 準備元數據，將所有 list 轉為逗號分隔字串
            def safe_str(val):
                if isinstance(val, list):
                    return ",".join(str(x) for x in val)
                return val if val is None or isinstance(val, (str, int, float, bool)) else str(val)
            
            metadata = {
                "user_id": user_id,
                "message_index": message_index,
                "role": message_data.get("role", "unknown"),
                "timestamp": message_data.get("timestamp", ""),
                "vector_id": vector_id,
                "tags": safe_str(message_data.get("tags", [])),
            }
            # 處理語義分析欄位
            semantic = message_data.get("metadata", {}).get("semantic_analysis", {})
            for k, v in semantic.items():
                metadata[f"semantic_{k}"] = safe_str(v)
            
            # 添加到向量數據庫
            try:
                collection.add(
                    documents=[content],
                    metadatas=[metadata],
                    ids=[vector_id]
                )
                logger.info(f"消息已添加到向量數據庫: {vector_id}")
            except Exception as e:
                logger.error(f"添加到向量數據庫失敗: {e}")
                return False
            
            # 更新JSON文件中的消息狀態
            try:
                await self.update_message_status(
                    user_id=user_id,
                    message_index=message_index,
                    status="vectorized",
                    vector_id=vector_id,
                    metadata={"vectorized_at": datetime.now().isoformat()}
                )
                logger.info(f"消息狀態已更新: user_id={user_id}, index={message_index}")
            except Exception as e:
                logger.error(f"更新消息狀態失敗: {e}")
                return False
            
            return True
        except Exception as e:
            logger.error(f"vectorize_message 發生異常: {e}")
            return False

    async def process_unvectorized_messages(self, user_id: str):
        """處理用戶所有未向量化的消息"""
        try:
            logger.info(f"開始處理用戶 {user_id} 的未向量化消息")
            
            # 獲取未向量化的消息
            unvectorized_messages = await self.get_unvectorized_messages(user_id)
            if not unvectorized_messages:
                logger.info(f"用戶 {user_id} 沒有未向量化的消息")
                return
            
            logger.info(f"找到 {len(unvectorized_messages)} 條未向量化消息")
            
            # 確保用戶集合存在
            collection = await self._ensure_user_collection(user_id)
            if not collection:
                logger.error(f"無法建立用戶集合: user_{user_id}_messages")
                return
            
            # 逐條向量化
            for message_data in unvectorized_messages:
                try:
                    message_index = message_data.get("index")
                    if message_index is None:
                        logger.error(f"消息缺少 index: {message_data}")
                        continue
                    
                    logger.info(f"開始向量化消息 {message_index}")
                    success = await self.vectorize_message(user_id, message_index, message_data)
                    if success:
                        logger.info(f"消息 {message_index} 向量化成功")
                    else:
                        logger.error(f"消息 {message_index} 向量化失敗")
                except Exception as e:
                    logger.error(f"向量化消息 {message_data.get('index')} 時發生異常: {e}")
            
            logger.info(f"用戶 {user_id} 的向量化處理完成")
        except Exception as e:
            logger.error(f"process_unvectorized_messages 發生異常: {e}")

    async def _process_queue(self):
        """处理队列中的任务"""
        logger.info("開始處理隊列任務")
        while self.is_running:
            try:
                task = await asyncio.wait_for(self.processing_queue.get(), timeout=1.0)
                if task is None:  # 结束信号
                    logger.info("收到結束信號，停止處理隊列")
                    break
                
                # 修正：task 是元組 (task_type, data)
                if isinstance(task, tuple) and len(task) == 2:
                    task_type, data = task
                else:
                    logger.error(f"無效的任務格式: {task}")
                    continue
                
                logger.info(f"處理任務: type={task_type}, data={data}")
                
                try:
                    if task_type == "archive":
                        await self._archive_conversation(data)
                    elif task_type == "context":
                        await self._update_context(data)
                    elif task_type == "save_message":
                        logger.info(f"開始儲存消息: user_id={data.get('user_id')}, role={data.get('role')}, content_length={len(data.get('content', ''))}")
                        await self.save_message(
                            user_id=data["user_id"],
                            room_id=data["room_id"],
                            role=data["role"],
                            content=data["content"],
                            tags=data.get("tags", []),
                            status=data.get("status", "pending")
                        )
                        logger.info(f"消息儲存完成: user_id={data.get('user_id')}, role={data.get('role')}")
                    elif task_type == "vectorize_user_messages":
                        await self.process_unvectorized_messages(data["user_id"])
                    elif task_type == "vectorize_message":
                        await self.vectorize_message(
                            user_id=data["user_id"],
                            message_index=data["message_index"],
                            message_data=data["message_data"]
                        )
                    else:
                        logger.warning(f"未知任務類型: {task_type}")
                        
                except Exception as task_error:
                    logger.error(f"處理任務 {task_type} 時發生錯誤: {str(task_error)}")
                    import traceback
                    logger.error(f"任務錯誤堆疊追蹤: {traceback.format_exc()}")
                    # 繼續處理下一個任務，不中斷隊列
                
                self.processing_queue.task_done()
                logger.info(f"任務處理完成: type={task_type}")
                
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                logger.error(f"处理队列任务失败: {str(e)}")
                import traceback
                logger.error(f"隊列處理錯誤堆疊追蹤: {traceback.format_exc()}")
                
                if not self.processing_queue.empty():
                    try:
                        self.processing_queue.task_done()
                    except Exception as done_error:
                        logger.error(f"標記任務完成失敗: {str(done_error)}")
        
        logger.info("隊列處理循環結束")

    async def start_processing(self):
        """啟動處理隊列"""
        logger.info("準備啟動上下文記憶管理器處理隊列")
        self.is_running = True
        # 創建並啟動處理任務
        processing_task = asyncio.create_task(self._process_queue())
        logger.info("上下文記憶管理器處理隊列已啟動")
        return processing_task
        
    async def stop_processing(self):
        """停止处理队列"""
        if self.is_running:
            await self.processing_queue.put(None)
            self.is_running = False

    async def _archive_conversation(self, data: Dict):
        """归档对话内容"""
        await self._init_vector_db()
        
        if not self.vector_db:
            return
            
        try:
            conversation_id = data["conversation_id"]
            role = data["role"]
            messages = data["messages"]
            analysis = data.get("analysis", {})
            
            # 构建归档描述
            archive_description = f"""
            对话ID: {conversation_id}
            角色: {role}
            时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            主题: {json.dumps(analysis.get('topics', []), ensure_ascii=False)}
            实体: {json.dumps(analysis.get('entities', []), ensure_ascii=False)}
            标签: {json.dumps(analysis.get('tags', []), ensure_ascii=False)}
            总结: {analysis.get('summary', '')}
            """
            
            # 构建元数据
            metadata = {
                "conversation_id": conversation_id,
                "role": role,
                "timestamp": datetime.now().isoformat(),
                "topics": json.dumps(analysis.get('topics', [])),
                "entities": json.dumps(analysis.get('entities', [])),
                "tags": json.dumps(analysis.get('tags', [])),
                "participants": json.dumps(data.get('participants', {}))
            }
            
            # 存储到向量数据库
            if "chat_archives" in self.vector_db.collections:
                self.vector_db.collections["chat_archives"].add(
                    documents=[archive_description],
                    metadatas=[metadata],
                    ids=[f"archive_{conversation_id}"]
                )
                
        except Exception as e:
            logger.error(f"归档对话内容时发生错误: {str(e)}")

    async def _update_context(self, data: Dict):
        """更新对话上下文"""
        await self._init_vector_db()
        
        if not self.vector_db:
            return
            
        try:
            conversation_id = data["conversation_id"]
            role = data["role"]
            messages = data["messages"]
            
            # 构建上下文描述
            context_description = f"""
            对话ID: {conversation_id}
            角色: {role}
            时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            最新消息: {messages[-1]['content'] if messages else ''}
            """
            
            # 构建元数据
            metadata = {
                "conversation_id": conversation_id,
                "role": role,
                "timestamp": datetime.now().isoformat(),
                "message_count": len(messages),
                "last_message": messages[-1]['content'] if messages else ''
            }
            
            # 存储到向量数据库
            if "chat_contexts" in self.vector_db.collections:
                self.vector_db.collections["chat_contexts"].add(
                    documents=[context_description],
                    metadatas=[metadata],
                    ids=[f"context_{conversation_id}"]
                )
                
        except Exception as e:
            logger.error(f"更新对话上下文时发生错误: {str(e)}")

    async def add_to_queue(self, task_type: str, data: dict):
        """將任務加入處理隊列，事件循環異常時自動 fallback"""
        try:
            if not hasattr(self, 'processing_queue') or self.processing_queue is None:
                logger.warning("處理隊列不存在，直接同步處理任務")
                await self._process_task_sync(task_type, data)
                return
            loop = None
            try:
                loop = asyncio.get_running_loop()
            except RuntimeError:
                pass
            if loop is None or loop.is_closed():
                logger.warning("事件循環不可用，直接同步處理任務")
                await self._process_task_sync(task_type, data)
                return
            await self.processing_queue.put((task_type, data))
            logger.info(f"任務已加入隊列: {task_type}")
        except Exception as e:
            logger.error(f"add_to_queue 發生異常: {e}，直接同步處理")
            await self._process_task_sync(task_type, data)

    async def save_message_async(self, user_id: str, room_id: str, role: str, content: str, tags: list = None, status: str = "pending", is_streaming: bool = False):
        """異步儲存消息，優先使用 Task 系統，異常時自動 fallback"""
        try:
            # 如果是串流模式且是 AI 回應，直接跳過，避免重複提交
            if is_streaming and role == "ai":
                logger.info(f"跳過串流模式下的 AI 回應保存: user_id={user_id}, role={role}")
                return
            
            # 優先使用 Task 系統
            if TASK_SYSTEM_AVAILABLE:
                try:
                    task_result = task_manager.submit_chat_task(
                        user_id=user_id,
                        room_id=room_id,
                        action="save_message",
                        data={
                            "content": content,
                            "role": role,
                            "tags": tags,
                            "status": status,
                            "is_streaming": is_streaming
                        }
                    )
                    
                    if task_result.get('status') == 'success':
                        logger.info(f"消息保存任務已提交到 Task 系統: {task_result.get('task_id')}")
                        return
                    elif task_result.get('status') == 'skipped':
                        logger.info(f"消息保存任務已存在，跳過重複提交: {task_result.get('task_id')}")
                        # 即使任務已存在，也要確保消息被保存，回退到本地處理
                        logger.info("回退到本地處理以確保消息保存")
                        # 直接調用同步處理，繞過有問題的異步隊列
                        await self._process_task_sync("save_message", {
                            "user_id": user_id,
                            "room_id": room_id,
                            "role": role,
                            "content": content,
                            "tags": tags,
                            "status": status
                        })
                        return # 確保不再執行後續的 add_to_queue
                    else:
                        logger.warning(f"Task 系統提交失敗: {task_result.get('error')}")
                        # 回退到內部隊列處理
                        
                except Exception as e:
                    logger.error(f"Task 系統調用失敗: {str(e)}")
                    # 回退到內部隊列處理
            else:
                logger.info("Task 系統不可用，使用內部隊列處理")
            
            # 回退到內部隊列處理
            await self.add_to_queue("save_message", {
                "user_id": user_id,
                "room_id": room_id,
                "role": role,
                "content": content,
                "tags": tags,
                "status": status
            })
            
        except Exception as e:
            logger.error(f"save_message_async 發生異常: {e}，直接同步處理")
            await self._process_task_sync("save_message", {
                "user_id": user_id,
                "room_id": room_id,
                "role": role,
                "content": content,
                "tags": tags,
                "status": status
            })

    async def vectorize_user_messages_async(self, user_id: str):
        """異步向量化用戶所有未向量化消息，優先使用 Task 系統，異常時自動 fallback"""
        try:
            # 優先使用 Task 系統
            if TASK_SYSTEM_AVAILABLE:
                try:
                    task_result = task_manager.submit_chat_task(
                        user_id=user_id,
                        room_id="",  # 向量化不需要 room_id
                        action="vectorize_messages",
                        data={
                            "user_id": user_id
                        }
                    )
                    
                    if task_result.get('status') == 'success':
                        logger.info(f"向量化任務已提交到 Task 系統: {task_result.get('task_id')}")
                        return
                    else:
                        logger.warning(f"Task 系統提交失敗: {task_result.get('error')}")
                        # 回退到內部隊列處理
                        
                except Exception as e:
                    logger.error(f"Task 系統調用失敗: {str(e)}")
                    # 回退到內部隊列處理
            else:
                logger.info("Task 系統不可用，使用內部隊列處理")
            
            # 回退到內部隊列處理
            await self.add_to_queue("vectorize_user_messages", {"user_id": user_id})
            
        except Exception as e:
            logger.error(f"vectorize_user_messages_async 發生異常: {e}，直接同步處理")
            await self._process_task_sync("vectorize_user_messages", {"user_id": user_id})

    async def _process_task_sync(self, task_type: str, data: dict):
        """同步處理任務，確保不會遺漏任何消息"""
        try:
            if task_type == "save_message":
                await self.save_message(
                    data["user_id"],
                    data["room_id"],
                    data["role"],
                    data["content"],
                    data.get("tags"),
                    data.get("status", "pending")
                )
            elif task_type == "vectorize_user_messages":
                await self.process_unvectorized_messages(data["user_id"])
            elif task_type == "vectorize_message":
                await self.vectorize_message(
                    user_id=data["user_id"],
                    message_index=data["message_index"],
                    message_data=data["message_data"]
                )
            else:
                logger.warning(f"未知任務類型: {task_type}")
        except Exception as e:
            logger.error(f"_process_task_sync 執行 {task_type} 發生異常: {e}")
            import traceback
            logger.error(f"異常堆疊: {traceback.format_exc()}")

    async def search_similar_contexts(
        self,
        query: str,
        role: Optional[str] = None,
        k: int = 5
    ) -> List[Dict]:
        """搜索相似上下文"""
        try:
            await self._init_vector_db()
            
            if self.vector_db and "chat_contexts" in self.vector_db.collections:
                # 构建过滤条件
                where_clause = {}
                if role:
                    where_clause["role"] = role
                
                # 执行搜索
                results = self.vector_db.query_data(
                    query=query,
                    collection_name="chat_contexts",
                    n_results=k,
                    filters=where_clause
                )
                
                return results.get("results", [])
            else:
                # 簡化的搜索實現
                logger.info(f"搜索相似上下文: {query}")
                return []
        except Exception as e:
            logger.error(f"搜索相似上下文時出錯: {str(e)}")
            return []
    
    async def search_archives(
        self,
        query: str,
        role: Optional[str] = None,
        k: int = 5
    ) -> List[Dict]:
        """搜索歸檔"""
        try:
            await self._init_vector_db()
            
            if self.vector_db and "chat_archives" in self.vector_db.collections:
                # 构建过滤条件
                where_clause = {}
                if role:
                    where_clause["role"] = role
                
                # 执行搜索
                results = self.vector_db.query_data(
                    query=query,
                    collection_name="chat_archives",
                    n_results=k,
                    filters=where_clause
                )
                
                return results.get("results", [])
            else:
                # 簡化的搜索實現
                logger.info(f"搜索歸檔: {query}")
                return []
        except Exception as e:
            logger.error(f"搜索歸檔時出錯: {str(e)}")
            return []
    
    async def get_conversation_context(self, conversation_id: str) -> Optional[Dict]:
        """獲取對話上下文"""
        try:
            await self._init_vector_db()
            
            if self.vector_db and "chat_contexts" in self.vector_db.collections:
                results = self.vector_db.collections["chat_contexts"].get(
                    ids=[f"context_{conversation_id}"]
                )
                
                if results and results["ids"]:
                    return {
                        "conversation_id": conversation_id,
                        "metadata": results["metadatas"][0],
                        "content": results["documents"][0]
                    }
            return None
        except Exception as e:
            logger.error(f"獲取對話上下文時出錯: {str(e)}")
            return None
    
    async def get_conversation_archive(self, conversation_id: str) -> Optional[Dict]:
        """獲取對話歸檔"""
        try:
            await self._init_vector_db()
            
            if self.vector_db and "chat_archives" in self.vector_db.collections:
                results = self.vector_db.collections["chat_archives"].get(
                    ids=[f"archive_{conversation_id}"]
                )
                
                if results and results["ids"]:
                    return {
                        "conversation_id": conversation_id,
                        "metadata": results["metadatas"][0],
                        "content": results["documents"][0]
                    }
            return None
        except Exception as e:
            logger.error(f"獲取對話歸檔時出錯: {str(e)}")
            return None
    
    async def close(self):
        """關閉管理器"""
        await self.stop_processing()
        logger.info("上下文記憶管理器已關閉")

    async def _init_ai_model(self):
        """延遲初始化AI模型"""
        if self._ai_model_initialized:
            return
            
        try:
            if AI_MODEL_AVAILABLE:
                self.ai_model = AIModel()
                self._ai_model_initialized = True
                logger.info("AI模型初始化成功")
            else:
                logger.info("AI模型不可用，將使用簡化模式")
        except Exception as e:
            logger.warning(f"AI模型初始化失敗: {e}")
            logger.info("將使用簡化模式")
            
    async def analyze_semantics_async(self, content: str, role: str) -> Dict[str, Any]:
        """異步語義分析，優先使用 Task 系統，異常時自動 fallback"""
        try:
            # 優先使用 Task 系統
            if TASK_SYSTEM_AVAILABLE:
                try:
                    task_result = task_manager.submit_analysis_task(
                        content=content,
                        analysis_type="content_analysis",
                        params={
                            "role": role,
                            "analysis_type": "semantic",
                            "provider": "openai"  # 明確指定使用 OpenAI
                        }
                    )
                    
                    if task_result.get('status') == 'success':
                        logger.info(f"語義分析任務已提交到 Task 系統: {task_result.get('task_id')}")
                        # 由於語義分析需要立即返回結果，我們還是使用本地處理
                        # 但可以記錄任務已提交
                        pass
                    else:
                        logger.warning(f"Task 系統提交失敗: {task_result.get('error')}")
                        
                except Exception as e:
                    logger.error(f"Task 系統調用失敗: {str(e)}")
            else:
                logger.info("Task 系統不可用，使用本地語義分析")
            
            # 語義分析需要立即返回結果，所以使用本地處理
            return await self.analyze_semantics(content, role)
            
        except Exception as e:
            logger.error(f"analyze_semantics_async 發生異常: {e}，使用簡化分析")
            return self._simple_semantic_analysis(content, role)
            
    async def analyze_semantics(self, content: str, role: str) -> Dict[str, Any]:
        """使用AI進行語義分析"""
        try:
            await self._init_ai_model()
            
            if not self.ai_model:
                # 簡化模式：使用關鍵詞分析
                return self._simple_semantic_analysis(content, role)
                
            # 構建分析提示詞
            prompt = f"""
            請分析以下{role}消息的語義內容，並提供以下信息：
            
            消息內容：{content}
            
            請以JSON格式返回分析結果，包含以下欄位：
            {{
                "topics": ["主題1", "主題2"],  // 主要討論主題
                "entities": ["實體1", "實體2"],  // 提到的實體（人名、地名、公司等）
                "sentiment": "positive/negative/neutral",  // 情感傾向
                "intent": "question/statement/request/other",  // 意圖類型
                "tags": ["標籤1", "標籤2"],  // 語義標籤
                "summary": "簡短摘要"  // 內容摘要
            }}
            
            請確保返回的是有效的JSON格式。
            """
            
            # 調用AI模型 - 使用 OpenAI 而不是 Claude
            messages = [
                {"role": "user", "content": prompt}
            ]
            
            response = self.ai_model.create_chat_completion(
                messages=messages,
                provider_name="openai",  # 明確指定使用 OpenAI
                temperature=0.1  # 低溫度以獲得一致的分析結果
            )
            
            # 提取回應內容
            if hasattr(response, 'choices') and response.choices:
                # OpenAI 格式
                response_content = response.choices[0].message.content
            elif hasattr(response, 'content') and response.content:
                # Anthropic 格式
                response_content = response.content[0].text
            else:
                logger.warning("無法提取AI回應內容，使用簡化分析")
                return self._simple_semantic_analysis(content, role)
            
            # 解析JSON響應
            try:
                analysis_result = json.loads(response_content)
                logger.info(f"語義分析完成: {analysis_result.get('tags', [])}")
                return analysis_result
            except json.JSONDecodeError:
                logger.warning("AI返回的響應不是有效JSON，使用簡化分析")
                return self._simple_semantic_analysis(content, role)
                
        except Exception as e:
            logger.error(f"語義分析失敗: {str(e)}")
            return self._simple_semantic_analysis(content, role)
            
    def _simple_semantic_analysis(self, content: str, role: str) -> Dict[str, Any]:
        """簡化的語義分析（當AI模型不可用時）"""
        # 簡單的關鍵詞分析
        content_lower = content.lower()
        
        # 檢測主題
        topics = []
        entities = []
        
        # 技術相關主題
        if any(word in content_lower for word in ['股票', '投資', '基金', '理財']):
            topics.append('投資理財')
        if any(word in content_lower for word in ['技術', '程式', '代碼', '開發', '編程']):
            topics.append('技術開發')
        if any(word in content_lower for word in ['天氣', '溫度', '下雨', '氣候']):
            topics.append('天氣')
        if any(word in content_lower for word in ['langchain', 'lang chain', 'lang_chain']):
            topics.append('LangChain')
            entities.append('LangChain')
        if any(word in content_lower for word in ['python', 'py']):
            topics.append('Python')
            entities.append('Python')
        if any(word in content_lower for word in ['ai', '人工智能', '機器學習', 'ml']):
            topics.append('人工智能')
        if any(word in content_lower for word in ['rag', 'retrieval', '檢索', '向量']):
            topics.append('RAG')
            entities.append('RAG')
        if any(word in content_lower for word in ['測試', 'test', 'testing']):
            topics.append('軟體測試')
        if any(word in content_lower for word in ['api', '接口', '服務']):
            topics.append('API開發')
        if any(word in content_lower for word in ['數據庫', 'database', 'db']):
            topics.append('數據庫')
        if any(word in content_lower for word in ['前端', 'frontend', 'react', 'vue']):
            topics.append('前端開發')
        if any(word in content_lower for word in ['後端', 'backend', 'server']):
            topics.append('後端開發')
        if any(word in content_lower for word in ['部署', 'deploy', 'production']):
            topics.append('部署運維')
            
        # 檢測意圖
        intent = "statement"
        if any(word in content_lower for word in ['?', '？', '什麼', '如何', '為什麼', '怎麼', '怎樣']):
            intent = "question"
        elif any(word in content_lower for word in ['請', '幫', '麻煩', '協助']):
            intent = "request"
        elif any(word in content_lower for word in ['謝謝', '感謝', 'thx']):
            intent = "gratitude"
            
        # 檢測情感
        sentiment = "neutral"
        if any(word in content_lower for word in ['好', '棒', '讚', '優秀', '厲害', 'great', 'good']):
            sentiment = "positive"
        elif any(word in content_lower for word in ['壞', '糟', '差', '爛', 'bad', 'terrible']):
            sentiment = "negative"
            
        # 生成標籤
        tags = []
        if topics:
            tags.extend(topics)
        if entities:
            tags.extend(entities)
        tags.append(intent)
        tags.append(sentiment)
        if role == "user":
            tags.append("用戶輸入")
        else:
            tags.append("AI回應")
            
        return {
            "topics": topics,
            "entities": entities,
            "sentiment": sentiment,
            "intent": intent,
            "tags": tags,
            "summary": content[:50] + "..." if len(content) > 50 else content
        }

    async def combine_prompt(
        self, 
        user_id: str, 
        current_question: str, 
        include_recent_messages: bool = True,
        include_retrieved_data: bool = True,
        max_recent_messages: int = None,  # 改為 None，預設從 config 讀
        max_retrieved_results: int = None  # 改為 None，預設從 config 讀
    ) -> str:
        """組合prompt：{提問}+最近記錄+檢索資料"""
        try:
            # 讀取 config 設定
            cfg = self.config["enterprise_icm"] if self.config and "enterprise_icm" in self.config else {}
            max_recent = max_recent_messages if max_recent_messages is not None else int(cfg.get("max_recent_messages", 10))
            max_retrieved = max_retrieved_results if max_retrieved_results is not None else int(cfg.get("max_retrieved_results", 5))
            content_preview_length = int(cfg.get("content_preview_length", 200))
            relevance_threshold = float(cfg.get("relevance_threshold", 0.0))
            
            combined_parts = []
            
            # 1. 當前提問
            combined_parts.append(f"當前提問：{current_question}")
            
            # 2. 過去提起的內容（最近記錄）
            if include_recent_messages:
                recent_messages = await self.get_recent_messages(user_id, limit=max_recent)
                if recent_messages:
                    past_context = []
                    for msg in recent_messages[-max_recent:]:
                        role_text = "用戶" if msg['role'] == 'user' else "AI"
                        timestamp = msg.get('timestamp', '')
                        if timestamp:
                            try:
                                from datetime import datetime
                                dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                                time_str = dt.strftime('%m-%d %H:%M')
                                past_context.append(f"[{time_str}] {role_text}：{msg['content'][:content_preview_length]}")
                            except:
                                past_context.append(f"{role_text}：{msg['content'][:content_preview_length]}")
                        else:
                            past_context.append(f"{role_text}：{msg['content'][:content_preview_length]}")
                    if past_context:
                        combined_parts.append(f"過去提起（最近{len(past_context)}筆記錄）：\n" + "\n".join(past_context))
            
            # 3. 檢索相關資料（按相關性排序）
            if include_retrieved_data:
                try:
                    retrieved_data = await self.search_user_messages(
                        query=current_question,
                        user_id=user_id,
                        k=max_retrieved
                    )
                    if retrieved_data and retrieved_data.get("results"):
                        relevant_context = []
                        results = retrieved_data["results"]
                        if "distances" in results and results["distances"]:
                            distance_pairs = list(enumerate(results["distances"][0]))
                            distance_pairs.sort(key=lambda x: x[1])
                            for rank, (idx, distance) in enumerate(distance_pairs):
                                if idx < len(results["metadatas"][0]):
                                    if distance > 1.0 - relevance_threshold:
                                        continue  # 過濾低相關性
                                    metadata = results["metadatas"][0][idx]
                                    document = results["documents"][0][idx] if idx < len(results["documents"][0]) else ""
                                    role = metadata.get('role', 'unknown')
                                    timestamp = metadata.get('timestamp', '')
                                    tags = metadata.get('tags', '')
                                    topics = metadata.get('topics', '')
                                    time_str = ""
                                    if timestamp:
                                        try:
                                            from datetime import datetime
                                            dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                                            time_str = dt.strftime('%m-%d %H:%M')
                                        except:
                                            time_str = timestamp[:16]
                                    relevance_score = 1.0 - distance
                                    relevance_percent = int(relevance_score * 100)
                                    record_info = f"[相關性{relevance_percent}%] "
                                    if time_str:
                                        record_info += f"[{time_str}] "
                                    record_info += f"{role.upper()}: "
                                    if tags or topics:
                                        record_info += f"({tags}, {topics}) "
                                    content_preview = document[:content_preview_length] + "..." if len(document) > content_preview_length else document
                                    record_info += content_preview
                                    relevant_context.append(record_info)
                        if relevant_context:
                            combined_parts.append(f"檢索資料（按相關性排序）：\n" + "\n".join(relevant_context))
                        else:
                            logger.info("向量檢索未找到相關記錄")
                    else:
                        logger.info("向量檢索返回空結果")
                except Exception as e:
                    logger.error(f"向量檢索時發生錯誤: {str(e)}")
            
            # 組合最終prompt
            final_prompt = "\n\n".join(combined_parts)
            
            logger.info(f"組合prompt完成，長度：{len(final_prompt)} 字符")
            logger.info(f"包含部分：{len(combined_parts)} 個部分")
            return final_prompt
            
        except Exception as e:
            logger.error(f"組合prompt時發生錯誤: {str(e)}")
            return f"當前提問：{current_question}"

    async def search_user_messages(
        self, 
        query: str, 
        user_id: str, 
        k: int = 5
    ) -> Dict[str, Any]:
        """搜索用戶專用消息集合 - 改進版本"""
        try:
            await self._init_vector_db()
            
            if not self.vector_db:
                logger.warning("向量數據庫不可用")
                return {"results": []}
                
            user_collection_name = f"user_{user_id}_messages"
            
            # 檢查用戶集合是否存在
            if user_collection_name not in self.vector_db.collections:
                logger.info(f"用戶集合不存在: {user_collection_name}")
                return {"results": []}
                
            # 執行搜索
            results = self.vector_db.query_data(
                query=query,
                collection_name=user_collection_name,
                n_results=k
            )
            
            # 確保返回格式一致
            if not results:
                return {"results": []}
            
            # 如果結果是列表格式，轉換為字典格式
            if isinstance(results, list):
                return {"results": results}
            
            # 如果已經是字典格式，直接返回
            return results
            
        except Exception as e:
            logger.error(f"搜索用戶消息時發生錯誤: {str(e)}")
            return {"results": []}

    def _convert_old_format_to_icm(self, existing_data: dict, room_id: str) -> dict:
        """將舊格式轉換為 ICM 格式"""
        try:
            # 找到對應的 room_id 數據
            room_data = existing_data.get(room_id)
            if not room_data:
                # 如果找不到對應的 room_id，使用第一個可用的數據
                first_key = next(iter(existing_data.keys()))
                room_data = existing_data[first_key]
                logger.warning(f"找不到 room_id {room_id}，使用第一個可用的數據: {first_key}")
            
            # 獲取消息列表
            old_messages = room_data.get('messages', [])
            
            # 轉換為 ICM 格式
            icm_messages = []
            for i, old_msg in enumerate(old_messages):
                # 進行語義分析（簡化版本）
                content = old_msg.get('content', '')
                role = old_msg.get('role', 'user')
                
                # 清理 HTML 標籤（如果有的話）
                if '<' in content and '>' in content:
                    # 簡單的 HTML 標籤清理
                    import re
                    content = re.sub(r'<[^>]+>', '', content)
                
                # 簡單的語義分析
                semantic_analysis = self._simple_semantic_analysis(content, role)
                
                # 創建 ICM 格式的消息
                icm_message = {
                    "timestamp": old_msg.get('timestamp', datetime.now().isoformat()),
                    "role": role,
                    "content": content,
                    "tags": semantic_analysis.get('tags', []),
                    "status": "pending",  # 默認為待處理
                    "vectorized": False,  # 默認未向量化
                    "vector_id": None,
                    "metadata": {
                        "semantic_analysis": semantic_analysis,
                        "analyzed_at": datetime.now().isoformat(),
                        "converted_from_old_format": True,
                        "original_index": i,
                        "web_search": old_msg.get('web_search', False)
                    }
                }
                icm_messages.append(icm_message)
            
            # 創建 ICM 格式的歷史記錄
            icm_history = {
                "room_id": room_id,
                "messages": icm_messages,
                "converted_at": datetime.now().isoformat(),
                "original_format": "old_format",
                "original_room_data": {
                    "created_at": room_data.get('created_at'),
                    "user_role": room_data.get('user_role'),
                    "title": room_data.get('title'),
                    "total_tokens": room_data.get('total_tokens')
                }
            }
            
            logger.info(f"成功轉換 {len(icm_messages)} 條消息為 ICM 格式")
            return icm_history
            
        except Exception as e:
            logger.error(f"轉換格式時發生錯誤: {str(e)}")
            import traceback
            logger.error(f"轉換錯誤堆疊追蹤: {traceback.format_exc()}")
            # 返回空的 ICM 格式
            return {
                "room_id": room_id,
                "messages": [],
                "conversion_error": str(e)
            }

    # ===== 歸檔管理功能 =====
    
    async def archive_old_messages_async(self, user_id: str, days_threshold: int = None):
        """異步歸檔舊消息，優先使用 Task 系統，異常時自動 fallback"""
        try:
            # 優先使用 Task 系統
            if TASK_SYSTEM_AVAILABLE:
                try:
                    task_result = task_manager.submit_generic_task(
                        task_type="archive_old_messages",
                        task_data={
                            "user_id": user_id,
                            "days_threshold": days_threshold,
                            "archive_type": "cool_data"
                        }
                    )
                    
                    if task_result.get('status') == 'success':
                        logger.info(f"歸檔任務已提交到 Task 系統: {task_result.get('task_id')}")
                        return
                    else:
                        logger.warning(f"Task 系統提交失敗: {task_result.get('error')}")
                        # 回退到本地處理
                        
                except Exception as e:
                    logger.error(f"Task 系統調用失敗: {str(e)}")
                    # 回退到本地處理
            else:
                logger.info("Task 系統不可用，使用本地歸檔處理")
            
            # 回退到本地處理
            await self.archive_old_messages(user_id, days_threshold)
            
        except Exception as e:
            logger.error(f"archive_old_messages_async 發生異常: {e}")
            # 最後的回退：直接調用本地方法
            await self.archive_old_messages(user_id, days_threshold)
    
    async def archive_old_messages(self, user_id: str, days_threshold: int = None):
        """將舊消息歸檔到 cool data"""
        try:
            # 讀取 config 設定
            cfg = self.config["enterprise_icm"] if self.config and "enterprise_icm" in self.config else {}
            days = days_threshold if days_threshold is not None else int(cfg.get("archive_days", 30))
            from datetime import datetime, timedelta
            history_file = self._get_user_history_path(user_id)
            if not history_file.exists():
                logger.info(f"用戶歷史記錄不存在: {user_id}")
                return
            with open(history_file, 'r', encoding='utf-8') as f:
                history_data = json.load(f)
            messages = history_data.get("messages", [])
            if not messages:
                logger.info(f"用戶 {user_id} 沒有消息需要歸檔")
                return
            threshold_time = datetime.now() - timedelta(days=days)
            hot_messages = []
            cool_messages = []
            for msg in messages:
                try:
                    msg_time = datetime.fromisoformat(msg['timestamp'].replace('Z', '+00:00'))
                    if msg_time > threshold_time:
                        hot_messages.append(msg)
                    else:
                        cool_messages.append(msg)
                except Exception as e:
                    logger.warning(f"解析消息時間失敗: {str(e)}")
                    hot_messages.append(msg)
            archive_dir = self.history_dir / "archive" / user_id
            archive_dir.mkdir(parents=True, exist_ok=True)
            if cool_messages:
                archive_file = archive_dir / f"{user_id}_archive_{datetime.now().strftime('%Y%m')}.json"
                archive_data = {
                    "user_id": user_id,
                    "archive_date": datetime.now().isoformat(),
                    "messages": cool_messages,
                    "total_messages": len(cool_messages),
                    "archive_type": "cool_data"
                }
                with open(archive_file, 'w', encoding='utf-8') as f:
                    json.dump(archive_data, f, ensure_ascii=False, indent=2)
                logger.info(f"已歸檔 {len(cool_messages)} 條冷數據到 {archive_file}")
            history_data["messages"] = hot_messages
            history_data["last_archive"] = datetime.now().isoformat()
            history_data["hot_data_count"] = len(hot_messages)
            history_data["cool_data_count"] = len(cool_messages)
            with open(history_file, 'w', encoding='utf-8') as f:
                json.dump(history_data, f, ensure_ascii=False, indent=2)
            logger.info(f"歸檔完成: 熱數據 {len(hot_messages)} 條，冷數據 {len(cool_messages)} 條")
        except Exception as e:
            logger.error(f"歸檔舊消息時發生錯誤: {str(e)}")
    
    async def search_archived_messages(self, user_id: str, query: str, k: int = 5) -> List[Dict]:
        """搜索歸檔消息"""
        try:
            archive_dir = self.history_dir / "archive" / user_id
            if not archive_dir.exists():
                logger.info(f"歸檔目錄不存在: {user_id}")
                return []
            
            # 搜索所有歸檔文件
            archive_files = list(archive_dir.glob("*.json"))
            if not archive_files:
                logger.info(f"沒有找到歸檔文件: {user_id}")
                return []
            
            all_archived_messages = []
            
            for archive_file in archive_files:
                try:
                    with open(archive_file, 'r', encoding='utf-8') as f:
                        archive_data = json.load(f)
                    
                    messages = archive_data.get("messages", [])
                    for msg in messages:
                        # 簡單的關鍵詞匹配
                        if query.lower() in msg.get('content', '').lower():
                            msg['archive_file'] = archive_file.name
                            msg['archive_date'] = archive_data.get('archive_date')
                            all_archived_messages.append(msg)
                
                except Exception as e:
                    logger.warning(f"讀取歸檔文件失敗 {archive_file}: {str(e)}")
                    continue
            
            # 按時間排序並返回前k條
            all_archived_messages.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
            return all_archived_messages[:k]
            
        except Exception as e:
            logger.error(f"搜索歸檔消息時發生錯誤: {str(e)}")
            return []
    
    async def get_data_statistics(self, user_id: str) -> Dict[str, Any]:
        """獲取用戶數據統計"""
        try:
            stats = {
                "user_id": user_id,
                "hot_data_count": 0,
                "cool_data_count": 0,
                "total_archived_files": 0,
                "last_archive_date": None
            }
            
            # 檢查主文件
            history_file = self._get_user_history_path(user_id)
            if history_file.exists():
                with open(history_file, 'r', encoding='utf-8') as f:
                    history_data = json.load(f)
                
                stats["hot_data_count"] = len(history_data.get("messages", []))
                stats["last_archive_date"] = history_data.get("last_archive")
            
            # 檢查歸檔文件
            archive_dir = self.history_dir / "archive" / user_id
            if archive_dir.exists():
                archive_files = list(archive_dir.glob("*.json"))
                stats["total_archived_files"] = len(archive_files)
                
                # 計算總冷數據數量
                for archive_file in archive_files:
                    try:
                        with open(archive_file, 'r', encoding='utf-8') as f:
                            archive_data = json.load(f)
                        stats["cool_data_count"] += len(archive_data.get("messages", []))
                    except:
                        continue
            
            return stats
            
        except Exception as e:
            logger.error(f"獲取數據統計時發生錯誤: {str(e)}")
            return {"user_id": user_id, "error": str(e)}