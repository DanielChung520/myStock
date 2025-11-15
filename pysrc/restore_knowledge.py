#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import asyncio
from pathlib import Path
import json

# 添加路徑以便導入模組
sys.path.append('.')

from vector.vectorService import MLModel
from rag.utils.text_extractor import TextExtractor
from rag.utils.text_processor import TextProcessor
import numpy as np

async def restore_knowledge_data():
    """恢復知識庫數據"""
    print("開始恢復知識庫數據...")
    
    # 初始化服務
    vector_service = MLModel()
    text_extractor = TextExtractor()
    text_processor = TextProcessor()
    
    # 讀取文檔元數據
    metadata_file = Path("rag/knowledge/metadata/default_list.json")
    with open(metadata_file, 'r', encoding='utf-8') as f:
        metadata = json.load(f)
    
    print(f"找到 {len(metadata['km_list'])} 個文檔")
    
    for doc in metadata['km_list']:
        if doc['status'] == 'completed':
            try:
                print(f"\n處理文檔: {doc['title']}")
                
                # 構建文件路徑
                file_path = Path(f"rag/knowledge/documents/default/{doc['id']}_{doc['original_name']}")
                
                if not file_path.exists():
                    print(f"文件不存在: {file_path}")
                    continue
                
                print(f"提取文本: {file_path}")
                # 提取文本
                text = await text_extractor.extract_text(str(file_path), doc['source_type'])
                if not text:
                    print("文本提取失敗")
                    continue
                
                print(f"文本長度: {len(text)} 字符")
                
                # 文本分段
                chunks = text_processor.split_text(text)
                print(f"分段數量: {len(chunks)}")
                
                # 生成向量嵌入（使用隨機向量作為示例）
                embeddings = []
                for i, chunk in enumerate(chunks):
                    # 使用隨機向量
                    embedding = np.random.rand(384).astype(np.float32)
                    embeddings.append(embedding)
                    if (i + 1) % 5 == 0:
                        print(f"生成向量進度: {i + 1}/{len(chunks)}")
                
                print(f"生成 {len(embeddings)} 個向量")
                
                # 存儲到向量數據庫
                print("存儲到向量數據庫...")
                doc_info = doc.copy()
                doc_info['file_path'] = str(file_path)
                doc_info['role'] = 'default'
                
                # 將 tags 列表轉換為字符串
                if 'tags' in doc_info and isinstance(doc_info['tags'], list):
                    doc_info['tags'] = ', '.join(doc_info['tags'])
                
                result = vector_service.store_knowledge_document(
                    doc_info,
                    chunks,
                    embeddings
                )
                
                if result['status'] == 'success':
                    print(f"✅ 成功恢復文檔: {doc['title']}")
                else:
                    print(f"❌ 恢復失敗: {result.get('message', '未知錯誤')}")
                    
            except Exception as e:
                print(f"❌ 處理文檔時發生錯誤: {str(e)}")
                continue
    
    # 驗證結果
    print("\n" + "="*50)
    print("驗證恢復結果")
    print("="*50)
    
    docs_count = vector_service.collections["knowledge_docs"].count()
    chunks_count = vector_service.collections["knowledge_chunks"].count()
    
    print(f"知識文檔數量: {docs_count}")
    print(f"文檔分段數量: {chunks_count}")
    
    if docs_count > 0:
        # 測試查詢
        print("\n測試查詢功能:")
        result = vector_service.query_data("投資", "knowledge_docs", n_results=2)
        print(f"查詢結果: {result['status']} - {result['message']}")
        
        if result['results'] and result['results']['ids']:
            print(f"找到文檔: {result['results']['ids']}")
    
    print("恢復完成！")

if __name__ == "__main__":
    asyncio.run(restore_knowledge_data()) 