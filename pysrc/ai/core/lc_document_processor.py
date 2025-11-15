from typing import Dict, List, Optional, Any
from langchain.document_loaders import (
    TextLoader,
    PDFLoader,
    CSVLoader,
    DirectoryLoader
)
from langchain.text_splitter import (
    RecursiveCharacterTextSplitter,
    CharacterTextSplitter
)
from langchain.schema import Document
from langchain.embeddings import OpenAIEmbeddings
from langchain.vectorstores import Chroma

class DocumentProcessor:
    def __init__(self):
        self.loaders: Dict[str, Any] = {}
        self.splitters: Dict[str, Any] = {}
        self.vectorstores: Dict[str, Chroma] = {}
        
        # 初始化默認分割器
        self.splitters["recursive"] = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        self.splitters["character"] = CharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
    
    def load_document(
        self,
        file_path: str,
        loader_type: str = "auto"
    ) -> List[Document]:
        """載入文檔"""
        if loader_type == "auto":
            loader_type = self._get_loader_type(file_path)
            
        loader = self._create_loader(file_path, loader_type)
        return loader.load()
    
    def load_directory(
        self,
        directory_path: str,
        glob: str = "**/*.*",
        loader_type: str = "auto"
    ) -> List[Document]:
        """載入目錄中的所有文檔"""
        loader = DirectoryLoader(
            directory_path,
            glob=glob,
            loader_cls=self._get_loader_class(loader_type)
        )
        return loader.load()
    
    def split_documents(
        self,
        documents: List[Document],
        splitter_type: str = "recursive",
        **kwargs
    ) -> List[Document]:
        """分割文檔"""
        if splitter_type not in self.splitters:
            self.splitters[splitter_type] = self._create_splitter(
                splitter_type,
                **kwargs
            )
            
        return self.splitters[splitter_type].split_documents(documents)
    
    def create_vectorstore(
        self,
        store_id: str,
        documents: List[Document],
        embeddings: Optional[Any] = None
    ) -> Chroma:
        """創建向量存儲"""
        if not embeddings:
            embeddings = OpenAIEmbeddings()
            
        vectorstore = Chroma.from_documents(
            documents=documents,
            embedding=embeddings
        )
        
        self.vectorstores[store_id] = vectorstore
        return vectorstore
    
    def search_documents(
        self,
        store_id: str,
        query: str,
        k: int = 4
    ) -> List[Document]:
        """搜索文檔"""
        if store_id in self.vectorstores:
            return self.vectorstores[store_id].similarity_search(query, k=k)
        return []
    
    def _get_loader_type(self, file_path: str) -> str:
        """根據文件路徑判斷載入器類型"""
        ext = file_path.split(".")[-1].lower()
        loader_map = {
            "txt": "text",
            "pdf": "pdf",
            "csv": "csv"
        }
        return loader_map.get(ext, "text")
    
    def _create_loader(
        self,
        file_path: str,
        loader_type: str
    ) -> Any:
        """創建文檔載入器"""
        loader_map = {
            "text": TextLoader,
            "pdf": PDFLoader,
            "csv": CSVLoader
        }
        
        loader_class = loader_map.get(loader_type, TextLoader)
        return loader_class(file_path)
    
    def _get_loader_class(self, loader_type: str) -> Any:
        """獲取載入器類"""
        loader_map = {
            "text": TextLoader,
            "pdf": PDFLoader,
            "csv": CSVLoader
        }
        return loader_map.get(loader_type, TextLoader)
    
    def _create_splitter(
        self,
        splitter_type: str,
        **kwargs
    ) -> Any:
        """創建文本分割器"""
        if splitter_type == "recursive":
            return RecursiveCharacterTextSplitter(**kwargs)
        elif splitter_type == "character":
            return CharacterTextSplitter(**kwargs)
        return RecursiveCharacterTextSplitter() 