from typing import Dict, List, Optional, Any
from langchain.chains import (
    LLMChain,
    SimpleSequentialChain,
    SequentialChain,
    TransformChain
)
from langchain.prompts import PromptTemplate

class ChainManager:
    def __init__(self):
        self.chains: Dict[str, Any] = {}
        self.chain_configs: Dict[str, Dict] = {}
        
    def create_llm_chain(
        self,
        chain_id: str,
        prompt_template: str,
        input_variables: List[str],
        **kwargs
    ) -> LLMChain:
        """創建基本的 LLM 鏈"""
        prompt = PromptTemplate(
            input_variables=input_variables,
            template=prompt_template
        )
        
        chain = LLMChain(
            llm=kwargs.get("llm"),
            prompt=prompt,
            verbose=kwargs.get("verbose", False)
        )
        
        self.chains[chain_id] = chain
        self.chain_configs[chain_id] = {
            "type": "llm_chain",
            "prompt_template": prompt_template,
            "input_variables": input_variables,
            "config": kwargs
        }
        
        return chain
    
    def create_sequential_chain(
        self,
        chain_id: str,
        chain_list: List[LLMChain],
        input_variables: List[str],
        output_variables: List[str]
    ) -> SequentialChain:
        """創建順序鏈"""
        chain = SequentialChain(
            chains=chain_list,
            input_variables=input_variables,
            output_variables=output_variables,
            verbose=True
        )
        
        self.chains[chain_id] = chain
        self.chain_configs[chain_id] = {
            "type": "sequential_chain",
            "chain_ids": [id(chain) for chain in chain_list],
            "input_variables": input_variables,
            "output_variables": output_variables
        }
        
        return chain
    
    def create_transform_chain(
        self,
        chain_id: str,
        transform_func: callable,
        input_variables: List[str],
        output_variables: List[str]
    ) -> TransformChain:
        """創建轉換鏈"""
        chain = TransformChain(
            input_variables=input_variables,
            output_variables=output_variables,
            transform=transform_func
        )
        
        self.chains[chain_id] = chain
        self.chain_configs[chain_id] = {
            "type": "transform_chain",
            "input_variables": input_variables,
            "output_variables": output_variables
        }
        
        return chain
    
    def get_chain(self, chain_id: str) -> Optional[Any]:
        """獲取特定鏈"""
        return self.chains.get(chain_id)
    
    def run_chain(self, chain_id: str, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """運行特定鏈"""
        chain = self.get_chain(chain_id)
        if chain:
            return chain(inputs)
        return {}
    
    def combine_chains(
        self,
        chain_id: str,
        chain_ids: List[str],
        input_variables: List[str],
        output_variables: List[str]
    ) -> SimpleSequentialChain:
        """組合多個鏈"""
        chains = [self.get_chain(cid) for cid in chain_ids if self.get_chain(cid)]
        if not chains:
            return None
            
        combined_chain = SimpleSequentialChain(
            chains=chains,
            input_variables=input_variables,
            output_variables=output_variables,
            verbose=True
        )
        
        self.chains[chain_id] = combined_chain
        self.chain_configs[chain_id] = {
            "type": "combined_chain",
            "chain_ids": chain_ids,
            "input_variables": input_variables,
            "output_variables": output_variables
        }
        
        return combined_chain 