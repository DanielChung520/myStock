from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
from ai.stk_service import StockListService
from proc.analysisFeature import analyze_stock_features
from services.vector_db_service import VectorDBService
import os
import json

feature_bp = Blueprint('feature', __name__)

# LLM 設置文件路徑
LLM_SETTINGS_FILE = 'data/llm_settings.json'
LLM_MODELS_FILE = 'pysrc/ai/models/LLMmodels.json'
LLM_CONFIG_FILE = 'pysrc/ai/models/Config.json'

# 確保設置文件存在
def ensure_settings_file():
    os.makedirs(os.path.dirname(LLM_SETTINGS_FILE), exist_ok=True)
    if not os.path.exists(LLM_SETTINGS_FILE):
        with open(LLM_SETTINGS_FILE, 'w') as f:
            json.dump({
                'openai': {'model': 'gpt-3.5-turbo', 'apiKey': ''},
                'grok': {'model': 'grok-1', 'apiKey': ''},
                'deepseek': {'model': 'deepseek-chat', 'apiKey': ''},
                'gemini': {'model': 'gemini-pro', 'apiKey': ''},
                'claude': {'model': 'claude-3-opus', 'apiKey': ''}
            }, f, indent=2)

# 確保配置文件存在
def ensure_config_file():
    os.makedirs(os.path.dirname(LLM_CONFIG_FILE), exist_ok=True)
    if not os.path.exists(LLM_CONFIG_FILE):
        with open(LLM_CONFIG_FILE, 'w') as f:
            json.dump({
                'openai': {'model': 'gpt-3.5-turbo', 'apiKey': ''},
                'grok': {'model': 'grok-1', 'apiKey': ''},
                'deepseek': {'model': 'deepseek-chat', 'apiKey': ''},
                'gemini': {'model': 'gemini-pro', 'apiKey': ''},
                'claude': {'model': 'claude-3-opus', 'apiKey': ''}
            }, f, indent=2)

@feature_bp.route('/analyze', methods=['POST'])
def analyze_features():
    try:
        data = request.get_json()
        
        # 獲取參數
        industry = data.get('industry')
        stock_code = data.get('stock')
        days = int(data.get('days', 365))
        
        # 獲取均線和其他設置
        ma_periods = data.get('ma_periods', [8, 13, 31])
        mv_periods = data.get('mv_periods', [5, 13, 21])
        include_kdj = data.get('include_kdj', True)
        include_macd = data.get('include_macd', True)
        include_slope = data.get('include_slope', {'ma': True, 'mv': True})
        
        # 計算日期範圍
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # 獲取股票列表
        if stock_code:
            # 單一股票分析
            stocks = [StockListService.get_stock_by_ticker(stock_code)]
            if not stocks[0]:
                return jsonify({'success': False, 'error': f'找不到股票 {stock_code}'})
        else:
            # 產業分析
            stocks = StockListService.get_stocks_by_industry(industry)
            if not stocks:
                return jsonify({'success': False, 'error': f'找不到產業 {industry} 的股票'})
        
        # 收集所有股票的數據
        all_data = []
        for stock in stocks:
            try:
                # 使用 StockListService 獲取股票數據
                price_data = StockListService.get_stock_price_by_ticker(
                    stock.ticker,
                    start_date=start_date,
                    end_date=end_date
                )
                
                if price_data:
                    # 將數據轉換為 DataFrame
                    df = pd.DataFrame(price_data)
                    df['ticker'] = stock.ticker
                    all_data.append(df)
            except Exception as e:
                print(f"處理股票 {stock.ticker} 時發生錯誤: {str(e)}")
                continue
        
        if not all_data:
            return jsonify({'success': False, 'error': '沒有找到任何有效的股票數據'})
        
        # 合併所有股票數據
        combined_df = pd.concat(all_data, ignore_index=True)
        
        # 進行特徵分析
        analysis_results = analyze_stock_features(
            df=combined_df,
            ma_periods=ma_periods,
            mv_periods=mv_periods,
            include_kdj=include_kdj,
            include_macd=include_macd,
            include_slope=include_slope
        )
        
        # 準備返回結果
        result = {
            'success': True,
            'data': {
                'stock': stock_code if stock_code else None,
                'industry': industry if not stock_code else None,
                'stocks': [{'ticker': s.ticker, 'name': s.name} for s in stocks] if not stock_code else None,
                'analysis': analysis_results
            }
        }
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@feature_bp.route('/list', methods=['GET'])
def list_analyses():
    try:
        # TODO: 實現獲取已保存分析列表的邏輯
        return jsonify({'success': True, 'data': []})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

def convert_to_vector(results):
    """將分析結果轉換為向量格式"""
    # 處理特徵重要性
    importance_vector = []
    for item in results['feature_importance']:
        importance_vector.append(item['importance'])
    
    # 處理相關性矩陣
    correlation_vector = []
    for row in results['correlation_matrix']:
        for value in row:
            correlation_vector.append(value)
    
    # 合併向量
    combined_vector = importance_vector + correlation_vector
    
    return np.array(combined_vector)

@feature_bp.route('/save', methods=['POST'])
def save_analysis():
    """保存分析結果到向量數據庫"""
    try:
        data = request.get_json()
        
        # 檢查必要參數
        if 'name' not in data or 'version' not in data or 'results' not in data:
            return jsonify({'success': False, 'error': '缺少必要參數'})
        
        # 準備元數據
        metadata = {
            'name': data['name'],
            'version': data['version'],
            'description': data.get('description', ''),
            'parameters': data.get('parameters', {}),
            'timestamp': datetime.now().isoformat()
        }
        
        # 將分析結果轉換為向量
        vector = convert_to_vector(data['results'])
        
        # 存入向量資料庫
        vector_id = VectorDBService.store_vector(
            vector=vector,
            metadata=metadata,
            collection_name='feature_analysis'
        )
        
        return jsonify({
            'success': True,
            'data': {
                'vector_id': vector_id,
                'metadata': metadata
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@feature_bp.route('/compare', methods=['POST'])
def compare_versions():
    """比較不同版本的分析結果"""
    try:
        data = request.get_json()
        version1 = data['version1']
        version2 = data['version2']
        
        # 從向量資料庫獲取兩個版本的數據
        results1 = VectorDBService.get_by_version(version1)
        results2 = VectorDBService.get_by_version(version2)
        
        # 計算差異
        comparison = {
            'feature_importance_diff': compare_importance(results1, results2),
            'correlation_changes': compare_correlation(results1, results2),
            'metadata_comparison': compare_metadata(results1, results2)
        }
        
        return jsonify({
            'success': True,
            'data': comparison
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@feature_bp.route('/versions', methods=['GET'])
def get_versions():
    """獲取所有保存的版本列表"""
    try:
        versions = VectorDBService.get_all_versions()
        return jsonify({
            'success': True,
            'data': versions
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@feature_bp.route('/chat', methods=['POST'])
def chat_with_ai():
    """與AI討論特定版本的分析結果"""
    try:
        data = request.get_json()
        version_id = data.get('version_id')
        message = data.get('message')
        
        if not version_id or not message:
            return jsonify({'success': False, 'error': '缺少必要參數'})
        
        # 獲取版本數據
        version_data = VectorDBService.get_version_data(version_id)
        if not version_data:
            return jsonify({'success': False, 'error': '找不到指定的版本'})
        
        # 準備AI分析的上下文
        context = {
            'feature_importance': version_data['metadata']['importance'],
            'correlation_matrix': version_data['metadata']['correlation_matrix'],
            'parameters': version_data['metadata']['parameters'],
            'industry': version_data['metadata'].get('industry'),
            'stock': version_data['metadata'].get('stock')
        }
        
        # 調用AI服務進行分析
        response = analyze_with_ai(context, message)
        
        return jsonify({
            'success': True,
            'data': {
                'response': response
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

def analyze_with_ai(context, message):
    """使用AI分析特徵數據"""
    # 這裡可以集成您選擇的AI服務
    # 例如：OpenAI, Anthropic, 或其他本地模型
    
    # 示例：使用OpenAI
    try:
        import openai
        
        # 構建提示
        prompt = f"""
        請分析以下股票特徵數據：
        
        特徵重要性：
        {context['feature_importance']}
        
        相關性矩陣：
        {context['correlation_matrix']}
        
        分析參數：
        {context['parameters']}
        
        產業：{context['industry']}
        股票：{context['stock']}
        
        問題：{message}
        """
        
        # 調用AI API
        response = openai.ChatCompletion.create(
            model="gpt-4",  # 或其他模型
            messages=[
                {"role": "system", "content": "你是一個股票特徵分析專家，擅長分析技術指標和市場特徵。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=1000
        )
        
        return response.choices[0].message.content
        
    except Exception as e:
        return f"AI分析時發生錯誤：{str(e)}"

@feature_bp.route('/api/settings/llm', methods=['GET', 'POST'])
def handle_llm_settings():
    ensure_config_file()
    
    if request.method == 'GET':
        try:
            with open(LLM_CONFIG_FILE, 'r') as f:
                settings = json.load(f)
            return jsonify({'success': True, 'data': settings})
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500
    
    elif request.method == 'POST':
        try:
            settings = request.json
            # 驗證設置格式
            required_keys = ['openai', 'grok', 'deepseek', 'gemini', 'claude']
            if not all(key in settings for key in required_keys):
                return jsonify({'success': False, 'error': 'Invalid settings format'}), 400
            
            # 保存設置
            with open(LLM_CONFIG_FILE, 'w') as f:
                json.dump(settings, f, indent=2)
            
            return jsonify({'success': True})
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500

@feature_bp.route('/api/models/llm', methods=['GET'])
def get_llm_models():
    try:
        with open(LLM_MODELS_FILE, 'r') as f:
            models = json.load(f)
        return jsonify({'success': True, 'data': models})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
