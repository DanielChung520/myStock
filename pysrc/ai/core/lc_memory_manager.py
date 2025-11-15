from typing import Dict, List, Optional, Any
from langchain.memory import (
    ConversationBufferMemory,
    ConversationSummaryMemory,
    VectorStoreMemory,
    CombinedMemory
)
from langchain.vectorstores import VectorStore

class MemoryManager:
    def __init__(self):
        self.memories: Dict[str, Any] = {}
        self.memory_configs: Dict[str, Dict] = {}
        
    def create_buffer_memory(
        self,
        memory_id: str,
        memory_key: str = "chat_history",
        return_messages: bool = True,
        **kwargs
    ) -> ConversationBufferMemory:
        """創建緩衝記憶"""
        memory = ConversationBufferMemory(
            memory_key=memory_key,
            return_messages=return_messages,
            **kwargs
        )
        
        self.memories[memory_id] = memory
        self.memory_configs[memory_id] = {
            "type": "buffer_memory",
            "memory_key": memory_key,
            "return_messages": return_messages,
            "config": kwargs
        }
        
        return memory
    
    def create_summary_memory(
        self,
        memory_id: str,
        llm: Any,
        memory_key: str = "chat_history",
        return_messages: bool = True,
        **kwargs
    ) -> ConversationSummaryMemory:
        """創建摘要記憶"""
        memory = ConversationSummaryMemory(
            llm=llm,
            memory_key=memory_key,
            return_messages=return_messages,
            **kwargs
        )
        
        self.memories[memory_id] = memory
        self.memory_configs[memory_id] = {
            "type": "summary_memory",
            "memory_key": memory_key,
            "return_messages": return_messages,
            "config": kwargs
        }
        
        return memory
    
    def create_vector_memory(
        self,
        memory_id: str,
        vectorstore: VectorStore,
        memory_key: str = "chat_history",
        return_messages: bool = True,
        **kwargs
    ) -> VectorStoreMemory:
        """創建向量存儲記憶"""
        memory = VectorStoreMemory(
            vectorstore=vectorstore,
            memory_key=memory_key,
            return_messages=return_messages,
            **kwargs
        )
        
        self.memories[memory_id] = memory
        self.memory_configs[memory_id] = {
            "type": "vector_memory",
            "memory_key": memory_key,
            "return_messages": return_messages,
            "config": kwargs
        }
        
        return memory
    
    def combine_memories(
        self,
        memory_id: str,
        memory_ids: List[str]
    ) -> CombinedMemory:
        """組合多個記憶"""
        memories = [self.get_memory(mid) for mid in memory_ids if self.get_memory(mid)]
        if not memories:
            return None
            
        combined_memory = CombinedMemory(memories=memories)
        
        self.memories[memory_id] = combined_memory
        self.memory_configs[memory_id] = {
            "type": "combined_memory",
            "memory_ids": memory_ids
        }
        
        return combined_memory
    
    def get_memory(self, memory_id: str) -> Optional[Any]:
        """獲取特定記憶"""
        return self.memories.get(memory_id)
    
    def save_memory(self, memory_id: str, key: str, value: Any):
        """保存記憶"""
        memory = self.get_memory(memory_id)
        if memory:
            memory.save_context({"input": key}, {"output": value})
    
    def load_memory(self, memory_id: str) -> Dict[str, Any]:
        """載入記憶"""
        memory = self.get_memory(memory_id)
        if memory:
            return memory.load_memory_variables({})
        return {}
    
    def clear_memory(self, memory_id: str):
        """清除記憶"""
        memory = self.get_memory(memory_id)
        if memory:
            memory.clear() 