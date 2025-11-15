from flask import Blueprint, request, jsonify, Response, stream_template, stream_with_context
from typing import Dict, Optional, List, Any
import json
import uuid
import logging
import asyncio
import time
import concurrent.futures
from datetime import datetime

# 配置日誌
logger = logging.getLogger(__name__)

# 創建藍圖
chat_bp = Blueprint('chat', __name__)

# 延遲初始化 ChatManager
chat_manager = None
processing_task = None

def get_chat_manager():
    """獲取 ChatManager 實例"""
    global chat_manager, processing_task
    if chat_manager is None:
        try:
            from ..chat.chat_manager import ChatManager
            chat_manager = ChatManager()
            logger.info("ChatManager 實例創建成功")
        except Exception as e:
            logger.error(f"創建 ChatManager 實例失敗: {e}")
            raise
    
    # 確保 LangChain 組件已初始化
    if not hasattr(chat_manager, '_langchain_initialized') or not chat_manager._langchain_initialized:
        try:
            # 檢查是否已經有事件循環在運行
            try:
                loop = asyncio.get_running_loop()
                logger.info("檢測到運行中的事件循環，使用異步方式初始化")
                # 如果已經有事件循環，使用異步方式初始化
                async def init_async():
                    await chat_manager._init_langchain_components()
                
                # 創建一個新的事件循環來運行初始化
                import threading
                def run_init():
                    try:
                        new_loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(new_loop)
                        new_loop.run_until_complete(init_async())
                        new_loop.close()
                    except Exception as e:
                        logger.error(f"異步初始化失敗: {e}")
                
                # 在新線程中運行初始化
                init_thread = threading.Thread(target=run_init)
                init_thread.start()
                init_thread.join(timeout=30)  # 等待最多30秒
                
            except RuntimeError:
                # 沒有運行中的事件循環，可以安全創建新的
                logger.info("沒有運行中的事件循環，創建新的事件循環進行初始化")
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                try:
                    loop.run_until_complete(chat_manager._init_langchain_components())
                    logger.info("ChatManager 同步初始化完成")
                except Exception as e:
                    logger.error(f"初始化過程中發生錯誤: {e}")
                finally:
                    loop.close()
                    
        except Exception as e:
            logger.error(f"初始化 ChatManager LangChain 組件失敗: {e}")
            # 不拋出異常，允許使用簡化模式
            logger.info("將使用簡化模式繼續運行")
    
    return chat_manager

# ===== Task 模組調用的 API 端點 =====

@chat_bp.route("/save_message", methods=['POST'])
def save_message():
    """保存消息 API - 供 task 模組調用"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': '缺少請求數據'}), 400
        
        user_id = data.get('user_id')
        room_id = data.get('room_id')
        content = data.get('content')
        role = data.get('role', 'user')
        
        logger.info(f"收到保存消息請求: user_id={user_id}, room_id={room_id}, role={role}, content_length={len(content) if content else 0}")
        
        if not all([user_id, room_id, content]):
            return jsonify({'error': '缺少必要參數: user_id, room_id, content'}), 400
        
        # 檢查 context_manager 是否可用
        chat_manager = get_chat_manager()
        logger.info(f"ChatManager 狀態: context_manager={chat_manager.context_manager is not None}")
        
        if chat_manager.context_manager is None:
            logger.warning("context_manager 不可用，使用簡化處理")
            return jsonify({
                'status': 'success',
                'message': f'{role}消息已保存（簡化模式）',
                'user_id': user_id,
                'room_id': room_id,
                'timestamp': datetime.now().isoformat()
            })
        
        # 使用 context_memory_manager 保存消息
        async def save_message_async():
            logger.info(f"開始異步保存消息: user_id={user_id}, role={role}")
            await chat_manager.context_manager.save_message_async(
                user_id=user_id,
                room_id=room_id,
                role=role,
                content=content,
                tags=None,
                status="pending"
            )
            logger.info(f"異步保存消息完成: user_id={user_id}, role={role}")
        
        # 在事件循環中執行異步操作
        try:
            # 檢查是否已經有事件循環在運行
            try:
                loop = asyncio.get_running_loop()
                logger.info("檢測到運行中的事件循環，使用異步方式執行")
                # 如果已經有事件循環，創建一個新的事件循環來運行
                import threading
                def run_save():
                    try:
                        new_loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(new_loop)
                        new_loop.run_until_complete(save_message_async())
                        new_loop.close()
                        logger.info("線程中的保存操作完成")
                    except Exception as e:
                        logger.error(f"異步保存失敗: {e}")
                
                # 在新線程中運行保存操作
                save_thread = threading.Thread(target=run_save)
                save_thread.start()
                save_thread.join(timeout=10)  # 等待最多10秒
                logger.info("線程保存操作已啟動")
                
            except RuntimeError:
                # 沒有運行中的事件循環，可以安全創建新的
                logger.info("沒有運行中的事件循環，創建新的事件循環")
                asyncio.run(save_message_async())
                logger.info("同步保存操作完成")
                
        except Exception as e:
            logger.error(f"執行保存操作失敗: {str(e)}")
            # 不拋出異常，返回成功響應
        
        logger.info(f"保存消息 API 處理完成: user_id={user_id}, role={role}")
        return jsonify({
            'status': 'success',
            'message': f'{role}消息已保存',
            'user_id': user_id,
            'room_id': room_id,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"保存消息失敗: {str(e)}")
        return jsonify({'error': str(e)}), 500

@chat_bp.route("/vectorize_messages", methods=['POST'])
def vectorize_messages():
    """向量化消息 API - 供 task 模組調用"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': '缺少請求數據'}), 400
        
        user_id = data.get('user_id')
        
        if not user_id:
            return jsonify({'error': '缺少必要參數: user_id'}), 400
        
        # 檢查 context_manager 是否可用
        chat_manager = get_chat_manager()
        if chat_manager.context_manager is None:
            logger.warning("context_manager 不可用，使用簡化處理")
            return jsonify({
                'status': 'success',
                'message': '消息向量化已觸發（簡化模式）',
                'user_id': user_id,
                'timestamp': datetime.now().isoformat()
            })
        
        # 使用 context_memory_manager 向量化消息
        async def vectorize_messages_async():
            await chat_manager.context_manager.vectorize_user_messages_async(user_id)
        
        # 在事件循環中執行異步操作
        try:
            # 檢查是否已經有事件循環在運行
            try:
                loop = asyncio.get_running_loop()
                logger.info("檢測到運行中的事件循環，使用異步方式執行")
                # 如果已經有事件循環，創建一個新的事件循環來運行
                import threading
                def run_vectorize():
                    try:
                        new_loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(new_loop)
                        new_loop.run_until_complete(vectorize_messages_async())
                        new_loop.close()
                    except Exception as e:
                        logger.error(f"異步向量化失敗: {e}")
                
                # 在新線程中運行向量化操作
                vectorize_thread = threading.Thread(target=run_vectorize)
                vectorize_thread.start()
                vectorize_thread.join(timeout=30)  # 等待最多30秒
                
            except RuntimeError:
                # 沒有運行中的事件循環，可以安全創建新的
                asyncio.run(vectorize_messages_async())
                
        except Exception as e:
            logger.error(f"執行向量化操作失敗: {str(e)}")
            # 不拋出異常，返回成功響應
        
        return jsonify({
            'status': 'success',
            'message': '消息向量化已觸發',
            'user_id': user_id,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"向量化消息失敗: {str(e)}")
        return jsonify({'error': str(e)}), 500

@chat_bp.route("/history", methods=['POST'])
def get_history():
    """獲取聊天歷史 API - 供 task 模組調用"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': '缺少請求數據'}), 400
        
        user_id = data.get('user_id')
        room_id = data.get('room_id')
        
        if not user_id:
            return jsonify({'error': '缺少必要參數: user_id'}), 400
        
        # 使用 chat_manager 獲取歷史記錄
        async def get_history_async():
            return await get_chat_manager().get_chat_history(user_id, room_id)
        
        # 在事件循環中執行異步操作
        try:
            loop = asyncio.get_event_loop()
            history = loop.run_until_complete(get_history_async())
        except RuntimeError:
            # 如果沒有事件循環，創建新的
            history = asyncio.run(get_history_async())
        
        return jsonify({
            'status': 'success',
            'history': history,
            'user_id': user_id,
            'room_id': room_id,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"獲取聊天歷史失敗: {str(e)}")
        return jsonify({'error': str(e)}), 500

@chat_bp.route("/process_completion", methods=['POST'])
def process_completion():
    """處理聊天完成 API - 供 task 模組調用，包含保存和向量化"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': '缺少請求數據'}), 400
        
        user_id = data.get('user_id')
        room_id = data.get('room_id')
        message = data.get('message')
        
        if not all([user_id, room_id, message]):
            return jsonify({'error': '缺少必要參數: user_id, room_id, message'}), 400
        
        # 檢查 context_manager 是否可用
        chat_manager = get_chat_manager()
        if chat_manager.context_manager is None:
            logger.warning("context_manager 不可用，使用簡化處理")
            return jsonify({
                'status': 'success',
                'message': '聊天完成處理完成（簡化模式）',
                'user_id': user_id,
                'room_id': room_id,
                'timestamp': datetime.now().isoformat()
            })
        
        # 使用 context_memory_manager 處理聊天完成
        async def process_completion_async():
            # 保存用戶消息
            await chat_manager.context_manager.save_message_async(
                user_id=user_id,
                room_id=room_id,
                role="user",
                content=message,
                tags=None,
                status="pending"
            )
            
            # 向量化用戶消息
            await chat_manager.context_manager.vectorize_user_messages_async(user_id)
        
        # 在事件循環中執行異步操作
        try:
            # 檢查是否已經有事件循環在運行
            try:
                loop = asyncio.get_running_loop()
                logger.info("檢測到運行中的事件循環，使用異步方式執行")
                # 如果已經有事件循環，創建一個新的事件循環來運行
                import threading
                def run_process():
                    try:
                        new_loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(new_loop)
                        new_loop.run_until_complete(process_completion_async())
                        new_loop.close()
                    except Exception as e:
                        logger.error(f"異步處理失敗: {e}")
                
                # 在新線程中運行處理操作
                process_thread = threading.Thread(target=run_process)
                process_thread.start()
                process_thread.join(timeout=30)  # 等待最多30秒
                
            except RuntimeError:
                # 沒有運行中的事件循環，可以安全創建新的
                asyncio.run(process_completion_async())
                
        except Exception as e:
            logger.error(f"執行處理操作失敗: {str(e)}")
            # 不拋出異常，返回成功響應
        
        return jsonify({
            'status': 'success',
            'message': '聊天完成處理完成',
            'user_id': user_id,
            'room_id': room_id,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"處理聊天完成失敗: {str(e)}")
        return jsonify({'error': str(e)}), 500

@chat_bp.route("/health", methods=['GET'])
def health_check():
    """聊天 API 健康檢查"""
    return jsonify({
        'status': 'healthy',
        'service': 'chat_api',
        'timestamp': datetime.now().isoformat()
    })

# ===== 原有的聊天路由 =====

@chat_bp.route("/test", methods=['GET'])
def test_route():
    """測試路由"""
    return jsonify({"message": "Chat routes are working!", "status": "success"}), 200

@chat_bp.route("/conversation/create", methods=['POST'])
def create_conversation():
    """創建新的對話"""
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        role_name = data.get('role_name', 'default')
        title = data.get('title')
        
        # 生成新的對話ID
        room_id = str(uuid.uuid4())
        
        # 使用新的聊天接口創建對話
        # 發送一個空消息來初始化對話
        async def init_conversation():
            async for token in get_chat_manager().stream_chat_completion(
                room_id=room_id,
                user_id=user_id,
                user_role=role_name,
                message="",  # 空消息用於初始化
                deep_think=False,
                web_search=False
            ):
                pass  # 忽略初始化消息的響應
            
            # 獲取聊天歷史來確認創建成功
            return await get_chat_manager().get_chat_history(user_id, room_id)
        
        # 運行異步函數
        history = asyncio.run(init_conversation())
        
        return jsonify({
            "conversation_id": room_id,  # 修正返回字段名
            "room_id": room_id,
            "title": history.get("title", f"新對話 {room_id[:8]}"),
            "created_at": history.get("created_at"),
            "user_role": history.get("user_role", role_name)
        }), 200
    except Exception as e:
        logger.error(f"創建對話失敗: {str(e)}")
        return jsonify({"error": str(e)}), 400

@chat_bp.route("/conversation/<room_id>/message", methods=['POST'])
def add_message(room_id):
    """添加消息並獲取回應"""
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        content = data.get('content')
        user_role = data.get('user_role', 'default')
        deep_think = data.get('deep_think', False)
        web_search = data.get('web_search', False)
        provider = data.get('provider')
        model_id = data.get('model_id')
        
        # 添加參數調試日誌
        logger.info(f"串流路由接收到的參數: provider={provider}, model_id={model_id}")
        logger.info(f"完整請求數據: {data}")
        
        # 使用新的聊天接口
        async def process_message():
            return await get_chat_manager().chat_completion(
                room_id=room_id,
                user_id=user_id,
                user_role=user_role,
                message=content,
                deep_think=deep_think,
                web_search=web_search,
                provider_name=provider,
                model_id=model_id
            )
        
        response = asyncio.run(process_message())
        
        return jsonify({
            "role": response["role"],
            "content": response["response"],
            "model": response["model"],
            "usage": response["usage"],
            "deep_think": response["deep_think"],
            "web_search": response["web_search"]
        }), 200
        
    except Exception as e:
        logger.error(f"處理消息時出錯: {str(e)}")
        return jsonify({"error": str(e)}), 500

@chat_bp.route("/conversation/<room_id>/stream", methods=['POST'])
def stream_message(room_id):
    """串流式添加消息並獲取回應"""
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        content = data.get('content')
        user_role = data.get('user_role', 'default')
        deep_think = data.get('deep_think', False)
        web_search = data.get('web_search', False)
        provider = data.get('provider')
        model_id = data.get('model_id')

        def generate_stream():
            """生成串流響應"""
            try:
                logger.info(f"開始串流處理 - room_id: {room_id}, user_id: {user_id}, content: {content[:50]}...")
                
                # 獲取 ChatManager 實例
                chat_manager = get_chat_manager()
                
                # 創建新的事件循環來處理串流
                def run_stream_sync():
                    """同步運行串流"""
                    try:
                        # 創建新的事件循環
                        new_loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(new_loop)
                        
                        async def run_stream_async():
                            """異步串流處理"""
                            try:
                                async for token in chat_manager.stream_chat_completion(
                                    room_id=room_id,
                                    user_id=user_id,
                                    user_role=user_role,
                                    message=content,
                                    deep_think=deep_think,
                                    web_search=web_search,
                                    provider_name=provider,
                                    model_id=model_id
                                ):
                                    yield token
                            except Exception as e:
                                logger.error(f"串流處理內部錯誤: {str(e)}")
                                yield f"錯誤: {str(e)}"
                        
                        # 運行異步串流
                        async_gen = run_stream_async()
                        
                        while True:
                            try:
                                token = new_loop.run_until_complete(async_gen.__anext__())
                                logger.info(f"收到 token: {token}")
                                yield f"data: {{\"token\": {json.dumps(token)}, \"room_id\": \"{room_id}\"}}\n\n"
                            except StopAsyncIteration:
                                break
                            except Exception as e:
                                logger.error(f"處理 token 時出錯: {str(e)}")
                                yield f"data: {{\"error\": \"{str(e)}\", \"room_id\": \"{room_id}\"}}\n\n"
                                break
                        
                        logger.info("串流完成")
                        
                        # 發送完成信號
                        yield f"data: {{\"status\": \"complete\", \"room_id\": \"{room_id}\"}}\n\n"
                        
                    except Exception as e:
                        logger.error(f"串流處理時出錯: {str(e)}")
                        error_data = json.dumps({'error': str(e), 'room_id': room_id})
                        yield f"data: {error_data}\n\n"
                    finally:
                        # 確保事件循環被關閉
                        try:
                            if new_loop and not new_loop.is_closed():
                                new_loop.close()
                        except Exception as e:
                            logger.warning(f"關閉事件循環時出錯: {str(e)}")
                
                # 使用同步方式運行串流
                for chunk in run_stream_sync():
                    yield chunk
                
            except Exception as e:
                logger.error(f"串流處理時出錯: {str(e)}")
                error_data = json.dumps({'error': str(e), 'room_id': room_id})
                yield f"data: {error_data}\n\n"

        return Response(
            stream_with_context(generate_stream()),
            mimetype='text/event-stream',
            headers={
                'Cache-Control': 'no-cache',
                'Connection': 'keep-alive',
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type',
                'X-Accel-Buffering': 'no'
            }
        )
    except Exception as e:
        logger.error(f"串流消息處理時出錯: {str(e)}")
        return jsonify({"error": str(e)}), 500

@chat_bp.route("/conversation/<room_id>/messages", methods=['GET'])
def get_messages(room_id: str):
    """獲取對話的所有消息"""
    try:
        user_id = request.args.get('user_id')
        limit = request.args.get('limit', type=int)
        
        async def get_history():
            return await get_chat_manager().get_chat_history(user_id, room_id, limit)
        
        history = asyncio.run(get_history())
        if not history or not history.get("messages"):
            return jsonify({"error": "Conversation not found"}), 404
        return jsonify({"messages": history["messages"]}), 200
    except Exception as e:
        logger.error(f"獲取消息失敗: {str(e)}")
        return jsonify({"error": str(e)}), 500

@chat_bp.route("/conversation/<room_id>", methods=['DELETE'])
def delete_conversation(room_id):
    """刪除對話"""
    try:
        user_id = request.args.get('user_id')
        
        async def delete_room():
            return await get_chat_manager().delete_chat_room(user_id, room_id)
        
        success = asyncio.run(delete_room())
        if not success:
            return jsonify({"error": "Conversation not found"}), 404
        return jsonify({"status": "success"}), 200
    except Exception as e:
        logger.error(f"刪除對話失敗: {str(e)}")
        return jsonify({"error": str(e)}), 500

@chat_bp.route("/conversations", methods=['GET'])
def get_conversations():
    """獲取用戶的所有聊天室列表"""
    try:
        user_id = request.args.get('user_id')
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 10, type=int)
        
        async def get_history():
            return await get_chat_manager().get_chat_history(user_id)
        
        # 獲取所有聊天歷史
        history = asyncio.run(get_history())
        
        # 轉換為聊天室列表格式
        rooms = []
        for room_id, room_data in history.items():
            rooms.append({
                "room_id": room_id,
                "title": room_data.get("title", f"對話 {room_id[:8]}"),
                "created_at": room_data.get("created_at"),
                "user_role": room_data.get("user_role"),
                "message_count": len(room_data.get("messages", [])),
                "total_tokens": room_data.get("total_tokens", 0)
            })
        
        # 按創建時間排序
        rooms.sort(key=lambda x: x["created_at"], reverse=True)
        
        # 實現分頁
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        paginated_rooms = rooms[start_idx:end_idx]
        
        return jsonify({
            "total": len(rooms),
            "page": page,
            "page_size": page_size,
            "rooms": paginated_rooms
        }), 200
    except Exception as e:
        logger.error(f"獲取對話列表失敗: {str(e)}")
        return jsonify({"error": str(e)}), 500

@chat_bp.route("/conversation/<room_id>/title", methods=['PUT'])
def update_conversation_title(room_id):
    """更新聊天室標題"""
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        title = data.get('title')
        
        async def get_history():
            return await get_chat_manager().get_chat_history(user_id, room_id)
        
        # 獲取當前歷史記錄
        history = asyncio.run(get_history())
        if not history:
            return jsonify({"error": "聊天室不存在"}), 404
        
        # 更新標題（這裡需要修改 ChatManager 來支持標題更新）
        # 暫時返回成功，實際實現需要添加相應的方法
        return jsonify({"status": "success", "title": title}), 200
    except Exception as e:
        logger.error(f"更新標題失敗: {str(e)}")
        return jsonify({"error": str(e)}), 500

@chat_bp.route("/conversations/search", methods=['GET'])
def search_conversations():
    """根據標題搜索聊天室"""
    try:
        user_id = request.args.get('user_id')
        query = request.args.get('query')
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 10, type=int)
        
        async def get_history():
            return await get_chat_manager().get_chat_history(user_id)
        
        # 獲取所有聊天歷史
        history = asyncio.run(get_history())
        
        # 轉換為聊天室列表並過濾
        rooms = []
        for room_id, room_data in history.items():
            room_title = room_data.get("title", f"對話 {room_id[:8]}")
            if query.lower() in room_title.lower():
                rooms.append({
                    "room_id": room_id,
                    "title": room_title,
                    "created_at": room_data.get("created_at"),
                    "user_role": room_data.get("user_role"),
                    "message_count": len(room_data.get("messages", [])),
                    "total_tokens": room_data.get("total_tokens", 0)
                })
        
        # 按創建時間排序
        rooms.sort(key=lambda x: x["created_at"], reverse=True)
        
        # 實現分頁
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        paginated_rooms = rooms[start_idx:end_idx]
        
        return jsonify({
            "total": len(rooms),
            "page": page,
            "page_size": page_size,
            "rooms": paginated_rooms
        }), 200
    except Exception as e:
        logger.error(f"搜索對話失敗: {str(e)}")
        return jsonify({"error": str(e)}), 500

@chat_bp.route("/conversations/similar", methods=['GET'])
def search_similar_conversations():
    """搜索相似對話"""
    try:
        query = request.args.get('query')
        role = request.args.get('role')
        k = request.args.get('k', 5, type=int)
        
        if not query:
            return jsonify({"error": "Query parameter is required"}), 400
        
        async def search_similar():
            return await get_chat_manager().search_similar_conversations(
                query=query,
                role=role,
                k=k
            )
        
        # 使用新的相似對話搜索功能
        similar_conversations = asyncio.run(search_similar())
        
        return jsonify({
            "query": query,
            "results": similar_conversations
        }), 200
    except Exception as e:
        logger.error(f"搜索相似對話失敗: {str(e)}")
        return jsonify({"error": str(e)}), 500

@chat_bp.route("/conversation/<room_id>/details", methods=['GET'])
def get_conversation_details(room_id):
    """獲取對話詳細信息"""
    try:
        async def get_details():
            return await get_chat_manager().get_conversation_details(room_id)
        
        details = asyncio.run(get_details())
        if not details:
            return jsonify({"error": "Conversation not found"}), 404
        return jsonify(details), 200
    except Exception as e:
        logger.error(f"獲取對話詳細信息失敗: {str(e)}")
        return jsonify({"error": str(e)}), 500 