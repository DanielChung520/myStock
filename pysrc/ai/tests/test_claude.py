import asyncio
import sys
import os
from pathlib import Path

# 添加項目根目錄到 Python 路徑
project_root = Path(__file__).parent.parent.parent.parent
sys.path.append(str(project_root))

from pysrc.ai.core.ai_model import AIModel

async def test_claude_embedding():
    try:
        print("初始化 AI 模型...")
        ai_model = AIModel()
        
        # 測試文本
        test_text = "這是一個測試文本，用於驗證 Claude 的文本嵌入功能。"
        
        print(f"\n測試文本: {test_text}")
        print("\n正在生成向量...")
        
        # 使用 Claude 生成向量
        embedding = await ai_model.get_embedding(
            text=test_text,
            provider_name="claude",
            model_id="claude-3-sonnet-20240229"
        )
        
        print("\n生成的向量:")
        print(f"向量維度: {len(embedding)}")
        print(f"向量前5個元素: {embedding[:5]}")
        print(f"向量後5個元素: {embedding[-5:]}")
        
        # 驗證向量
        assert len(embedding) == 1536, f"向量維度應為1536，實際為{len(embedding)}"
        assert all(isinstance(x, float) for x in embedding), "所有元素都應該是浮點數"
        assert all(-1 <= x <= 1 for x in embedding), "所有元素都應該在-1到1之間"
        
        print("\n測試成功！")
        return True
        
    except Exception as e:
        print(f"\n測試失敗: {str(e)}")
        return False

if __name__ == "__main__":
    asyncio.run(test_claude_embedding()) 