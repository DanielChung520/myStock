from typing import Dict, List, Optional, Any
from langchain.evaluation import (
    load_evaluator,
    EvaluatorType
)
from langchain.schema import Document
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
import json

class Evaluator:
    def __init__(self):
        self.evaluators: Dict[str, Any] = {}
        self.metrics: Dict[str, Dict] = {}
        
    def create_evaluator(
        self,
        evaluator_id: str,
        evaluator_type: str,
        **kwargs
    ):
        """創建評估器"""
        evaluator = load_evaluator(evaluator_type, **kwargs)
        self.evaluators[evaluator_id] = evaluator
        return evaluator
    
    def evaluate_response(
        self,
        evaluator_id: str,
        prediction: str,
        reference: str
    ) -> Dict[str, Any]:
        """評估響應"""
        if evaluator_id not in self.evaluators:
            raise ValueError(f"Evaluator {evaluator_id} not found")
            
        return self.evaluators[evaluator_id].evaluate_strings(
            prediction=prediction,
            reference=reference
        )
    
    def evaluate_qa(
        self,
        evaluator_id: str,
        question: str,
        prediction: str,
        reference: str
    ) -> Dict[str, Any]:
        """評估問答"""
        if evaluator_id not in self.evaluators:
            raise ValueError(f"Evaluator {evaluator_id} not found")
            
        return self.evaluators[evaluator_id].evaluate_qa(
            question=question,
            prediction=prediction,
            reference=reference
        )
    
    def evaluate_documents(
        self,
        evaluator_id: str,
        documents: List[Document],
        query: str
    ) -> Dict[str, Any]:
        """評估文檔相關性"""
        if evaluator_id not in self.evaluators:
            raise ValueError(f"Evaluator {evaluator_id} not found")
            
        return self.evaluators[evaluator_id].evaluate_documents(
            documents=documents,
            query=query
        )
    
    def calculate_similarity(
        self,
        text1: str,
        text2: str,
        embeddings: Any
    ) -> float:
        """計算文本相似度"""
        vec1 = embeddings.embed_query(text1)
        vec2 = embeddings.embed_query(text2)
        return cosine_similarity([vec1], [vec2])[0][0]
    
    def evaluate_retrieval(
        self,
        retrieved_docs: List[Document],
        relevant_docs: List[Document],
        embeddings: Any
    ) -> Dict[str, float]:
        """評估檢索效果"""
        if not retrieved_docs or not relevant_docs:
            return {
                "precision": 0.0,
                "recall": 0.0,
                "f1": 0.0
            }
            
        # 計算相似度矩陣
        similarity_matrix = np.zeros((len(retrieved_docs), len(relevant_docs)))
        for i, doc1 in enumerate(retrieved_docs):
            for j, doc2 in enumerate(relevant_docs):
                similarity_matrix[i, j] = self.calculate_similarity(
                    doc1.page_content,
                    doc2.page_content,
                    embeddings
                )
        
        # 計算評估指標
        precision = np.mean(np.max(similarity_matrix, axis=1))
        recall = np.mean(np.max(similarity_matrix, axis=0))
        f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
        
        return {
            "precision": float(precision),
            "recall": float(recall),
            "f1": float(f1)
        }
    
    def evaluate_chain(
        self,
        chain_output: str,
        expected_output: str,
        metrics: List[str] = None
    ) -> Dict[str, float]:
        """評估鏈式處理結果"""
        if metrics is None:
            metrics = ["exact_match", "semantic_similarity"]
            
        results = {}
        
        if "exact_match" in metrics:
            results["exact_match"] = float(chain_output.strip() == expected_output.strip())
            
        if "semantic_similarity" in metrics:
            # 這裡需要實現語義相似度計算
            pass
            
        return results
    
    def save_evaluation_results(
        self,
        results: Dict[str, Any],
        file_path: str
    ):
        """保存評估結果"""
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
    
    def load_evaluation_results(
        self,
        file_path: str
    ) -> Dict[str, Any]:
        """載入評估結果"""
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f) 