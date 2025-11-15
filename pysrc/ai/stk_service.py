from ai.models.stock import StockList, Ticker
from extensions import db
from datetime import datetime, timedelta
from sqlalchemy import and_, or_, func, desc
import pandas as pd
import requests
from io import StringIO
import yfinance as yf
import logging
import time
import traceback
import asyncio
import threading
import numpy as np
from sqlalchemy import text

logger = logging.getLogger(__name__)

class StockListService:
    _stop_flags = {}  # 用於存儲停止標誌

    @classmethod
    def set_stop_flag(cls, task_id: str):
        """設置停止標誌"""
        cls._stop_flags[task_id] = True
        logger.info(f"設置停止標誌: {task_id}")

    @classmethod
    def clear_stop_flag(cls, task_id: str):
        """清除停止標誌"""
        if task_id in cls._stop_flags:
            del cls._stop_flags[task_id]
            logger.info(f"清除停止標誌: {task_id}")

    @classmethod
    def is_stopping(cls, task_id: str) -> bool:
        """檢查是否正在停止"""
        return cls._stop_flags.get(task_id, False)

    @classmethod
    def stop_task(cls, task_id: str):
        """停止任務"""
        cls.set_stop_flag(task_id)
        logger.info(f"發送停止信號: {task_id}")

    @classmethod
    def download_all_stocks_data(cls, task_id: str = None, **kwargs):
        """下載所有股票數據"""
        try:
            logger.info("開始下載所有股票數據")
            
            if task_id:
                # 更新任務狀態
                from services.task_service import TaskService
                TaskService.update_task_status(
                    task_id=task_id,
                    status='running',
                    message='開始下載股票數據...',
                    progress=0,
                    use_new_session=True
                )
            
            # 獲取所有股票列表
            stocks = cls.get_all_stocks()
            total_stocks = len(stocks)
            logger.info(f"找到 {total_stocks} 支股票")
            
            if task_id:
                TaskService.update_task_status(
                    task_id=task_id,
                    message=f'開始下載 {total_stocks} 支股票的數據...',
                    progress=5,
                    use_new_session=True
                )
            
            success_count = 0
            error_count = 0
            
            for i, stock in enumerate(stocks):
                try:
                    # 檢查停止標誌
                    if task_id and cls.is_stopping(task_id):
                        logger.info(f"收到停止信號，停止下載: {task_id}")
                        TaskService.update_task_status(
                            task_id=task_id,
                            status='stopped',
                            message='下載已停止',
                            progress=0,
                            use_new_session=True
                        )
                        return
                    
                    stock_code = stock.get('ticker', '')
                    if not stock_code:
                        continue
                    
                    # 下載單支股票數據
                    cls.download_stock_data(stock_code)
                    success_count += 1
                    
                    # 更新進度
                    progress = int((i + 1) / total_stocks * 90) + 5
                    if task_id:
                        TaskService.update_task_status(
                            task_id=task_id,
                            message=f'已下載 {i + 1}/{total_stocks} 支股票 ({stock_code})',
                            progress=progress,
                            use_new_session=True
                        )
                        
                        # 發送 WebSocket 通知
                        try:
                            from routes.task_routes import get_socketio_instance
                            sio = get_socketio_instance()
                            if sio:
                                asyncio.create_task(sio.emit('download_progress', {
                                    'task_id': task_id,
                                    'current': i + 1,
                                    'total': total_stocks,
                                    'stock_code': stock_code,
                                    'progress': progress
                                }))
                        except Exception as e:
                            logger.warning(f"發送 WebSocket 通知失敗: {str(e)}")
                    
                    # 避免請求過於頻繁
                    time.sleep(0.1)
                    
                except Exception as e:
                    error_count += 1
                    logger.error(f"下載股票 {stock.get('ticker', '')} 數據失敗: {str(e)}")
                    continue
            
            # 完成下載
            if task_id:
                if cls.is_stopping(task_id):
                    TaskService.update_task_status(
                        task_id=task_id,
                        status='stopped',
                        message='下載已停止',
                        progress=0,
                        use_new_session=True
                    )
                else:
                    TaskService.update_task_status(
                        task_id=task_id,
                        status='completed',
                        message=f'下載完成，成功: {success_count}，失敗: {error_count}',
                        progress=100,
                        use_new_session=True
                    )
                    
                    # 發送完成通知
                    try:
                        from routes.task_routes import get_socketio_instance
                        sio = get_socketio_instance()
                        if sio:
                            asyncio.create_task(sio.emit('download_progress', {
                                'task_id': task_id,
                                'status': 'completed',
                                'success_count': success_count,
                                'error_count': error_count
                            }))
                    except Exception as e:
                        logger.warning(f"發送完成通知失敗: {str(e)}")
            
            logger.info(f"下載完成，成功: {success_count}，失敗: {error_count}")
            return {
                'success_count': success_count,
                'error_count': error_count,
                'total': total_stocks
            }
            
        except Exception as e:
            logger.error(f"下載所有股票數據失敗: {str(e)}")
            if task_id:
                TaskService.update_task_status(
                    task_id=task_id,
                    status='error',
                    message=f'下載失敗: {str(e)}',
                    use_new_session=True
                )
            raise

    @classmethod
    def download_stock_data(cls, stock_code: str):
        """下載單支股票數據"""
        try:
            logger.info(f"下載股票數據: {stock_code}")
            # 這裡實現具體的下載邏輯
            # 暫時模擬下載過程
            time.sleep(0.1)
            logger.info(f"股票 {stock_code} 數據下載完成")
        except Exception as e:
            logger.error(f"下載股票 {stock_code} 數據失敗: {str(e)}")
            raise

    @classmethod
    def get_all_stocks(cls):
        """獲取所有股票列表"""
        try:
            # 從數據庫獲取股票列表
            result = db.session.execute(text("""
                SELECT ticker, name, industry, type 
                FROM stocks 
                WHERE status = 'active'
                ORDER BY ticker
            """))
            
            stocks = []
            for row in result:
                stocks.append({
                    'ticker': row.ticker,
                    'name': row.name,
                    'industry': row.industry,
                    'type': row.type
                })
            
            return stocks
            
        except Exception as e:
            logger.error(f"獲取股票列表失敗: {str(e)}")
            return []

    @staticmethod
    def create_stock(data):
        """创建新的股票记录"""
        try:
            stock = StockList(
                ticker=data.get('ticker'),
                region=data.get('region'),
                stk_no=data.get('stk_no'),
                name=data.get('name'),
                industry=data.get('industry'),
                isin=data.get('isin'),
                market_date=data.get('market_date'),
                type=data.get('type'),
                cfi=data.get('cfi'),
                status=data.get('status'),
                remark=data.get('remark')
            )
            db.session.add(stock)
            db.session.commit()
            return stock
        except Exception as e:
            db.session.rollback()
            raise e

    @staticmethod
    def get_stock_by_id(stock_id):
        """根据ID获取股票信息"""
        return StockList.query.get(stock_id)

    @staticmethod
    def get_stock_by_ticker(ticker):
        """根据股票代码获取股票信息"""
        return StockList.query.filter_by(ticker=ticker).first()

    @staticmethod
    def get_stock_by_stk_no(stk_no):
        """根据股票代码获取股票信息"""
        return StockList.query.filter_by(stk_no=stk_no).first()

    @staticmethod
    def get_all_stocks():
        """获取所有股票信息"""
        return StockList.query.all()

    @staticmethod
    def update_stock(stock_id, data):
        """更新股票信息"""
        try:
            stock = StockList.query.get(stock_id)
            if not stock:
                return None
            
            for key, value in data.items():
                if hasattr(stock, key):
                    setattr(stock, key, value)
            
            db.session.commit()
            return stock
        except Exception as e:
            db.session.rollback()
            raise e

    @staticmethod
    def update_stock_status_by_ticker(ticker, status):
        """根据股票代码更新状态"""
        try:
            stock = StockList.query.filter_by(ticker=ticker).first()
            if not stock:
                return None
            
            stock.status = status
            db.session.commit()
            return stock
        except Exception as e:
            db.session.rollback()
            raise e

    @staticmethod
    def delete_stock(stock_id):
        """删除股票记录"""
        try:
            stock = StockList.query.get(stock_id)
            if stock:
                db.session.delete(stock)
                db.session.commit()
                return True
            return False
        except Exception as e:
            db.session.rollback()
            raise e

    @staticmethod
    def search_stocks(keyword):
        """搜索股票（根據股票代碼、名稱或產業）"""
        return StockList.query.filter(
            or_(
                StockList.ticker.like(f'%{keyword}%'),
                StockList.name.like(f'%{keyword}%'),
                StockList.industry.like(f'%{keyword}%')
            )
        ).order_by(StockList.stk_no).all()

    @staticmethod
    def get_stocks_by_region(region):
        """根据地区获取股票列表"""
        return StockList.query.filter_by(region=region).all()

    @staticmethod
    def get_stocks_by_industry(industry):
        """根据行业获取股票列表"""
        return StockList.query.filter_by(industry=industry).all()

    @staticmethod
    def get_stocks_by_filters(region=None, type=None, industry=None, status=None):
        """
        根据多个条件组合查询股票
        :param region: 地区
        :param type: 类型
        :param industry: 行业
        :param status: 状态 (None: 全部, '1': 正常, '0': 下市)
        :return: 符合条件的股票列表
        """
        query = StockList.query
        
        # 构建查询条件
        conditions = []
        
        if region:
            conditions.append(StockList.region == region)
        if type:
            conditions.append(StockList.type == type)
        if industry:
            conditions.append(StockList.industry == industry)
        if status is not None:  # 注意：status 为 None 时表示查询所有状态
            conditions.append(StockList.status == status)
        
        # 应用所有条件
        if conditions:
            query = query.filter(and_(*conditions))
        
        return query.all()

    @staticmethod
    def get_stocks_by_region_and_status(region, status=None):
        """
        根据地区和状态查询股票
        :param region: 地区
        :param status: 状态 (None: 全部, '1': 正常, '0': 下市)
        :return: 符合条件的股票列表
        """
        return StockListService.get_stocks_by_filters(region=region, status=status)

    @staticmethod
    def get_stocks_by_type_and_status(type, status=None):
        """
        根据类型和状态查询股票
        :param type: 类型
        :param status: 状态 (None: 全部, '1': 正常, '0': 下市)
        :return: 符合条件的股票列表
        """
        return StockListService.get_stocks_by_filters(type=type, status=status)

    @staticmethod
    def get_stocks_by_industry_and_status(industry, status=None):
        """
        根据行业和状态查询股票
        :param industry: 行业
        :param status: 状态 (None: 全部, '1': 正常, '0': 下市)
        :return: 符合条件的股票列表
        """
        return StockListService.get_stocks_by_filters(industry=industry, status=status)

    @staticmethod
    def import_stocks_from_twse(mode):
        """
        从TWSE获取股票数据并导入数据库
        :param mode: 2=上市, 4=上櫃, 5=興櫃
        :return: 导入的股票数量
        """
        try:
            # 获取TWSE数据
            url = f"https://isin.twse.com.tw/isin/C_public.jsp?strMode={mode}"
            r = requests.get(url)
            r.encoding = "big5"
            df = pd.read_html(StringIO(r.text))[0]

            # 处理数据
            df.columns = ["StkNo", "ISINCode", "goMarketDate", "Type", "industry", "CFICode", "Remark"]
            df = df[df["CFICode"] == 'ESVUFR']

            # 根据mode设置类型和后缀
            if mode == "2":
                df = df[df["Type"] == "上市"]
                endString = ".TW"
            elif mode == "4":
                df = df[df["Type"] == "上櫃"]
                endString = ".TWO"
            elif mode == "5":
                df = df[df["Type"] == "興櫃"]
                endString = ".TWO"
            else:
                raise ValueError("Invalid mode")

            # 处理股票代码和名称
            df["no"] = df['StkNo'].apply(lambda x: x[:4])
            df["sno"] = df['StkNo'].apply(lambda x: x[:4] + endString)
            df["name"] = df['StkNo'].apply(lambda x: x[5:])

            # 转换日期格式并处理NaN值
            df['goMarketDate'] = pd.to_datetime(df['goMarketDate'], format='%Y/%m/%d', errors='coerce')
            
            # 处理其他可能的NaN值
            df = df.fillna('')  # 将NaN替换为空字符串

            # 获取数据库中已存在的股票代码
            existing_tickers = set(
                stock.ticker for stock in StockList.query.filter_by(region='twse').all()
            )

            # 导入数据库
            count = 0
            for _, row in df.iterrows():
                ticker = row['sno']
                
                # 检查是否已存在
                if ticker in existing_tickers:
                    continue

                # 创建新记录
                stock = StockList(
                    ticker=ticker,
                    stk_no=row['no'],
                    name=row['name'],
                    region='twse',
                    industry=row['industry'] if row['industry'] else None,
                    isin=row['ISINCode'] if row['ISINCode'] else None,
                    market_date=row['goMarketDate'] if pd.notna(row['goMarketDate']) else None,
                    type=row['Type'] if row['Type'] else None,
                    cfi=row['CFICode'] if row['CFICode'] else None,
                    status='1',  # 默认为正常状态
                    remark=row['Remark'] if row['Remark'] else None
                )
                db.session.add(stock)
                count += 1

            if count > 0:
                db.session.commit()
                print(f"成功导入 {count} 支新股票")
            else:
                print("没有新的股票需要导入")

            return count

        except Exception as e:
            db.session.rollback()
            print(f"导入过程中发生错误: {str(e)}")
            raise e

    @staticmethod
    def update_stock_status_from_twse():
        """
        从TWSE更新股票状态和市場別
        :return: dict 包含更新數量和新增數量
        """
        try:
            # 1. 獲取現有的台灣股票列表
            tw_stocks = StockList.query.filter_by(region='twse').all()
            # 建立字典以便快速查找
            tw_stocks_dict = {stock.stk_no: stock for stock in tw_stocks}
            
            update_count = 0  # 更新的數量
            new_count = 0     # 新增的數量
            active_stocks = set()  # 用於追蹤活躍的股票
            
            # 2. 從 TWSE 獲取最新數據
            for mode in ["2", "4", "5"]:  # 上市、上櫃、興櫃
                url = f"https://isin.twse.com.tw/isin/C_public.jsp?strMode={mode}"
                r = requests.get(url)
                r.encoding = "big5"
                df = pd.read_html(StringIO(r.text))[0]
                df.columns = ["StkNo", "ISINCode", "goMarketDate", "Type", "industry", "CFICode", "Remark"]
                df = df[df["CFICode"] == 'ESVUFR']  # 只處理股票

                # 設置對應的後綴
                endString = ".TW" if mode == "2" else ".TWO"
                
                # 處理每一筆下載的數據
                for _, row in df.iterrows():
                    stk_no = row['StkNo'][:4]  # 股票代碼
                    ticker = stk_no + endString
                    market_type = row['Type']   # 市場別
                    
                    # 將股票加入活躍列表
                    active_stocks.add(stk_no)
                    
                    # 檢查是否為現有股票
                    if stk_no in tw_stocks_dict:
                        stock = tw_stocks_dict[stk_no]
                        # 檢查市場別是否需要更新
                        if stock.type != market_type:
                            logger.info(f'更新股票 {stk_no} ({stock.name}) 的市場別: {stock.type} -> {market_type}')
                            stock.type = market_type
                            stock.ticker = ticker  # 更新 ticker（因為市場別可能改變）
                            update_count += 1
                        # 確保狀態為正常
                        if stock.status != '1':
                            logger.info(f'更新股票 {stk_no} ({stock.name}) 的狀態: {stock.status} -> 1')
                            stock.status = '1'
                            update_count += 1
                    else:
                        # 處理可能的 nan 值
                        industry = None if pd.isna(row['industry']) else row['industry']
                        isin = None if pd.isna(row['ISINCode']) else row['ISINCode']
                        market_date = None if pd.isna(row['goMarketDate']) else pd.to_datetime(row['goMarketDate'], format='%Y/%m/%d')
                        cfi = None if pd.isna(row['CFICode']) else row['CFICode']
                        remark = None if pd.isna(row['Remark']) else row['Remark']
                        name = row['StkNo'][5:]

                        logger.info(f'新增股票: {stk_no} ({name}), 市場別: {market_type}, 產業: {industry}')

                        # 新增股票
                        new_stock = StockList(
                            ticker=ticker,
                            stk_no=stk_no,
                            name=name,
                            region='twse',
                            industry=industry,
                            isin=isin,
                            market_date=market_date,
                            type=market_type,
                            cfi=cfi,
                            status='1',
                            remark=remark
                        )
                        db.session.add(new_stock)
                        new_count += 1
            
            # 在所有市場類型都檢查完後，標記下市股票
            for stk_no, stock in tw_stocks_dict.items():
                if stk_no not in active_stocks and stock.status != '0':
                    logger.info(f'標記股票 {stk_no} ({stock.name}) 為下市')
                    stock.status = '0'
                    update_count += 1

            # 提交所有更改
            db.session.commit()
            
            logger.info(f'更新完成: 更新 {update_count} 筆資料, 新增 {new_count} 筆資料')
            
            return {
                'update_count': update_count,  # 更新的數量
                'new_count': new_count,        # 新增的數量
                'total_count': update_count + new_count  # 總更改數量
            }

        except Exception as e:
            db.session.rollback()
            logger.error(f"更新股票狀態失敗: {str(e)}")
            raise e

    @staticmethod
    def get_stock_price_by_ticker(ticker, start_date=None, end_date=None):
        """
        根据股票代码获取价格数据
        :param ticker: 股票代码
        :param start_date: 开始日期
        :param end_date: 结束日期
        :return: 价格数据列表
        """
        try:
            query = Ticker.query.filter_by(ticker=ticker)
            
            if start_date:
                # 确保开始日期是当天的开始时间
                if isinstance(start_date, str):
                    start_date = datetime.strptime(start_date, '%Y-%m-%d')
                start_date = start_date.replace(hour=0, minute=0, second=0, microsecond=0)
                query = query.filter(Ticker.date >= start_date)
            
            if end_date:
                # 确保结束日期是当天的结束时间
                if isinstance(end_date, str):
                    end_date = datetime.strptime(end_date, '%Y-%m-%d')
                end_date = end_date.replace(hour=23, minute=59, second=59, microsecond=999999)
                query = query.filter(Ticker.date <= end_date)
            
            # 按日期排序
            query = query.order_by(desc(Ticker.date))
            
            data = query.all()
            result = []
            for item in data:
                item_dict = item.to_dict()
                # 确保日期格式正确
                if isinstance(item_dict['date'], datetime):
                    item_dict['date'] = item_dict['date'].strftime('%Y-%m-%d')
                result.append(item_dict)
            
            return result
        except Exception as e:
            logger.error(f"获取股票价格数据失败: {str(e)}")
            raise e

    @staticmethod
    def get_stock_price_by_stk_no(stk_no, start_date=None, end_date=None):
        """
        根据股票代码获取价格数据
        :param stk_no: 股票代码
        :param start_date: 开始日期
        :param end_date: 结束日期
        :return: 价格数据列表
        """
        try:
            stock = StockList.query.filter_by(stk_no=stk_no).first()
            if not stock:
                logger.warning(f"未找到股票代码 {stk_no} 的信息")
                return {'items': [], 'success': True, 'message': '未找到股票信息'}
            
            data = StockListService.get_stock_price_by_ticker(stock.ticker, start_date, end_date)
            return {'items': data, 'success': True}
        except Exception as e:
            logger.error(f"获取股票价格数据失败: {str(e)}")
            raise e

    @staticmethod
    def get_stock_price_by_industry(industry, start_date=None, end_date=None):
        """
        根据行业获取股票价格数据
        :param industry: 行业
        :param start_date: 开始日期
        :param end_date: 结束日期
        :return: 价格数据列表
        """
        try:
            stocks = StockList.query.filter_by(industry=industry, status='1').all()
            result = {}
            
            for stock in stocks:
                data = StockListService.get_stock_price_by_ticker(stock.ticker, start_date, end_date)
                if data:
                    result[stock.ticker] = data
            
            return result
        except Exception as e:
            logger.error(f"获取行业股票价格数据失败: {str(e)}")
            raise e

    @staticmethod
    def get_stock_price_by_type(type, start_date=None, end_date=None):
        """
        根据类型获取股票价格数据
        :param type: 类型（上市、上櫃、興櫃）
        :param start_date: 开始日期
        :param end_date: 结束日期
        :return: 价格数据列表
        """
        try:
            stocks = StockList.query.filter_by(type=type, status='1').all()
            result = {}
            
            for stock in stocks:
                data = StockListService.get_stock_price_by_ticker(stock.ticker, start_date, end_date)
                if data:
                    result[stock.ticker] = data
            
            return result
        except Exception as e:
            logger.error(f"获取类型股票价格数据失败: {str(e)}")
            raise e

    @staticmethod
    def get_all_stocks_price_by_date(date):
        """
        获取指定日期所有股票的价格数据
        :param date: 指定日期
        :return: 价格数据列表
        """
        try:
            data = Ticker.query.filter_by(date=date).all()
            return [item.to_dict() for item in data]
        except Exception as e:
            logger.error(f"获取指定日期股票价格数据失败: {str(e)}")
            raise e

    @staticmethod
    def check_ticker_lasted_date(ticker):
        """查詢指定股票代碼的最新資料日期
        Args:
            ticker: 股票代碼
        Returns:
            datetime: 最新的資料日期，如果沒有資料則返回 None
        """
        try:
            latest_record = Ticker.query.filter_by(ticker=ticker).order_by(desc(Ticker.date)).first()
            return latest_record.date if latest_record else None
        except Exception as e:
            logger.error(f"查詢股票 {ticker} 最新日期時發生錯誤: {str(e)}")
            return None
    