from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any
from ....chat.chat_manager import ChatManager

router = APIRouter()
chat_manager = ChatManager()

class ChatCompletionRequest(BaseModel):
    role_name: str
    user_input: str
    provider_name: Optional[str] = None
    model_id: Optional[str] = None
    parameters: Optional[Dict[str, Any]] = None

@router.post("/completion")
async def create_chat_completion(request: ChatCompletionRequest):
    """
    創建聊天回應
    
    Args:
        request: 包含以下字段的請求體：
            - role_name: 角色名稱
            - user_input: 用戶輸入
            - provider_name: 可選的提供商名稱
            - model_id: 可選的模型ID
            - parameters: 可選的模型參數
            
    Returns:
        Dict: 包含回應內容的字典
    """
    try:
        # 使用 ChatManager 創建回應
        response = await chat_manager.create_chat_completion(
            role_name=request.role_name,
            user_input=request.user_input,
            provider_name=request.provider_name,
            model_id=request.model_id,
            **(request.parameters or {})
        )
        
        return {
            "status": "success",
            "data": response
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) 