from typing import Dict, List, Optional, Any
from langchain.schema import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.embeddings import OpenAIEmbeddings
from langchain.vectorstores import Chroma

class ContextManager:
    def __init__(self):
        self.contexts: Dict[str, Any] = {}
        self.vectorstores: Dict[str, Chroma] = {}
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        
    def create_document_context(
        self,
        context_id: str,
        documents: List[Document],
        embeddings: Optional[Any] = None
    ) -> Chroma:
        """創建文檔上下文"""
        if not embeddings:
            embeddings = OpenAIEmbeddings()
            
        # 分割文檔
        texts = self.text_splitter.split_documents(documents)
        
        # 創建向量存儲
        vectorstore = Chroma.from_documents(
            documents=texts,
            embedding=embeddings
        )
        
        self.vectorstores[context_id] = vectorstore
        self.contexts[context_id] = {
            "type": "document",
            "documents": documents,
            "chunks": texts
        }
        
        return vectorstore
    
    def create_conversation_context(
        self,
        context_id: str,
        initial_context: Dict[str, Any] = None
    ):
        """創建對話上下文"""
        self.contexts[context_id] = {
            "type": "conversation",
            "context": initial_context or {},
            "history": []
        }
    
    def add_to_conversation(
        self,
        context_id: str,
        role: str,
        content: str,
        metadata: Dict[str, Any] = None
    ):
        """添加對話內容到上下文"""
        if context_id in self.contexts:
            self.contexts[context_id]["history"].append({
                "role": role,
                "content": content,
                "metadata": metadata or {}
            })
    
    def get_conversation_history(
        self,
        context_id: str,
        limit: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """獲取對話歷史"""
        if context_id in self.contexts:
            history = self.contexts[context_id]["history"]
            if limit:
                return history[-limit:]
            return history
        return []
    
    def search_document_context(
        self,
        context_id: str,
        query: str,
        k: int = 4
    ) -> List[Document]:
        """搜索文檔上下文"""
        if context_id in self.vectorstores:
            return self.vectorstores[context_id].similarity_search(query, k=k)
        return []
    
    def update_context(
        self,
        context_id: str,
        key: str,
        value: Any
    ):
        """更新上下文"""
        if context_id in self.contexts:
            self.contexts[context_id]["context"][key] = value
    
    def get_context(
        self,
        context_id: str,
        key: Optional[str] = None
    ) -> Any:
        """獲取上下文"""
        if context_id in self.contexts:
            if key:
                return self.contexts[context_id]["context"].get(key)
            return self.contexts[context_id]["context"]
        return None
    
    def clear_context(self, context_id: str):
        """清除上下文"""
        if context_id in self.contexts:
            if self.contexts[context_id]["type"] == "conversation":
                self.contexts[context_id]["history"] = []
                self.contexts[context_id]["context"] = {}
            elif self.context_id in self.vectorstores:
                del self.vectorstores[context_id]
                del self.contexts[context_id] 