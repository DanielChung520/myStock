from flask import Blueprint, jsonify, request
import logging

from ai.RL_EnvHandler import RLConfigHandler

# 設置日誌
logger = logging.getLogger(__name__)

rl_config_bp = Blueprint('rl_config', __name__)
config_handler = RLConfigHandler()

@rl_config_bp.route('/configs', methods=['GET'])
def get_config_list():
    """获取配置列表"""
    try:
        configs = config_handler.get_config_list()
        return jsonify({
            'success': True,
            'data': configs
        })
    except Exception as e:
        logger.error(f"獲取配置列表失敗: {str(e)}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

@rl_config_bp.route('/config/<version>', methods=['GET'])
def get_config_detail(version):
    """获取配置详情"""
    try:
        config = config_handler.get_config_detail(version)
        if config is None:
            return jsonify({
                'success': False,
                'message': f'配置版本 {version} 不存在'
            }), 404
        return jsonify({
            'success': True,
            'data': config
        })
    except Exception as e:
        logger.error(f"獲取配置詳情失敗: {str(e)}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

@rl_config_bp.route('/config', methods=['POST'])
def create_config():
    """创建新配置"""
    try:
        data = request.get_json()
        logger.info(f"創建配置請求數據: {data}")
        name = data.get('name', '新配置')
        description = data.get('description', '')
        
        config = config_handler.create_config(name=name, description=description)
        return jsonify({
            'success': True,
            'data': config
        })
    except Exception as e:
        logger.error(f"創建配置失敗: {str(e)}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 400

@rl_config_bp.route('/config/<version>', methods=['PUT'])
def update_config(version):
    """更新配置"""
    try:
        updates = request.get_json()
        logger.info(f"更新配置請求數據: version={version}, updates={updates}")
        
        config = config_handler.update_config(version, updates)
        logger.info(f"更新配置成功: {config}")
        
        return jsonify({
            'success': True,
            'data': config
        })
    except ValueError as e:
        logger.error(f"更新配置失敗(版本不存在): {str(e)}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 404
    except Exception as e:
        logger.error(f"更新配置失敗: {str(e)}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 400

@rl_config_bp.route('/config/<version>', methods=['DELETE'])
def delete_config(version):
    """删除配置"""
    try:
        config_handler.delete_config(version)
        return jsonify({
            'success': True,
            'message': '删除成功'
        })
    except ValueError as e:
        logger.error(f"刪除配置失敗(版本不存在): {str(e)}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 404
    except Exception as e:
        logger.error(f"刪除配置失敗: {str(e)}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 400

@rl_config_bp.route('/config/<version>/duplicate', methods=['POST'])
def duplicate_config(version):
    """复制配置"""
    try:
        new_config = config_handler.duplicate_config(version)
        return jsonify({
            'success': True,
            'data': new_config
        })
    except ValueError as e:
        logger.error(f"複製配置失敗(版本不存在): {str(e)}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 404
    except Exception as e:
        logger.error(f"複製配置失敗: {str(e)}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 400

@rl_config_bp.route('/config/active', methods=['GET'])
def get_active_config():
    """获取当前活动配置"""
    try:
        config = config_handler.get_active_config()
        if config is None:
            return jsonify({
                'success': False,
                'message': '没有活动配置'
            }), 404
        
        return jsonify({
            'success': True,
            'data': config
        })
    except Exception as e:
        logger.error(f"獲取活動配置失敗: {str(e)}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

@rl_config_bp.route('/api/rl/configs', methods=['GET'])
def get_configs():
    """获取所有 RL 环境配置列表"""
    try:
        config_handler = RLConfigHandler()
        configs = config_handler.get_all_configs()
        return jsonify(configs)
    except Exception as e:
        logger.error(f"获取配置列表失败: {str(e)}")
        return jsonify({"error": str(e)}), 500

@rl_config_bp.route('/api/rl/configs/<version>/active', methods=['POST'])
def set_config_active(version):
    """设置指定版本配置为激活状态"""
    try:
        config_handler = RLConfigHandler()
        config_handler.set_config_active(version)
        return jsonify({"message": "配置激活成功"})
    except Exception as e:
        logger.error(f"设置配置激活状态失败: {str(e)}")
        return jsonify({"error": str(e)}), 500 