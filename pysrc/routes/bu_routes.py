from flask import Blueprint, request, jsonify
from services.bu_service import BUService
from utils.validators import validate_uuid4
import logging
from decimal import Decimal, InvalidOperation
from utils.response import success_response, error_response

bu_bp = Blueprint('bu', __name__, url_prefix='/api/bu')
logger = logging.getLogger(__name__)

@bu_bp.route('/', methods=['POST'])
def create_bu():
    data = request.get_json()
    try:
        # 驗證地理位置數據
        if 'latitude' in data:
            try:
                Decimal(str(data['latitude']))
            except InvalidOperation:
                return jsonify({"success": False, "error": "Invalid latitude format"}), 400
                
        if 'longitude' in data:
            try:
                Decimal(str(data['longitude']))
            except InvalidOperation:
                return jsonify({"success": False, "error": "Invalid longitude format"}), 400

        result = BUService.create_bu(data)
        return jsonify({"success": True, "data": result}), 201
    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400

@bu_bp.route('/', methods=['GET'])
def get_all_bus():
    bus = BUService.get_all_bus()
    return jsonify({"success": True, "data": bus})

@bu_bp.route('/<string:bu_id>', methods=['PUT'])
def update_bu(bu_id):
    data = request.get_json()
    try:
        # 驗證地理位置數據
        if 'latitude' in data:
            try:
                Decimal(str(data['latitude']))
            except InvalidOperation:
                return jsonify({"success": False, "error": "Invalid latitude format"}), 400
                
        if 'longitude' in data:
            try:
                Decimal(str(data['longitude']))
            except InvalidOperation:
                return jsonify({"success": False, "error": "Invalid longitude format"}), 400

        result = BUService.update_bu(bu_id, data)
        if result:
            return jsonify({"success": True, "data": result})
        return jsonify({"success": False, "error": "BU not found"}), 404
    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400

@bu_bp.route('/<string:bu_id>', methods=['DELETE'])
def delete_bu(bu_id):
    success = BUService.delete_bu(bu_id)
    if success:
        return jsonify({"success": True})
    return jsonify({"success": False, "error": "BU not found"}), 404

@bu_bp.route('/<string:bu_id>/children', methods=['GET'])
def get_children(bu_id):
    # 验证UUID格式
    if not validate_uuid4(bu_id):
        return jsonify({"success": False, "error": "Invalid BU ID format"}), 400
    
    # 参数类型验证
    try:
        recursive = request.args.get('recursive', 'false').lower() == 'true'
    except ValueError:
        return jsonify({"success": False, "error": "Invalid recursive parameter"}), 400
    
    try:
        children = BUService.get_children(bu_id, recursive)
        return jsonify({"success": True, "data": children})
    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        return jsonify({"success": False, "error": "Internal server error"}), 500

@bu_bp.route('/<string:bu_id>/parents', methods=['GET'])
def get_parents(bu_id):
    recursive = request.args.get('recursive', 'true').lower() == 'true'
    try:
        parents = BUService.get_parents(bu_id, recursive)
        return jsonify({"success": True, "data": parents})
    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400

@bu_bp.route('/organization/root', methods=['GET'])
def get_root_organization():
    """獲取根組織"""
    try:
        root_org = BUService.get_root_organization()
        return success_response(root_org)
    except ValueError as e:
        return error_response(str(e))
    except Exception as e:
        logger.error(f"Failed to get root organization: {str(e)}")
        return error_response("Internal server error")

@bu_bp.route('/organization/full', methods=['GET'])
def get_full_organization():
    """獲取完整組織架構"""
    try:
        org_tree = BUService.get_full_organization()
        return success_response(org_tree)
    except ValueError as e:
        return error_response(str(e))
    except Exception as e:
        logger.error(f"Failed to get full organization tree: {str(e)}")
        return error_response("Internal server error")

@bu_bp.errorhandler(404)
def handle_not_found(e):
    return jsonify({
        "success": False,
        "error": "Resource not found",
        "message": str(e)
    }), 404

@bu_bp.errorhandler(500)
def handle_internal_error(e):
    logger.error(f"Internal Server Error: {str(e)}")
    return jsonify({
        "success": False,
        "error": "Internal server error"
    }), 500
