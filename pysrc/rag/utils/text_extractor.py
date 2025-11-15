"""
文本提取工具
"""
from typing import Optional
import PyPDF2
from docx import Document
import os

class TextExtractor:
    """文本提取器，支持 PDF、Word 和純文本文件"""
    
    async def extract_text(self, file_path: str, source_type: str) -> str:
        """
        從文件中提取文本
        
        Args:
            file_path: 文件路徑
            source_type: 文件類型 (pdf, doc, docx, txt)
            
        Returns:
            str: 提取的文本內容
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")
            
        try:
            if source_type.lower() == 'pdf':
                return self._extract_from_pdf(file_path)
            elif source_type.lower() in ['doc', 'docx']:
                return self._extract_from_word(file_path)
            elif source_type.lower() == 'txt':
                return self._extract_from_text(file_path)
            else:
                raise ValueError(f"不支持的文件類型: {source_type}")
        except Exception as e:
            raise Exception(f"提取文本時發生錯誤: {str(e)}")
            
    def _extract_from_pdf(self, file_path: str) -> str:
        """從 PDF 文件提取文本"""
        text = ""
        with open(file_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            for page in reader.pages:
                text += page.extract_text() + "\n"
        return text
        
    def _extract_from_word(self, file_path: str) -> str:
        """從 Word 文件提取文本"""
        doc = Document(file_path)
        return "\n".join([paragraph.text for paragraph in doc.paragraphs])
        
    def _extract_from_text(self, file_path: str) -> str:
        """從純文本文件提取文本"""
        with open(file_path, 'r', encoding='utf-8') as file:
            return file.read() 