from flask import Blueprint, request, jsonify
import requests
import logging
from time import sleep

geocoding_bp = Blueprint('geocoding', __name__, url_prefix='/api/geocoding')
logger = logging.getLogger(__name__)

# Nominatim API 配置
NOMINATIM_ENDPOINT = "https://nominatim.openstreetmap.org/search"
USER_AGENT = "MyApp/1.0"

def try_geocoding(address, params=None):
    """嘗試地理編碼，返回結果或None"""
    base_params = {
        'format': 'json',
        'addressdetails': 1,
        'limit': 1,
    }
    if params:
        base_params.update(params)
    
    base_params['q'] = address
    
    headers = {
        'User-Agent': USER_AGENT
    }

    logger.info(f"Trying geocoding with address: {address}")
    logger.info(f"Full parameters: {base_params}")

    try:
        response = requests.get(
            NOMINATIM_ENDPOINT,
            params=base_params,
            headers=headers
        )
        
        logger.info(f"Response status code: {response.status_code}")
        logger.info(f"Response content: {response.text}")
        
        sleep(1)  # API 限制
        
        if response.status_code == 200:
            results = response.json()
            logger.info(f"Parsed results: {results}")
            if results:
                return results[0]
        return None
    except Exception as e:
        logger.error(f"Error in try_geocoding: {str(e)}")
        return None

def format_address(address):
    """格式化地址以提高匹配成功率"""
    # 移除多餘的空格
    address = ' '.join(address.split())
    
    # 處理特殊字符
    address = address.replace('/', ' ').replace('-', ' ')
    
    # 確保州名格式正確
    state_mappings = {
        'NY': 'New York',
        'CA': 'California',
        # 可以添加更多州名映射
    }
    
    # 分割地址組件
    parts = address.split(',')
    formatted_parts = []
    
    for part in parts:
        part = part.strip()
        # 檢查是否為州縮寫
        for abbr, full_name in state_mappings.items():
            if part.strip() == abbr:
                part = full_name
                break
        formatted_parts.append(part)
    
    # 添加國家名稱（如果沒有）
    if 'USA' not in address and 'United States' not in address:
        formatted_parts.append('United States')
    
    return ', '.join(formatted_parts)

@geocoding_bp.route('/address-to-coords', methods=['POST'])
def address_to_coords():
    try:
        data = request.get_json()
        logger.info(f"Received request data: {data}")
        
        original_address = data.get('address', '').strip()
        logger.info(f"Processing address: {original_address}")
        
        if not original_address:
            return jsonify({
                "success": False,
                "error": "Address is required"
            }), 400

        # 嘗試不同的地址格式
        address_variants = [
            format_address(original_address),  # 完整格式化地址
            original_address + ', United States',  # 原始地址加國家
            original_address.replace('-', ' '),  # 移除連字符
        ]

        result = None
        used_address = None

        for addr in address_variants:
            logger.info(f"Trying address variant: {addr}")
            result = try_geocoding(addr)
            if result:
                used_address = addr
                break

        if not result:
            # 如果所有嘗試都失敗，返回錯誤
            return jsonify({
                "success": False,
                "error": "Address not found",
                "searched_address": original_address,
                "tried_variants": address_variants
            }), 404

        address_details = result.get('address', {})
        
        # 構建回應數據
        location_data = {
            "success": True,
            "data": {
                "latitude": float(result['lat']),
                "longitude": float(result['lon']),
                "display_name": result['display_name'],
                "used_address": used_address,
                "original_address": original_address,
                "attributes": {
                    "country": address_details.get('country'),
                    "country_code": address_details.get('country_code'),
                    "state": address_details.get('state'),
                    "city": address_details.get('city'),
                    "district": address_details.get('district'),
                    "suburb": address_details.get('suburb'),
                    "postcode": address_details.get('postcode'),
                    "road": address_details.get('road')
                }
            }
        }
        
        logger.info(f"Returning successful response: {location_data}")
        return jsonify(location_data)

    except Exception as e:
        logger.error(f"Geocoding error: {str(e)}", exc_info=True)
        return jsonify({
            "success": False,
            "error": f"Internal server error: {str(e)}"
        }), 500 