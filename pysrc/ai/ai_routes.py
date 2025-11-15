from flask import Blueprint, request, jsonify, current_app
from flask_cors import CORS
from . import ai_roles_manager, ai_room_manager, ai_model
from .aiAnalysis_service import AiAnalysysService
import logging

# 創建日誌記錄器
logger = logging.getLogger(__name__)

# 創建藍圖
ai_bp = Blueprint('ai', __name__)
CORS(ai_bp)

# 註冊聊天相關路由
print("=== 開始註冊聊天相關路由 ===")
try:
    print("正在導入 chat_bp...")
    from .api.chat_routes import chat_bp
    print(f"chat_bp 導入成功: {chat_bp}")
    print(f"chat_bp 名稱: {chat_bp.name}")
    print(f"chat_bp URL 前綴: {getattr(chat_bp, 'url_prefix', 'None')}")
    
    # 添加 URL 前綴以避免路由衝突
    ai_bp.register_blueprint(chat_bp, url_prefix='/chat')
    print("chat_bp 註冊成功，URL 前綴: /chat")
    logger.info("Chat blueprint registered successfully with URL prefix /chat")
    print("=== 聊天相關路由註冊完成 ===")
        
except ImportError as e:
    print(f"導入 chat_bp 失敗: {e}")
    logger.error(f"Failed to import chat_bp: {e}")
except Exception as e:
    print(f"註冊 chat_bp 失敗: {e}")
    logger.error(f"Failed to register chat_bp: {e}")

@ai_bp.before_request
def before_request():
    """每個請求前的處理"""
    logger.info(f"Processing request: {request.method} {request.path}")

@ai_bp.after_request
def after_request(response):
    """每個請求後的處理"""
    logger.info(f"Request completed with status: {response.status}")
    return response

# AI 角色相關路由
@ai_bp.route('/roles', methods=['GET'])
def get_ai_roles():
    """獲取所有 AI 角色列表"""
    try:
        include_inactive = request.args.get('include_inactive', 'false').lower() == 'true'
        roles = ai_roles_manager.get_all_ai_roles(include_inactive=include_inactive)
        return jsonify(roles), 200
    except Exception as e:
        logger.error(f"獲取 AI 角色列表失敗: {str(e)}")
        return jsonify({"error": str(e)}), 500

@ai_bp.route('/roles/<string:role_name>', methods=['GET'])
def get_ai_role(role_name):
    """根據角色名稱獲取特定 AI 角色資料"""
    try:
        logger.info(f"嘗試獲取角色: {role_name}")
        role = ai_roles_manager.get_ai_role_by_name(role_name)
        if role:
            logger.info(f"成功獲取角色: {role_name}")
            return jsonify(role), 200
        logger.warning(f"角色不存在: {role_name}")
        return jsonify({"error": "角色不存在"}), 404
    except Exception as e:
        logger.error(f"獲取角色 {role_name} 失敗: {str(e)}")
        return jsonify({"error": str(e)}), 500

@ai_bp.route('/roles', methods=['POST'])
def add_ai_role():
    """新增 AI 角色"""
    try:
        data = request.get_json()
        if ai_roles_manager.add_new_ai_role(data):
            return jsonify({"message": "角色新增成功"}), 201
        return jsonify({"error": "角色新增失敗"}), 500
    except Exception as e:
        logger.error(f"新增角色失敗: {str(e)}")
        return jsonify({"error": str(e)}), 500

@ai_bp.route('/roles/<string:role_name>', methods=['PUT'])
def update_ai_role(role_name):
    """更新 AI 角色"""
    try:
        data = request.get_json()
        if ai_roles_manager.update_existing_ai_role(role_name, data):
            return jsonify({"message": "角色更新成功"}), 200
        return jsonify({"error": "角色更新失敗或角色不存在"}), 500
    except Exception as e:
        logger.error(f"更新角色 {role_name} 失敗: {str(e)}")
        return jsonify({"error": str(e)}), 500

@ai_bp.route('/roles/<string:role_name>', methods=['DELETE'])
def delete_ai_role(role_name):
    """刪除 AI 角色"""
    try:
        if ai_roles_manager.delete_ai_role(role_name):
            return jsonify({"message": "角色刪除成功"}), 200
        return jsonify({"error": "角色刪除失敗"}), 500
    except Exception as e:
        logger.error(f"刪除角色 {role_name} 失敗: {str(e)}")
        return jsonify({"error": str(e)}), 500

# 聊天室相關路由
@ai_bp.route('/rooms', methods=['GET'])
def get_ai_role_rooms():
    """獲取所有 AI 角色房間列表"""
    try:
        rooms = ai_room_manager._load_ai_role_room()
        return jsonify(rooms), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@ai_bp.route('/rooms/<string:role_name>/titles', methods=['GET'])
def get_titles_by_role_name(role_name):
    """根據 role_name 獲取對應的 title 列表"""
    try:
        titles = ai_room_manager.get_title_list_by_role_name(role_name)
        return jsonify(titles), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@ai_bp.route('/rooms/<string:role_name>/<string:title>', methods=['GET'])
def get_room_content(role_name, title):
    """根據 role_name 和 title 獲取 content 內容"""
    try:
        content = ai_room_manager.get_content_by_role_name_and_title(role_name, title)
        if content is not None:
            return jsonify({"content": content}), 200
        return jsonify({"error": "內容不存在"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@ai_bp.route('/rooms', methods=['POST'])
def add_ai_role_room():
    """新增 AI 角色房間"""
    try:
        data = request.get_json()
        if ai_room_manager.add_new_ai_role_room(data):
            return jsonify({"message": "角色房間新增成功"}), 201
        return jsonify({"error": "角色房間新增失敗"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@ai_bp.route('/rooms/<string:role_name>/<string:title>', methods=['PUT'])
def update_ai_role_room(role_name, title):
    """更新 AI 角色房間"""
    try:
        data = request.get_json()
        if ai_room_manager.update_ai_role_room(role_name, title, data):
            return jsonify({"message": "角色房間更新成功"}), 200
        return jsonify({"error": "角色房間更新失敗或不存在"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@ai_bp.route('/rooms/<string:role_name>/<string:title>', methods=['DELETE'])
def delete_ai_role_room(role_name, title):
    """軟刪除 AI 角色房間"""
    try:
        if ai_room_manager.soft_delete_ai_role_room(role_name, title):
            return jsonify({"message": "角色房間軟刪除成功"}), 200
        return jsonify({"error": "角色房間軟刪除失敗或不存在"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@ai_bp.route('/rooms/cleanup', methods=['POST'])
def cleanup_expired_rooms():
    """硬刪除過期的角色房間"""
    try:
        if ai_room_manager.hard_delete_expired_roles():
            return jsonify({"message": "過期角色房間清理成功"}), 200
        return jsonify({"message": "無過期角色房間需要清理"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# LLM 模型相關路由
@ai_bp.route('/llm/models', methods=['GET'])
def get_available_models():
    """獲取所有可用的 LLM 模型列表"""
    try:
        include_inactive = request.args.get('include_inactive', 'false').lower() == 'true'
        models = ai_model.get_available_models(include_inactive=include_inactive)
        return jsonify(models), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@ai_bp.route('/llm/models/<string:provider_name>', methods=['GET'])
def get_provider_models(provider_name):
    """獲取特定提供商的模型配置"""
    try:
        model_id = request.args.get('model_id')
        config = ai_model.get_model_config(provider_name, model_id)
        return jsonify(config), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@ai_bp.route('/llm/chat', methods=['POST'])
def create_chat_completion():
    """創建聊天對話"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "請求體不能為空"}), 400

        messages = data.get('messages')
        if not messages:
            return jsonify({"error": "消息不能為空"}), 400

        provider_name = data.get('provider')
        model_id = data.get('model_id')
        
        params = {
            key: data[key] 
            for key in ['temperature', 'max_tokens', 'top_p', 'frequency_penalty', 'presence_penalty'] 
            if key in data
        }

        response = ai_model.create_chat_completion(
            messages=messages,
            provider_name=provider_name,
            model_id=model_id,
            **params
        )
        
        return jsonify({
            "id": response.id,
            "created": response.created,
            "model": response.model,
            "response": response.choices[0].message.content,
            "usage": {
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens
            }
        }), 200
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# 分析相關路由
@ai_bp.route('/analysis/moving-avg-config', methods=['GET'])
def get_moving_avg_config():
    """獲取移動平均配置"""
    config_id = request.args.get('config_id')
    if config_id:
        config_id = int(config_id)
    config = AiAnalysysService.get_moving_avg_config(config_id)
    return jsonify(config), 200

@ai_bp.route('/analysis/moving-avg-config', methods=['POST'])
def create_moving_avg_config():
    """創建移動平均配置"""
    data = request.get_json()
    config = AiAnalysysService.create_moving_avg_config(
        mav_type=data.get('mav_type'),
        group_idx=data.get('group_idx'),
        period=data.get('period'),
        matype=data.get('matype', 0),
        activate=data.get('activate', 1)
    )
    return jsonify(config), 201

@ai_bp.route('/analysis/moving-avg-config/<int:config_id>', methods=['PUT'])
def update_moving_avg_config(config_id):
    """更新移動平均配置"""
    data = request.get_json()
    config = AiAnalysysService.update_moving_avg_config(config_id, data)
    if config:
        return jsonify(config), 200
    return jsonify({"error": "配置不存在"}), 404

@ai_bp.route('/analysis/moving-avg-config/<int:config_id>', methods=['DELETE'])
def delete_moving_avg_config(config_id):
    """刪除移動平均配置"""
    count = AiAnalysysService.delete_moving_avg_config(config_id)
    if count:
        return jsonify({"message": "配置刪除成功"}), 200
    return jsonify({"error": "配置不存在"}), 404

@ai_bp.route('/analysis/stock', methods=['GET'])
def get_stock_analysis():
    """獲取股票技術分析記錄"""
    ticker = request.args.get('ticker')
    days = request.args.get('days', 1000, type=int)
    analysis = AiAnalysysService.get_stock_analysis(ticker=ticker, days=days)
    return jsonify(analysis), 200

@ai_bp.route('/analysis/stock/latest/<string:ticker>', methods=['GET'])
def get_latest_stock_analysis(ticker):
    """獲取最新的股票技術分析記錄"""
    analysis = AiAnalysysService.get_latest_stock_analysis(ticker)
    if analysis:
        return jsonify(analysis), 200
    return jsonify({"error": "找不到分析記錄"}), 404

@ai_bp.route('/analysis/stock/pattern', methods=['GET'])
def get_stock_analysis_by_pattern():
    """根據形態獲取股票技術分析記錄"""
    pattern_type = request.args.get('pattern_type')
    pattern_value = request.args.get('pattern_value', type=int)
    days = request.args.get('days', 100, type=int)
    
    if not pattern_type or pattern_value is None:
        return jsonify({"error": "缺少必要參數"}), 400
        
    analysis = AiAnalysysService.get_stock_analysis_by_pattern(
        pattern_type=pattern_type,
        pattern_value=pattern_value,
        days=days
    )
    return jsonify(analysis), 200

@ai_bp.route('/analysis/stock/<string:ticker>', methods=['POST'])
def analyze_stock_data(ticker):
    """分析特定股票數據"""
    analysis = AiAnalysysService.analyze_stock_data(ticker)
    return jsonify(analysis), 200

@ai_bp.route('/analysis/stock/all', methods=['POST'])
def analyze_all_stocks():
    """分析所有股票數據"""
    task_id = request.args.get('task_id')
    results = AiAnalysysService.analyze_all_stocks(task_id)
    return jsonify(results), 200


