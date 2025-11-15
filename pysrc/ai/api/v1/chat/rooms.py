from flask import Blueprint, request, jsonify
from ....core.ai_room import ai_room_manager

# 創建藍圖
rooms_bp = Blueprint('rooms', __name__)

@rooms_bp.route('/', methods=['GET'])
def get_ai_role_rooms():
    """獲取所有 AI 角色房間列表"""
    try:
        rooms = ai_room_manager._load_ai_role_room()
        return jsonify(rooms), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@rooms_bp.route('/<string:role_name>/titles', methods=['GET'])
def get_titles_by_role_name(role_name):
    """根據 role_name 獲取對應的 title 列表"""
    try:
        titles = ai_room_manager.get_title_list_by_role_name(role_name)
        return jsonify(titles), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@rooms_bp.route('/<string:role_name>/<string:title>', methods=['GET'])
def get_room_content(role_name, title):
    """根據 role_name 和 title 獲取 content 內容"""
    try:
        content = ai_room_manager.get_content_by_role_name_and_title(role_name, title)
        if content is not None:
            return jsonify({"content": content}), 200
        return jsonify({"error": "內容不存在"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@rooms_bp.route('/', methods=['POST'])
def add_ai_role_room():
    """新增 AI 角色房間"""
    try:
        data = request.get_json()
        if ai_room_manager.add_new_ai_role_room(data):
            return jsonify({"message": "角色房間新增成功"}), 201
        return jsonify({"error": "角色房間新增失敗"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@rooms_bp.route('/<string:role_name>/<string:title>', methods=['PUT'])
def update_ai_role_room(role_name, title):
    """更新 AI 角色房間"""
    try:
        data = request.get_json()
        if ai_room_manager.update_ai_role_room(role_name, title, data):
            return jsonify({"message": "角色房間更新成功"}), 200
        return jsonify({"error": "角色房間更新失敗或不存在"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@rooms_bp.route('/<string:role_name>/<string:title>', methods=['DELETE'])
def delete_ai_role_room(role_name, title):
    """軟刪除 AI 角色房間"""
    try:
        if ai_room_manager.soft_delete_ai_role_room(role_name, title):
            return jsonify({"message": "角色房間軟刪除成功"}), 200
        return jsonify({"error": "角色房間軟刪除失敗或不存在"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@rooms_bp.route('/cleanup', methods=['POST'])
def cleanup_expired_rooms():
    """硬刪除過期的角色房間"""
    try:
        if ai_room_manager.hard_delete_expired_roles():
            return jsonify({"message": "過期角色房間清理成功"}), 200
        return jsonify({"message": "無過期角色房間需要清理"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500 