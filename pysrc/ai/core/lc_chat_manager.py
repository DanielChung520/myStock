from typing import Dict, List, Optional
from langchain.chains import ConversationChain
from langchain.prompts import PromptTemplate
from langchain.memory import ConversationBufferMemory

class ChatTopicManager:
    def __init__(self):
        self.topics: Dict[str, Dict] = {}
        self.current_topic: Optional[str] = None
        self.conversation_chains: Dict[str, ConversationChain] = {}
        
    def add_topic(self, topic_id: str, prompt_template: str, **kwargs):
        """添加新的聊天主題"""
        memory = ConversationBufferMemory()
        prompt = PromptTemplate(
            input_variables=["history", "human_input"],
            template=prompt_template
        )
        
        chain = ConversationChain(
            llm=kwargs.get("llm"),
            memory=memory,
            prompt=prompt,
            verbose=kwargs.get("verbose", False)
        )
        
        self.topics[topic_id] = {
            "prompt_template": prompt_template,
            "config": kwargs
        }
        self.conversation_chains[topic_id] = chain
        
    def switch_topic(self, topic_id: str) -> bool:
        """切換聊天主題"""
        if topic_id in self.topics:
            self.current_topic = topic_id
            return True
        return False
    
    def get_current_chain(self) -> Optional[ConversationChain]:
        """獲取當前主題的對話鏈"""
        if self.current_topic:
            return self.conversation_chains.get(self.current_topic)
        return None
    
    def process_message(self, message: str) -> str:
        """處理用戶消息"""
        chain = self.get_current_chain()
        if chain:
            return chain.predict(human_input=message)
        return "請先選擇一個聊天主題"
    
    def get_topic_history(self, topic_id: str) -> List[Dict]:
        """獲取特定主題的對話歷史"""
        chain = self.conversation_chains.get(topic_id)
        if chain and chain.memory:
            return chain.memory.chat_memory.messages
        return []
    
    def clear_topic_history(self, topic_id: str):
        """清除特定主題的對話歷史"""
        chain = self.conversation_chains.get(topic_id)
        if chain and chain.memory:
            chain.memory.clear() 