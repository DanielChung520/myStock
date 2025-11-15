from typing import Dict, List, Optional, Any
from langchain.output_parsers import (
    PydanticOutputParser,
    CommaSeparatedListOutputParser,
    StructuredOutputParser,
    ResponseSchema
)
from pydantic import BaseModel, Field
import json

class OutputParser:
    def __init__(self):
        self.parsers: Dict[str, Any] = {}
        
    def create_pydantic_parser(
        self,
        parser_id: str,
        model_class: type(BaseModel)
    ) -> PydanticOutputParser:
        """創建 Pydantic 解析器"""
        parser = PydanticOutputParser(pydantic_object=model_class)
        self.parsers[parser_id] = parser
        return parser
    
    def create_list_parser(
        self,
        parser_id: str
    ) -> CommaSeparatedListOutputParser:
        """創建列表解析器"""
        parser = CommaSeparatedListOutputParser()
        self.parsers[parser_id] = parser
        return parser
    
    def create_structured_parser(
        self,
        parser_id: str,
        schemas: List[ResponseSchema]
    ) -> StructuredOutputParser:
        """創建結構化解析器"""
        parser = StructuredOutputParser.from_response_schemas(schemas)
        self.parsers[parser_id] = parser
        return parser
    
    def parse_output(
        self,
        parser_id: str,
        output: str
    ) -> Any:
        """解析輸出"""
        if parser_id not in self.parsers:
            raise ValueError(f"Parser {parser_id} not found")
            
        return self.parsers[parser_id].parse(output)
    
    def get_format_instructions(
        self,
        parser_id: str
    ) -> str:
        """獲取格式說明"""
        if parser_id not in self.parsers:
            raise ValueError(f"Parser {parser_id} not found")
            
        return self.parsers[parser_id].get_format_instructions()
    
    def create_custom_parser(
        self,
        parser_id: str,
        parse_func: callable
    ):
        """創建自定義解析器"""
        self.parsers[parser_id] = parse_func
    
    def parse_json_output(
        self,
        output: str
    ) -> Dict:
        """解析 JSON 輸出"""
        try:
            return json.loads(output)
        except json.JSONDecodeError:
            return {}
    
    def parse_key_value_output(
        self,
        output: str,
        delimiter: str = ":"
    ) -> Dict[str, str]:
        """解析鍵值對輸出"""
        result = {}
        for line in output.split("\n"):
            if delimiter in line:
                key, value = line.split(delimiter, 1)
                result[key.strip()] = value.strip()
        return result
    
    def parse_markdown_output(
        self,
        output: str
    ) -> Dict[str, Any]:
        """解析 Markdown 輸出"""
        result = {
            "headers": [],
            "lists": [],
            "paragraphs": []
        }
        
        current_section = "paragraphs"
        for line in output.split("\n"):
            if line.startswith("#"):
                result["headers"].append(line.lstrip("#").strip())
                current_section = "headers"
            elif line.startswith("-") or line.startswith("*"):
                result["lists"].append(line.lstrip("-*").strip())
                current_section = "lists"
            elif line.strip():
                result["paragraphs"].append(line.strip())
                current_section = "paragraphs"
                
        return result 