from models.pyfinance import BalanceSheet, IncomeStatement, CashFlow
from ai.stk_service import StockListService
from extensions import db
from datetime import datetime
import pandas as pd
import yfinance as yf
import logging
from dateutil.relativedelta import relativedelta

logger = logging.getLogger(__name__)

class FinancialService:
    @staticmethod
    def update_all_balance_sheets():
        """
        更新所有台股的资产负债表数据
        """
        try:
            # 获取所有台股列表
            stocks = StockListService.get_all_stocks()
            total_count = 0
            
            for stock in stocks:
                try:
                    # 获取yfinance数据
                    ticker = yf.Ticker(stock.ticker)
                    balance_sheet = ticker.quarterly_balance_sheet
                    
                    if balance_sheet is None or balance_sheet.empty:
                        logger.warning(f"无法获取 {stock.ticker} 的资产负债表数据")
                        continue
                    
                    # 转换数据
                    for date in balance_sheet.columns:
                        # 检查是否已存在该日期的数据
                        period = f"{date.year}-{date.quarter}"
                        existing = BalanceSheet.query.filter_by(
                            symbol=stock.ticker,
                            date=date.date(),
                            period=period
                        ).first()
                        
                        if existing:
                            continue
                        
                        # 创建新记录
                        bs = BalanceSheet(
                            symbol=stock.ticker,
                            date=date.date(),
                            period=period,
                            year=date.year
                        )
                        
                        # 使用FIELD_MAPPING映射字段
                        for yf_field, db_field in BalanceSheet.FIELD_MAPPING.items():
                            if yf_field in balance_sheet.index:
                                value = balance_sheet.loc[yf_field, date]
                                if pd.notna(value):
                                    setattr(bs, db_field, float(value))
                        
                        db.session.add(bs)
                        try:
                            db.session.commit()
                            total_count += 1
                        except Exception as e:
                            db.session.rollback()
                            logger.error(f"保存资产负债表数据失败: {str(e)}")
                            continue
                        
                except Exception as e:
                    logger.error(f"处理股票 {stock.ticker} 时发生错误: {str(e)}")
                    continue
            
            logger.info(f"成功更新 {total_count} 条资产负债表数据")
            return total_count
            
        except Exception as e:
            logger.error(f"更新资产负债表数据失败: {str(e)}")
            raise e

    @staticmethod
    def update_all_income_statements():
        """
        更新所有台股的利润表数据
        """
        try:
            # 获取所有台股列表
            stocks = StockListService.get_all_stocks()
            total_count = 0
            
            for stock in stocks:
                try:
                    # 获取yfinance数据
                    ticker = yf.Ticker(stock.ticker)
                    financials = ticker.quarterly_financials
                    
                    if financials is None or financials.empty:
                        logger.warning(f"无法获取 {stock.ticker} 的利润表数据")
                        continue
                    
                    # 转换数据
                    for date in financials.columns:
                        # 检查是否已存在该日期的数据
                        period = f"{date.year}-{date.quarter}"
                        existing = IncomeStatement.query.filter_by(
                            symbol=stock.ticker,
                            date=date.date(),
                            period=period
                        ).first()
                        
                        if existing:
                            continue
                        
                        # 创建新记录
                        is_data = IncomeStatement(
                            symbol=stock.ticker,
                            date=date.date(),
                            period=period,
                            year=date.year
                        )
                        
                        # 使用FIELD_MAPPING映射字段
                        for yf_field, db_field in IncomeStatement.FIELD_MAPPING.items():
                            if yf_field in financials.index:
                                value = financials.loc[yf_field, date]
                                if pd.notna(value):
                                    setattr(is_data, db_field, float(value))
                        
                        db.session.add(is_data)
                        try:
                            db.session.commit()
                            total_count += 1
                        except Exception as e:
                            db.session.rollback()
                            logger.error(f"保存利润表数据失败: {str(e)}")
                            continue
                        
                except Exception as e:
                    logger.error(f"处理股票 {stock.ticker} 时发生错误: {str(e)}")
                    continue
            
            logger.info(f"成功更新 {total_count} 条利润表数据")
            return total_count
            
        except Exception as e:
            logger.error(f"更新利润表数据失败: {str(e)}")
            raise e

    @staticmethod
    def update_all_cash_flows():
        """
        更新所有台股的现金流量表数据
        """
        try:
            # 获取所有台股列表
            stocks = StockListService.get_all_stocks()
            total_count = 0
            
            for stock in stocks:
                try:
                    # 获取yfinance数据
                    ticker = yf.Ticker(stock.ticker)
                    cash_flow = ticker.quarterly_cashflow
                    
                    if cash_flow is None or cash_flow.empty:
                        logger.warning(f"无法获取 {stock.ticker} 的现金流量表数据")
                        continue
                    
                    # 转换数据
                    for date in cash_flow.columns:
                        # 检查是否已存在该日期的数据
                        period = f"{date.year}-{date.quarter}"
                        existing = CashFlow.query.filter_by(
                            symbol=stock.ticker,
                            date=date.date(),
                            period=period
                        ).first()
                        
                        if existing:
                            continue
                        
                        # 创建新记录
                        cf_data = CashFlow(
                            symbol=stock.ticker,
                            date=date.date(),
                            period=period,
                            year=date.year
                        )
                        
                        # 使用FIELD_MAPPING映射字段
                        for yf_field, db_field in CashFlow.FIELD_MAPPING.items():
                            if yf_field in cash_flow.index:
                                value = cash_flow.loc[yf_field, date]
                                if pd.notna(value):
                                    setattr(cf_data, db_field, float(value))
                        
                        db.session.add(cf_data)
                        try:
                            db.session.commit()
                            total_count += 1
                        except Exception as e:
                            db.session.rollback()
                            logger.error(f"保存现金流量表数据失败: {str(e)}")
                            continue
                        
                except Exception as e:
                    logger.error(f"处理股票 {stock.ticker} 时发生错误: {str(e)}")
                    continue
            
            logger.info(f"成功更新 {total_count} 条现金流量表数据")
            return total_count
            
        except Exception as e:
            logger.error(f"更新现金流量表数据失败: {str(e)}")
            raise e

    @staticmethod
    def get_balance_sheet(ticker, query_date=None, quarters=4):
        """
        获取指定股票的资产负债表数据
        :param ticker: 股票代码
        :param query_date: 查询日期，默认为当前日期
        :param quarters: 查询的季度数，默认为4个季度
        :return: 资产负债表数据列表
        """
        try:
            if query_date is None:
                query_date = datetime.now().date()
            
            # 计算查询的日期范围
            end_date = query_date
            start_date = end_date - relativedelta(months=(quarters+1)*3)  # 增加一个季度的范围以確保能獲取到4個季度
            
            # 构建查询
            query = BalanceSheet.query.filter(
                BalanceSheet.symbol == ticker,
                BalanceSheet.date <= end_date,
                BalanceSheet.date >= start_date
            ).order_by(BalanceSheet.date.desc()).limit(quarters)  # 限制返回4個季度
            
            data = query.all()
            
            # 如果数据不足4个季度，尝试获取更多历史数据
            if len(data) < quarters:
                logger.warning(f"股票 {ticker} 在指定日期范围内只有 {len(data)} 个季度的数据")
            
            return [item.to_dict() for item in data]
            
        except Exception as e:
            logger.error(f"获取资产负债表数据失败: {str(e)}")
            raise e

    @staticmethod
    def get_income_statement(ticker, query_date=None, quarters=4):
        """
        获取指定股票的利润表数据
        :param ticker: 股票代码
        :param query_date: 查询日期，默认为当前日期
        :param quarters: 查询的季度数，默认为4个季度
        :return: 利润表数据列表
        """
        try:
            if query_date is None:
                query_date = datetime.now().date()
            
            # 计算查询的日期范围
            end_date = query_date
            start_date = end_date - relativedelta(months=(quarters+1)*3)  # 增加一个季度的范围以確保能獲取到4個季度
            
            # 构建查询
            query = IncomeStatement.query.filter(
                IncomeStatement.symbol == ticker,
                IncomeStatement.date <= end_date,
                IncomeStatement.date >= start_date
            ).order_by(IncomeStatement.date.desc()).limit(quarters)  # 限制返回4個季度
            
            data = query.all()
            
            # 如果数据不足4个季度，尝试获取更多历史数据
            if len(data) < quarters:
                logger.warning(f"股票 {ticker} 在指定日期范围内只有 {len(data)} 个季度的数据")
            
            return [item.to_dict() for item in data]
            
        except Exception as e:
            logger.error(f"获取利润表数据失败: {str(e)}")
            raise e

    @staticmethod
    def get_cash_flow(ticker, query_date=None, quarters=4):
        """
        获取指定股票的现金流量表数据
        :param ticker: 股票代码
        :param query_date: 查询日期，默认为当前日期
        :param quarters: 查询的季度数，默认为4个季度
        :return: 现金流量表数据列表
        """
        try:
            if query_date is None:
                query_date = datetime.now().date()
            
            # 计算查询的日期范围
            end_date = query_date
            start_date = end_date - relativedelta(months=(quarters+1)*3)  # 增加一个季度的范围以確保能獲取到4個季度
            
            # 构建查询
            query = CashFlow.query.filter(
                CashFlow.symbol == ticker,
                CashFlow.date <= end_date,
                CashFlow.date >= start_date
            ).order_by(CashFlow.date.desc()).limit(quarters)  # 限制返回4個季度
            
            data = query.all()
            
            # 如果数据不足4个季度，尝试获取更多历史数据
            if len(data) < quarters:
                logger.warning(f"股票 {ticker} 在指定日期范围内只有 {len(data)} 个季度的数据")
            
            return [item.to_dict() for item in data]
            
        except Exception as e:
            logger.error(f"获取现金流量表数据失败: {str(e)}")
            raise e

