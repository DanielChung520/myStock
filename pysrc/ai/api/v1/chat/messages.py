from flask import Blueprint, request, jsonify
from ....chat.chat_manager import ChatManager

# 創建藍圖
messages_bp = Blueprint('messages', __name__)
chat_manager = ChatManager()

@messages_bp.route('/conversation', methods=['POST'])
async def create_conversation():
    """創建新的對話"""
    data = request.get_json()
    result = await chat_manager.create_conversation(
        role_name=data.get('role_name'),
        title=data.get('title'),
        system_prompt=data.get('system_prompt')
    )
    return jsonify(result), 201

@messages_bp.route('/conversation/<string:conversation_id>/message', methods=['POST'])
async def send_message():
    """發送消息並獲取回應"""
    data = request.get_json()
    conversation_id = request.view_args['conversation_id']
    
    try:
        response = await chat_manager.send_message(
            conversation_id=conversation_id,
            message=data.get('message'),
            role_name=data.get('role_name')
        )
        return jsonify(response), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@messages_bp.route('/conversation/<string:conversation_id>/history', methods=['GET'])
def get_conversation_history():
    """獲取對話歷史"""
    conversation_id = request.view_args['conversation_id']
    try:
        history = chat_manager.get_conversation_history(conversation_id)
        return jsonify(history), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@messages_bp.route('/conversation/<string:conversation_id>', methods=['DELETE'])
def delete_conversation():
    """刪除對話"""
    conversation_id = request.view_args['conversation_id']
    try:
        chat_manager.delete_conversation(conversation_id)
        return jsonify({"message": "對話刪除成功"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500 