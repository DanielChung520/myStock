from flask import Blueprint, request, jsonify, current_app
from ..services.knowledge_service import KnowledgeService
from ..services.document_processor_service import DocumentProcessorService
from extensions import db
import json
import asyncio
import urllib.parse

# 創建藍圖
knowledge_bp = Blueprint('knowledge', __name__, url_prefix='/knowledge')
knowledge_service = KnowledgeService()
document_processor = DocumentProcessorService()

@knowledge_bp.before_request
def before_request():
    """每個請求前檢查數據庫連接"""
    try:
        with current_app.app_context():
            db.session.query(db.text("1")).first()
    except Exception as e:
        print(f"Database connection check failed: {e}")

@knowledge_bp.route('/add', methods=['POST'])
async def add_document():
    """添加新文檔"""
    try:
        # 獲取文件
        if 'file' not in request.files:
            return jsonify({
                "status": "error",
                "error": "沒有上傳文件"
            }), 400
            
        file = request.files['file']
        if file.filename == '':
            return jsonify({
                "status": "error",
                "error": "沒有選擇文件"
            }), 400

        # 獲取表單數據
        title = request.form.get('title')
        description = request.form.get('description')
        category = request.form.get('category', '')
        tags = json.loads(request.form.get('tags', '[]'))
        role = request.form.get('role', 'default')
        user_id = request.form.get('user_id', '1')
        catalog = request.form.get('catalog', '')
        
        # 獲取文件類型
        source_type = file.filename.split('.')[-1].lower()
        if source_type not in ['pdf', 'doc', 'docx', 'txt']:
            return jsonify({
                "status": "error",
                "error": "不支持的文件類型"
            }), 400

        # 讀取文件內容
        file_content = file.read()
        
        # 調用服務處理文件
        result = await knowledge_service.add_document(
            title=title,
            description=description,
            source_type=source_type,
            source=file_content,
            category=category,
            tags=tags,
            original_name=file.filename,
            role=role,
            user_id=user_id,
            catalog=catalog
        )
        
        print(f"文件上傳結果: {result}")  # 添加日誌
        
        # 文件上傳成功後
        if result["status"] == "success":
            print(f"開始獲取文檔信息: {result['doc_id']}")  # 添加日誌
            # 啟動異步處理
            doc_info = await knowledge_service.get_document(result["doc_id"])
            print(f"獲取到的文檔信息: {doc_info}")  # 添加日誌
            
            if doc_info["status"] == "success":
                print("開始創建異步處理任務")  # 添加日誌
                asyncio.create_task(document_processor.process_document(
                    result["doc_id"],
                    role,
                    doc_info["document"]
                ))
                print("異步處理任務已創建")  # 添加日誌
            else:
                print(f"獲取文檔信息失敗: {doc_info}")  # 添加日誌
        else:
            print(f"文件上傳失敗: {result}")  # 添加日誌
        
        return jsonify(result)
    except Exception as e:
        print(f"Error in add_document: {str(e)}")  # 調試用
        return jsonify({
            "status": "error",
            "error": str(e)
        }), 500

@knowledge_bp.route('/process/<doc_id>', methods=['POST'])
async def process_document(doc_id):
    """手動觸發文檔處理並等待完成"""
    try:
        # 獲取並解碼角色名稱
        role = request.args.get('role', 'default')
        decoded_role = urllib.parse.unquote(role)
        print(f"處理文檔請求，角色: {role}, 解碼後: {decoded_role}")
        
        # 檢查文檔是否存在
        doc_info = await knowledge_service.get_document(doc_id)
        if doc_info.get("status") == "error":
            return jsonify({
                "status": "error",
                "error": "文檔不存在"
            }), 404
            
        # 檢查文檔當前狀態
        status_info = await knowledge_service.get_document_status(doc_id)
        current_status = status_info.get("processing_status")
        
        # 只有當文檔正在處理時才阻止重新處理
        if current_status == "processing":
            return jsonify({
                "status": "error",
                "error": "文檔正在處理中"
            }), 400
            
        # 如果文檔狀態是 error 或其他狀態，允許重新處理
        print(f"開始處理文檔，當前狀態: {current_status}")
        
        try:
            # 更新狀態為處理中
            await knowledge_service.document_processor_service.update_document_status(
                doc_id, 
                decoded_role, 
                "processing"
            )
            
            # 直接等待處理完成
            result = await knowledge_service.document_processor_service.process_document(
                doc_id,
                decoded_role,
                doc_info["document"]
            )
            
            if result["status"] in ["success", "partial_success"]:
                response = {
                    "status": result["status"],
                    "message": result["message"],
                    "doc_id": doc_id
                }
                if "successful_docs" in result:
                    response.update({
                        "successful_docs": result["successful_docs"],
                        "failed_docs": result["failed_docs"]
                    })
                return jsonify(response)
            else:
                return jsonify({
                    "status": "error",
                    "error": result.get("error", "處理失敗")
                }), 500
                
        except Exception as e:
            print(f"Error in process_document: {str(e)}")
            # 發生錯誤時，確保更新文檔狀態
            try:
                await knowledge_service.document_processor_service.update_document_status(
                    doc_id, 
                    decoded_role, 
                    "error",
                    str(e)
                )
            except Exception as status_error:
                print(f"更新狀態時發生錯誤: {str(status_error)}")
                
            return jsonify({
                "status": "error",
                "error": str(e)
            }), 500
            
    except Exception as e:
        print(f"Error in process_document route: {str(e)}")
        return jsonify({
            "status": "error",
            "error": str(e)
        }), 500

@knowledge_bp.route('/search', methods=['GET'])
async def search_documents():
    """搜索文檔"""
    try:
        query = request.args.get('query')
        category = request.args.get('category')
        tags = request.args.getlist('tags')
        source_type = request.args.get('source_type')
        status = request.args.get('status')
        role = request.args.get('role', 'default')
        
        result = await knowledge_service.search_documents(
            query=query,
            category=category,
            tags=tags,
            source_type=source_type,
            status=status,
            role=role
        )
        return jsonify(result)
    except Exception as e:
        return jsonify({
            "status": "error",
            "error": str(e)
        }), 500

@knowledge_bp.route('/<doc_id>', methods=['GET'])
async def get_document(doc_id):
    """獲取文檔詳情"""
    try:
        result = await knowledge_service.get_document(doc_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({
            "status": "error",
            "error": str(e)
        }), 500

@knowledge_bp.route('/<doc_id>', methods=['PUT'])
async def update_document(doc_id):
    """更新文檔"""
    try:
        data = request.json
        result = await knowledge_service.update_document(
            doc_id=doc_id,
            title=data.get('title'),
            description=data.get('description'),
            category=data.get('category'),
            tags=data.get('tags'),
            status=data.get('status')
        )
        return jsonify(result)
    except Exception as e:
        return jsonify({
            "status": "error",
            "error": str(e)
        }), 500

@knowledge_bp.route('/<doc_id>', methods=['DELETE'])
async def delete_document(doc_id):
    """刪除文檔"""
    try:
        result = await knowledge_service.delete_document(doc_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({
            "status": "error",
            "error": str(e)
        }), 500

@knowledge_bp.route('/<doc_id>/status', methods=['GET'])
async def get_document_status(doc_id):
    """獲取文檔處理狀態"""
    try:
        result = await knowledge_service.get_document_status(doc_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({
            "status": "error",
            "error": str(e)
        }), 500
