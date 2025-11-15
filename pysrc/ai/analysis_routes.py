from flask import Blueprint, request, jsonify
from .aiAnalysis_service import AiAnalysysService
import logging
from datetime import datetime, timedelta

analysis_bp = Blueprint('analysis', __name__, url_prefix='/api/analyze')
logger = logging.getLogger(__name__)

@analysis_bp.route('/analyze/stock/<ticker>', methods=['POST'])
def analyze_stock(ticker):
    """分析單一股票的數據
    
    Args:
        ticker: 股票代碼
        
    Request Body:
        {
            "start_date": "2023-01-01",  # 可選
            "end_date": "2023-12-31"     # 可選
        }
    """
    try:
        # 解析請求參數
        data = request.get_json()
        start_date = None
        end_date = None
        
        if data:
            if 'start_date' in data:
                start_date = datetime.strptime(data['start_date'], '%Y-%m-%d')
            if 'end_date' in data:
                end_date = datetime.strptime(data['end_date'], '%Y-%m-%d')
        
        # 執行分析
        analyses = AiAnalysysService.analyze_stock_data(ticker, start_date, end_date)
        
        return jsonify({
            'status': 'success',
            'message': f'成功分析股票 {ticker} 的數據',
            'data': {
                'count': len(analyses),
                'ticker': ticker
            }
        })
        
    except Exception as e:
        logger.error(f"分析股票 {ticker} 時發生錯誤: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': f'分析股票 {ticker} 時發生錯誤: {str(e)}'
        }), 500

@analysis_bp.route('/all', methods=['POST'])
def analyze_all_stocks():
    """分析所有股票數據
    
    固定分析最近200天數據，會先清空所有現有分析記錄
    """
    try:
        # 不再解析日期參數
        # 直接調用修改後的方法，不傳遞日期參數
        results = AiAnalysysService.analyze_all_stocks()
        
        # 統計分析結果
        total_stocks = len(results)
        total_analyses = sum(len(analyses) for analyses in results.values())
        
        # 計算實際使用的日期範圍
        end_date = datetime.now()
        start_date = end_date - timedelta(days=200)
        
        return jsonify({
            'status': 'success',
            'message': f'成功分析 {total_stocks} 支股票，共生成 {total_analyses} 條分析記錄',
            'data': {
                'total_stocks': total_stocks,
                'total_analyses': total_analyses,
                'date_range': f"{start_date.strftime('%Y-%m-%d')} 至 {end_date.strftime('%Y-%m-%d')}"
            }
        })
        
    except Exception as e:
        logger.error(f"分析所有股票時發生錯誤: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': f'分析所有股票時發生錯誤: {str(e)}'
        }), 500

@analysis_bp.route('/analysis/<ticker>', methods=['GET'])
def get_stock_analysis(ticker):
    """獲取股票的技術分析結果
    
    Args:
        ticker: 股票代碼
        
    Query Parameters:
        days: 查詢天數 (默認100天)
        start_date: 開始日期 (格式: YYYY-MM-DD)
        end_date: 結束日期 (格式: YYYY-MM-DD)
    """
    try:
        # 解析查詢參數
        days = int(request.args.get('days', 100))
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        if start_date:
            start_date = datetime.strptime(start_date, '%Y-%m-%d')
        if end_date:
            end_date = datetime.strptime(end_date, '%Y-%m-%d')
        
        # 獲取分析結果
        analyses = AiAnalysysService.get_stock_analysis(
            ticker=ticker,
            days=days,
            start_date=start_date,
            end_date=end_date
        )
        
        # 轉換為字典格式
        result = [{
            'date': analysis.date.strftime('%Y-%m-%d'),
            'open': float(analysis.open),
            'high': float(analysis.high),
            'low': float(analysis.low),
            'close': float(analysis.close),
            'volume': float(analysis.volume),
            'ma1': float(analysis.ma1) if analysis.ma1 else None,
            'ma1_slope': float(analysis.ma1_slope) if analysis.ma1_slope else None,
            'rsi': float(analysis.rsi) if analysis.rsi else None,
            'macd': float(analysis.macd) if analysis.macd else None,
            'macd_signal': float(analysis.macd_signal) if analysis.macd_signal else None,
            'macd_hist': float(analysis.macd_hist) if analysis.macd_hist else None,
            'vp_pattern': analysis.vp_pattern
        } for analysis in analyses]
        
        response = jsonify({
            'status': 'success',
            'data': result
        })
        
        # 确保响应头已设置
        response.headers['Content-Type'] = 'application/json'
        return response
        
    except Exception as e:
        logger.error(f"分析股票 {ticker} 时发生错误: {str(e)}")
        response = jsonify({
            'status': 'error',
            'message': f'分析过程中发生错误: {str(e)}'
        })
        response.status_code = 500
        return response

@analysis_bp.route('/results', methods=['GET'])
def get_analysis_results():
    """獲取分析結果
    
    Query Parameters:
        ticker: 股票代碼
        start_date: 開始日期 (YYYY-MM-DD)
        end_date: 結束日期 (YYYY-MM-DD)
    """
    try:
        ticker = request.args.get('ticker')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        if not ticker:
            return jsonify({
                'status': 'error',
                'message': '必須提供股票代碼'
            }), 400
        
        # 轉換日期字符串為 datetime 對象
        if start_date:
            start_date = datetime.strptime(start_date, '%Y-%m-%d')
        if end_date:
            end_date = datetime.strptime(end_date, '%Y-%m-%d')
            
        # 獲取分析結果
        results = AiAnalysysService.get_stock_analysis(
            ticker=ticker,
            start_date=start_date,
            end_date=end_date
        )
        
        # 轉換結果為 JSON 格式
        results_json = [{
            'ticker': result.ticker,
            'date': result.date.isoformat(),
            'open': float(result.open) if result.open else None,
            'high': float(result.high) if result.high else None,
            'low': float(result.low) if result.low else None,
            'close': float(result.close) if result.close else None,
            'volume': int(result.volume) if result.volume else None,
            'rsi': float(result.rsi) if result.rsi else None,
            'macd': float(result.macd) if result.macd else None,
            'macd_signal': float(result.macd_signal) if result.macd_signal else None,
            'macd_hist': float(result.macd_hist) if result.macd_hist else None,
            'k': float(result.k) if result.k else None,
            'd': float(result.d) if result.d else None,
            'j': float(result.j) if result.j else None,
            'ma1': float(result.ma1) if result.ma1 else None,
            'ma1_slope': float(result.ma1_slope) if result.ma1_slope else None,
            'ma2': float(result.ma2) if result.ma2 else None,
            'ma2_slope': float(result.ma2_slope) if result.ma2_slope else None,
            'ma3': float(result.ma3) if result.ma3 else None,
            'ma3_slope': float(result.ma3_slope) if result.ma3_slope else None,
            'ma4': float(result.ma4) if result.ma4 else None,
            'ma4_slope': float(result.ma4_slope) if result.ma4_slope else None,
            'ma5': float(result.ma5) if result.ma5 else None,
            'ma5_slope': float(result.ma5_slope) if result.ma5_slope else None,
            'ma6': float(result.ma6) if result.ma6 else None,
            'ma6_slope': float(result.ma6_slope) if result.ma6_slope else None,
            'ma7': float(result.ma7) if result.ma7 else None,
            'ma7_slope': float(result.ma7_slope) if result.ma7_slope else None,
            'ma8': float(result.ma8) if result.ma8 else None,
            'ma8_slope': float(result.ma8_slope) if result.ma8_slope else None,
            'ma9': float(result.ma9) if result.ma9 else None,
            'ma9_slope': float(result.ma9_slope) if result.ma9_slope else None,
            'ma10': float(result.ma10) if result.ma10 else None,
            'ma10_slope': float(result.ma10_slope) if result.ma10_slope else None,
            'mv1': float(result.mv1) if result.mv1 else None,
            'mv1_slope': float(result.mv1_slope) if result.mv1_slope else None,
            'mv2': float(result.mv2) if result.mv2 else None,
            'mv2_slope': float(result.mv2_slope) if result.mv2_slope else None,
            'mv3': float(result.mv3) if result.mv3 else None,
            'mv3_slope': float(result.mv3_slope) if result.mv3_slope else None,
            'mv4': float(result.mv4) if result.mv4 else None,
            'mv4_slope': float(result.mv4_slope) if result.mv4_slope else None,
            'mv5': float(result.mv5) if result.mv5 else None,
            'mv5_slope': float(result.mv5_slope) if result.mv5_slope else None,
            'atr': float(result.atr) if result.atr else None,
            'atr_change': float(result.atr_change) if result.atr_change else None,
            'bb_upper': float(result.bb_upper) if result.bb_upper else None,
            'bb_middle': float(result.bb_middle) if result.bb_middle else None,
            'bb_lower': float(result.bb_lower) if result.bb_lower else None,
            'bb_width': float(result.bb_width) if result.bb_width else None,
            'williams_r': float(result.williams_r) if result.williams_r else None,
            'cci': float(result.cci) if result.cci else None,
            'roc': float(result.roc) if result.roc else None,
            'ppo': float(result.ppo) if result.ppo else None,
            'momentum': float(result.momentum) if result.momentum else None,
            'hl_ratio': float(result.hl_ratio) if result.hl_ratio else None,
            'gap': float(result.gap) if result.gap else None,
            'gap_percent': float(result.gap_percent) if result.gap_percent else None,
            'volume_concentration': float(result.volume_concentration) if result.volume_concentration else None,
            'volume_force': float(result.volume_force) if result.volume_force else None,
            'volume_force_ma': float(result.volume_force_ma) if result.volume_force_ma else None,
            'adx': float(result.adx) if result.adx else None,
            'trend_strength': float(result.trend_strength) if result.trend_strength else None,
            'ma_divergence': float(result.ma_divergence) if result.ma_divergence else None,
            'rsi_5': float(result.rsi_5) if result.rsi_5 else None,
            'rsi_14': float(result.rsi_14) if result.rsi_14 else None,
            'rsi_divergence': float(result.rsi_divergence) if result.rsi_divergence else None,
            'cdl_engulfing': result.cdl_engulfing,
            'cdl_hammer': result.cdl_hammer,
            'cdl_shooting_star': result.cdl_shooting_star,
            'k_length': float(result.k_length) if result.k_length else None,
            'k_upper': float(result.k_upper) if result.k_upper else None,
            'k_lower': float(result.k_lower) if result.k_lower else None,
            'd3_pattern': result.d3_pattern,
            'td_pattern': result.td_pattern,
            'vp_pattern': result.vp_pattern,
            'last_high1': float(result.last_high1) if result.last_high1 else None,
            'last_high2': float(result.last_high2) if result.last_high2 else None,
            'last_low1': float(result.last_low1) if result.last_low1 else None,
            'last_low2': float(result.last_low2) if result.last_low2 else None,
            'bar_qty': result.bar_qty,
            'obv': float(result.obv) if result.obv else None,
            'obv_norm': float(result.obv_norm) if result.obv_norm else None
        } for result in results]
        
        return jsonify({
            'status': 'success',
            'data': results_json
        })
        
    except Exception as e:
        logger.error(f"獲取分析結果時發生錯誤: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': f'獲取分析結果失敗: {str(e)}'
        }), 500

@analysis_bp.route('/moving-avg-config', methods=['GET'])
def list_moving_avg_configs():
    """獲取所有移動平均配置"""
    try:
        configs = AiAnalysysService.get_moving_avg_config()
        return jsonify({
            'status': 'success',
            'data': [{
                'config_id': config.config_id,
                'mav_type': config.mav_type,
                'group_idx': config.group_idx,
                'period': config.period,
                'matype': config.matype,
                'activate': config.activate,
                'created_at': config.created_at.isoformat()
            } for config in configs]
        })
        
    except Exception as e:
        logger.error(f"獲取移動平均配置列表時發生錯誤: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': f'獲取移動平均配置列表失敗: {str(e)}'
        }), 500

@analysis_bp.route('/moving-avg-config/<int:config_id>', methods=['GET'])
def get_moving_avg_config(config_id):
    """獲取單個移動平均配置
    
    Args:
        config_id: 配置ID
    """
    try:
        config = AiAnalysysService.get_moving_avg_config(config_id)
        if not config:
            return jsonify({
                'status': 'error',
                'message': f'未找到ID為 {config_id} 的配置'
            }), 404
            
        return jsonify({
            'status': 'success',
            'data': {
                'config_id': config.config_id,
                'mav_type': config.mav_type,
                'group_idx': config.group_idx,
                'period': config.period,
                'matype': config.matype,
                'activate': config.activate,
                'created_at': config.created_at.isoformat()
            }
        })
            
    except Exception as e:
        logger.error(f"獲取移動平均配置時發生錯誤: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': f'獲取移動平均配置失敗: {str(e)}'
        }), 500

@analysis_bp.route('/moving-avg-config/<int:config_id>', methods=['PUT'])
def update_moving_avg_config(config_id):
    """更新移動平均配置
    
    Request Body:
    {
        "mav_type": "MA",  # 可選
        "group_idx": 1,    # 可選
        "period": 5,       # 可選
        "matype": 0,       # 可選
        "activate": 1      # 可選
    }
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({
                'status': 'error',
                'message': '請提供要更新的數據'
            }), 400
            
        config = AiAnalysysService.update_moving_avg_config(config_id, data)
        if not config:
            return jsonify({
                'status': 'error',
                'message': f'未找到ID為 {config_id} 的配置'
            }), 404
            
        return jsonify({
            'status': 'success',
            'message': '成功更新移動平均配置',
            'data': {
                'config_id': config.config_id,
                'mav_type': config.mav_type,
                'group_idx': config.group_idx,
                'period': config.period,
                'matype': config.matype,
                'activate': config.activate,
                'created_at': config.created_at.isoformat()
            }
        })
        
    except Exception as e:
        logger.error(f"更新移動平均配置時發生錯誤: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': f'更新移動平均配置失敗: {str(e)}'
        }), 500