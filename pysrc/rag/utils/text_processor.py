"""
文本處理工具
"""
from typing import List
import re
import logging

class TextProcessor:
    """文本處理器，用於文本預處理和分段"""
    
    def __init__(self, chunk_size: int = 1000, overlap: int = 200):
        """
        初始化文本處理器
        
        Args:
            chunk_size: 每個文本段的最大字符數
            overlap: 相鄰段落的重疊字符數
        """
        self.chunk_size = chunk_size
        self.overlap = overlap
        self.logger = logging.getLogger(__name__)
        
    def split_text(self, text: str) -> List[str]:
        """
        處理文本並分段
        
        Args:
            text: 輸入文本
            
        Returns:
            List[str]: 處理後的文本段落列表
        """
        try:
            self.logger.info("開始處理文本...")
            
            if not text:
                self.logger.warning("輸入文本為空")
                return []
                
            # 1. 文本預處理
            self.logger.info("執行文本預處理...")
            processed_text = self._preprocess_text(text)
            self.logger.info(f"預處理後文本長度: {len(processed_text)} 字符")
            
            # 2. 文本分段
            self.logger.info("開始文本分段...")
            chunks = self._split_into_chunks(processed_text)
            self.logger.info(f"分段完成，共 {len(chunks)} 個段落")
            
            return chunks
            
        except Exception as e:
            self.logger.error(f"處理文本時發生錯誤: {str(e)}")
            raise
        
    def _preprocess_text(self, text: str) -> str:
        """
        文本預處理
        
        - 移除多餘的空白字符
        - 標準化換行符
        - 移除特殊字符
        """
        try:
            self.logger.info("開始文本預處理...")
            
            # 替換多個空白為單個空白
            text = re.sub(r'\s+', ' ', text)
            
            # 標準化換行符
            text = text.replace('\r\n', '\n').replace('\r', '\n')
            
            # 移除特殊字符（保留中文、英文、數字、基本標點）
            text = re.sub(r'[^\u4e00-\u9fff\w\s.,!?;:()，。！？；：（）]', '', text)
            
            result = text.strip()
            self.logger.info(f"預處理完成，處理後文本長度: {len(result)}")
            return result
            
        except Exception as e:
            self.logger.error(f"文本預處理時發生錯誤: {str(e)}")
            raise
        
    def _split_into_chunks(self, text: str) -> List[str]:
        """
        將文本分割成重疊的段落
        """
        try:
            self.logger.info("開始文本分段...")
            chunks = []
            start = 0
            
            while start < len(text):
                # 如果剩餘文本長度小於 chunk_size，直接作為最後一個段落
                if start + self.chunk_size >= len(text):
                    chunk = text[start:]
                    if chunk:
                        chunks.append(chunk)
                        self.logger.info(f"添加最後一個段落，長度: {len(chunk)}")
                    break
                    
                # 在 chunk_size 位置尋找最近的段落結束位置
                end = start + self.chunk_size
                next_period = text.find('。', end - 100, end + 100)
                if next_period != -1:
                    end = next_period + 1
                    self.logger.debug(f"在句號處分段，位置: {end}")
                else:
                    next_space = text.find(' ', end - 50, end + 50)
                    if next_space != -1:
                        end = next_space
                        self.logger.debug(f"在空格處分段，位置: {end}")
                        
                # 提取當前段落
                chunk = text[start:end]
                if chunk:
                    chunks.append(chunk)
                    self.logger.debug(f"添加段落，長度: {len(chunk)}")
                    
                # 計算下一個段落的起始位置
                start = end - self.overlap
                
            self.logger.info(f"分段完成，共生成 {len(chunks)} 個段落")
            return chunks
            
        except Exception as e:
            self.logger.error(f"文本分段時發生錯誤: {str(e)}")
            raise 