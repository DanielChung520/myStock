from typing import Dict, List, Optional, Any
from langchain.agents import (
    initialize_agent,
    AgentType,
    Tool
)
from langchain.tools import BaseTool
from langchain.memory import ConversationBufferMemory

class AgentManager:
    def __init__(self):
        self.agents: Dict[str, Any] = {}
        self.tools: Dict[str, List[Tool]] = {}
        self.memories: Dict[str, ConversationBufferMemory] = {}
        
    def create_tool(
        self,
        name: str,
        func: callable,
        description: str
    ) -> Tool:
        """創建工具"""
        return Tool(
            name=name,
            func=func,
            description=description
        )
    
    def register_tools(
        self,
        agent_id: str,
        tools: List[Tool]
    ):
        """註冊工具到代理"""
        self.tools[agent_id] = tools
    
    def create_agent(
        self,
        agent_id: str,
        llm: Any,
        agent_type: str = "chat-conversational-react-description",
        verbose: bool = False
    ):
        """創建代理"""
        if agent_id not in self.tools:
            raise ValueError(f"No tools registered for agent {agent_id}")
            
        memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True
        )
        self.memories[agent_id] = memory
        
        agent = initialize_agent(
            tools=self.tools[agent_id],
            llm=llm,
            agent=AgentType[agent_type],
            memory=memory,
            verbose=verbose
        )
        
        self.agents[agent_id] = agent
        return agent
    
    def run_agent(
        self,
        agent_id: str,
        input_text: str
    ) -> str:
        """運行代理"""
        if agent_id not in self.agents:
            raise ValueError(f"Agent {agent_id} not found")
            
        return self.agents[agent_id].run(input_text)
    
    def get_agent_memory(
        self,
        agent_id: str
    ) -> Optional[ConversationBufferMemory]:
        """獲取代理的記憶"""
        return self.memories.get(agent_id)
    
    def clear_agent_memory(self, agent_id: str):
        """清除代理的記憶"""
        if agent_id in self.memories:
            self.memories[agent_id].clear()
    
    def add_custom_tool(
        self,
        agent_id: str,
        tool: BaseTool
    ):
        """添加自定義工具"""
        if agent_id not in self.tools:
            self.tools[agent_id] = []
        self.tools[agent_id].append(tool)
        
        # 如果代理已存在，需要重新創建
        if agent_id in self.agents:
            del self.agents[agent_id]
    
    def get_available_tools(
        self,
        agent_id: str
    ) -> List[Tool]:
        """獲取代理可用的工具"""
        return self.tools.get(agent_id, [])
    
    def remove_tool(
        self,
        agent_id: str,
        tool_name: str
    ):
        """移除工具"""
        if agent_id in self.tools:
            self.tools[agent_id] = [
                tool for tool in self.tools[agent_id]
                if tool.name != tool_name
            ]
            
            # 如果代理已存在，需要重新創建
            if agent_id in self.agents:
                del self.agents[agent_id] 