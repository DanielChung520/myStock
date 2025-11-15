import uuid
from extensions import db
import bcrypt
import logging
from datetime import datetime
from decimal import Decimal

class IncomeStatement(db.Model):
    """利润表模型"""
    __tablename__ = 'income_statement'

    id = db.Column(db.Integer, primary_key=True)
    symbol = db.Column(db.String(20), nullable=False, comment='股票代码')
    date = db.Column(db.Date, nullable=False, comment='财报日期')
    period = db.Column(db.String(10), nullable=False, comment='财报期间(Q/Y)')
    year = db.Column(db.Integer, nullable=False, comment='财报年份')
    
    # 营业收入相关
    total_revenue = db.Column(db.Float, nullable=True, comment='总收入')
    operating_revenue = db.Column(db.Float, nullable=True, comment='营业收入')
    cost_of_revenue = db.Column(db.Float, nullable=True, comment='营业成本')
    gross_profit = db.Column(db.Float, nullable=True, comment='毛利润')
    
    # 营业费用
    operating_expense = db.Column(db.Float, nullable=True, comment='营业费用')
    selling_general_administration = db.Column(db.Float, nullable=True, comment='销售及管理费用')
    research_development = db.Column(db.Float, nullable=True, comment='研发费用')
    total_expenses = db.Column(db.Float, nullable=True, comment='总费用')
    
    # 营业利润
    operating_income = db.Column(db.Float, nullable=True, comment='营业利润')
    total_operating_income = db.Column(db.Float, nullable=True, comment='营业利润总额')
    
    # 利息相关
    interest_income = db.Column(db.Float, nullable=True, comment='利息收入')
    interest_expense = db.Column(db.Float, nullable=True, comment='利息支出')
    interest_income_non_operating = db.Column(db.Float, nullable=True, comment='非营业利息收入')
    interest_expense_non_operating = db.Column(db.Float, nullable=True, comment='非营业利息支出')
    net_non_operating_interest_income_expense = db.Column(db.Float, nullable=True, comment='非营业净利息收支')
    net_interest_income = db.Column(db.Float, nullable=True, comment='净利息收入')
    
    # 其他收入支出
    other_non_operating_income_expenses = db.Column(db.Float, nullable=True, comment='其他非营业收支')
    other_income_expense = db.Column(db.Float, nullable=True, comment='其他收支')
    
    # 税前及税后利润
    pretax_income = db.Column(db.Float, nullable=True, comment='税前利润')
    tax_provision = db.Column(db.Float, nullable=True, comment='所得税费用')
    tax_effect_unusual_items = db.Column(db.Float, nullable=True, comment='异常项目税后影响')
    tax_rate_calcs = db.Column(db.Float, nullable=True, comment='计算税率')
    
    # 净利润相关
    net_income_continuous_operations = db.Column(db.Float, nullable=True, comment='持续经营净利润')
    net_income_including_noncontrolling_interests = db.Column(db.Float, nullable=True, comment='含少数股东权益的净利润')
    net_income = db.Column(db.Float, nullable=True, comment='净利润')
    net_income_common_stockholders = db.Column(db.Float, nullable=True, comment='普通股股东净利润')
    net_income_from_continuing_and_discontinued_operation = db.Column(db.Float, nullable=True, comment='持续及终止经营净利润')
    net_income_from_continuing_operation_net_minority_interest = db.Column(db.Float, nullable=True, comment='持续经营净利润(不含少数股东权益)')
    diluted_ni_availto_com_stockholders = db.Column(db.Float, nullable=True, comment='稀释后普通股股东净利润')
    
    # 每股指标
    basic_eps = db.Column(db.Float, nullable=True, comment='基本每股收益')
    diluted_eps = db.Column(db.Float, nullable=True, comment='稀释每股收益')
    basic_average_shares = db.Column(db.Float, nullable=True, comment='基本平均股数')
    diluted_average_shares = db.Column(db.Float, nullable=True, comment='稀释平均股数')
    
    # 调整后指标
    normalized_income = db.Column(db.Float, nullable=True, comment='调整后净利润')
    normalized_ebitda = db.Column(db.Float, nullable=True, comment='调整后EBITDA')
    reconciled_cost_of_revenue = db.Column(db.Float, nullable=True, comment='调整后营业成本')
    reconciled_depreciation = db.Column(db.Float, nullable=True, comment='调整后折旧')
    
    # 其他指标
    ebit = db.Column(db.Float, nullable=True, comment='息税前利润')
    ebitda = db.Column(db.Float, nullable=True, comment='息税折旧摊销前利润')
    
    created_at = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    __table_args__ = (
        db.UniqueConstraint('symbol', 'date', 'period', name='uix_income_symbol_date_period'),
    )

    # 字段映射字典，用于与 yfinance 数据对应
    FIELD_MAPPING = {
        'Total Revenue': 'total_revenue',
        'Operating Revenue': 'operating_revenue',
        'Cost Of Revenue': 'cost_of_revenue',
        'Gross Profit': 'gross_profit',
        'Operating Expense': 'operating_expense',
        'Selling General And Administration': 'selling_general_administration',
        'Research And Development': 'research_development',
        'Total Expenses': 'total_expenses',
        'Operating Income': 'operating_income',
        'Total Operating Income As Reported': 'total_operating_income',
        'Interest Income': 'interest_income',
        'Interest Expense': 'interest_expense',
        'Interest Income Non Operating': 'interest_income_non_operating',
        'Interest Expense Non Operating': 'interest_expense_non_operating',
        'Net Non Operating Interest Income Expense': 'net_non_operating_interest_income_expense',
        'Net Interest Income': 'net_interest_income',
        'Other Non Operating Income Expenses': 'other_non_operating_income_expenses',
        'Other Income Expense': 'other_income_expense',
        'Pretax Income': 'pretax_income',
        'Tax Provision': 'tax_provision',
        'Tax Effect Of Unusual Items': 'tax_effect_unusual_items',
        'Tax Rate For Calcs': 'tax_rate_calcs',
        'Net Income Continuous Operations': 'net_income_continuous_operations',
        'Net Income Including Noncontrolling Interests': 'net_income_including_noncontrolling_interests',
        'Net Income': 'net_income',
        'Net Income Common Stockholders': 'net_income_common_stockholders',
        'Net Income From Continuing And Discontinued Operation': 'net_income_from_continuing_and_discontinued_operation',
        'Net Income From Continuing Operation Net Minority Interest': 'net_income_from_continuing_operation_net_minority_interest',
        'Diluted NI Availto Com Stockholders': 'diluted_ni_availto_com_stockholders',
        'Basic EPS': 'basic_eps',
        'Diluted EPS': 'diluted_eps',
        'Basic Average Shares': 'basic_average_shares',
        'Diluted Average Shares': 'diluted_average_shares',
        'Normalized Income': 'normalized_income',
        'Normalized EBITDA': 'normalized_ebitda',
        'Reconciled Cost Of Revenue': 'reconciled_cost_of_revenue',
        'Reconciled Depreciation': 'reconciled_depreciation',
        'EBIT': 'ebit',
        'EBITDA': 'ebitda'
    }

    def to_dict(self):
        return {k: v for k, v in self.__dict__.items() if not k.startswith('_')}

class BalanceSheet(db.Model):
    """资产负债表模型"""
    __tablename__ = 'balance_sheet'

    id = db.Column(db.Integer, primary_key=True)
    symbol = db.Column(db.String(20), nullable=False, comment='股票代码')
    date = db.Column(db.Date, nullable=False, comment='财报日期')
    period = db.Column(db.String(10), nullable=False, comment='财报期间(Q/Y)')
    year = db.Column(db.Integer, nullable=False, comment='财报年份')
    
    # 现金及等价物 (Cash and Cash Equivalents)
    cash = db.Column(db.Float, nullable=True, comment='现金及等价物')
    cash_equiv = db.Column(db.Float, nullable=True, comment='现金等价物')
    cash_financial = db.Column(db.Float, nullable=True, comment='金融现金')
    
    # 短期投资 (Short Term Investments)
    short_term_invest = db.Column(db.Float, nullable=True, comment='短期投资')
    other_short_term_invest = db.Column(db.Float, nullable=True, comment='其他短期投资')
    cash_equiv_short_term_invest = db.Column(db.Float, nullable=True, comment='现金等价物及短期投资')
    
    # 应收账款 (Receivables)
    accounts_receivable = db.Column(db.Float, nullable=True, comment='应收账款')
    other_receivables = db.Column(db.Float, nullable=True, comment='其他应收款')
    receivables = db.Column(db.Float, nullable=True, comment='应收款项总额')
    
    # 存货 (Inventory)
    inventory = db.Column(db.Float, nullable=True, comment='存货')
    
    # 其他流动资产 (Other Current Assets)
    other_current_assets = db.Column(db.Float, nullable=True, comment='其他流动资产')
    
    # 流动资产总额 (Total Current Assets)
    current_assets = db.Column(db.Float, nullable=True, comment='流动资产总额')
    
    # 固定资产 (Property, Plant and Equipment)
    properties = db.Column(db.Float, nullable=True, comment='不动产')
    land_improvements = db.Column(db.Float, nullable=True, comment='土地及改良')
    machinery_equipment = db.Column(db.Float, nullable=True, comment='机器设备')
    other_properties = db.Column(db.Float, nullable=True, comment='其他不动产')
    leases = db.Column(db.Float, nullable=True, comment='租赁')
    gross_ppe = db.Column(db.Float, nullable=True, comment='固定资产原值')
    accumulated_depreciation = db.Column(db.Float, nullable=True, comment='累计折旧')
    net_ppe = db.Column(db.Float, nullable=True, comment='固定资产净值')
    
    # 投资 (Investments)
    available_sale_securities = db.Column(db.Float, nullable=True, comment='可供出售证券')
    investment_financial_assets = db.Column(db.Float, nullable=True, comment='金融资产投资')
    other_investments = db.Column(db.Float, nullable=True, comment='其他投资')
    investments_advances = db.Column(db.Float, nullable=True, comment='投资及预付款')
    
    # 递延资产 (Deferred Assets)
    non_current_deferred_taxes_assets = db.Column(db.Float, nullable=True, comment='递延所得税资产')
    non_current_deferred_assets = db.Column(db.Float, nullable=True, comment='递延资产')
    other_non_current_assets = db.Column(db.Float, nullable=True, comment='其他非流动资产')
    
    # 非流动资产总额 (Total Non Current Assets)
    total_non_current_assets = db.Column(db.Float, nullable=True, comment='非流动资产总额')
    
    # 总资产 (Total Assets)
    total_assets = db.Column(db.Float, nullable=True, comment='总资产')
    
    # 流动负债 (Current Liabilities)
    accounts_payable = db.Column(db.Float, nullable=True, comment='应付账款')
    income_tax_payable = db.Column(db.Float, nullable=True, comment='应付所得税')
    total_tax_payable = db.Column(db.Float, nullable=True, comment='应付税款总额')
    payables = db.Column(db.Float, nullable=True, comment='应付款项')
    payables_accrued_expenses = db.Column(db.Float, nullable=True, comment='应付款项及应计费用')
    commercial_paper = db.Column(db.Float, nullable=True, comment='商业票据')
    other_current_borrowings = db.Column(db.Float, nullable=True, comment='其他短期借款')
    current_debt = db.Column(db.Float, nullable=True, comment='短期借款')
    current_capital_lease_obligation = db.Column(db.Float, nullable=True, comment='短期资本租赁义务')
    current_debt_capital_lease = db.Column(db.Float, nullable=True, comment='短期借款及资本租赁')
    current_deferred_revenue = db.Column(db.Float, nullable=True, comment='递延收入')
    current_deferred_liabilities = db.Column(db.Float, nullable=True, comment='递延负债')
    other_current_liabilities = db.Column(db.Float, nullable=True, comment='其他流动负债')
    current_liabilities = db.Column(db.Float, nullable=True, comment='流动负债总额')
    
    # 长期负债 (Long Term Liabilities)
    long_term_debt = db.Column(db.Float, nullable=True, comment='长期借款')
    long_term_capital_lease_obligation = db.Column(db.Float, nullable=True, comment='长期资本租赁义务')
    long_term_debt_capital_lease = db.Column(db.Float, nullable=True, comment='长期借款及资本租赁')
    trade_payables_non_current = db.Column(db.Float, nullable=True, comment='长期应付账款')
    other_non_current_liabilities = db.Column(db.Float, nullable=True, comment='其他长期负债')
    total_non_current_liabilities = db.Column(db.Float, nullable=True, comment='长期负债总额')
    
    # 总负债 (Total Liabilities)
    total_liabilities = db.Column(db.Float, nullable=True, comment='总负债')
    
    # 股东权益 (Stockholders Equity)
    common_stock = db.Column(db.Float, nullable=True, comment='普通股')
    capital_stock = db.Column(db.Float, nullable=True, comment='股本')
    retained_earnings = db.Column(db.Float, nullable=True, comment='留存收益')
    other_equity_adjustments = db.Column(db.Float, nullable=True, comment='其他权益调整')
    gains_losses_not_affecting_retained_earnings = db.Column(db.Float, nullable=True, comment='不影响留存收益的损益')
    stockholders_equity = db.Column(db.Float, nullable=True, comment='股东权益')
    total_equity_gross_minority_interest = db.Column(db.Float, nullable=True, comment='股东权益总额(含少数股东权益)')
    total_capitalization = db.Column(db.Float, nullable=True, comment='总资本')
    common_stock_equity = db.Column(db.Float, nullable=True, comment='普通股权益')
    capital_lease_obligations = db.Column(db.Float, nullable=True, comment='资本租赁义务')
    net_tangible_assets = db.Column(db.Float, nullable=True, comment='有形资产净值')
    working_capital = db.Column(db.Float, nullable=True, comment='营运资金')
    invested_capital = db.Column(db.Float, nullable=True, comment='投入资本')
    tangible_book_value = db.Column(db.Float, nullable=True, comment='有形账面价值')
    total_debt = db.Column(db.Float, nullable=True, comment='总债务')
    net_debt = db.Column(db.Float, nullable=True, comment='净债务')
    share_issued = db.Column(db.Float, nullable=True, comment='已发行股份')
    ordinary_shares_number = db.Column(db.Float, nullable=True, comment='普通股数量')
    treasury_shares_number = db.Column(db.Float, nullable=True, comment='库存股数量')
    
    created_at = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    __table_args__ = (
        db.UniqueConstraint('symbol', 'date', 'period', name='uix_balance_symbol_date_period'),
    )

    # 字段映射字典，用于与 yfinance 数据对应
    FIELD_MAPPING = {
        'Cash And Cash Equivalents': 'cash',
        'Cash Equivalents': 'cash_equiv',
        'Cash Financial': 'cash_financial',
        'Other Short Term Investments': 'other_short_term_invest',
        'Cash Cash Equivalents And Short Term Investments': 'cash_equiv_short_term_invest',
        'Accounts Receivable': 'accounts_receivable',
        'Other Receivables': 'other_receivables',
        'Receivables': 'receivables',
        'Inventory': 'inventory',
        'Other Current Assets': 'other_current_assets',
        'Current Assets': 'current_assets',
        'Properties': 'properties',
        'Land And Improvements': 'land_improvements',
        'Machinery Furniture Equipment': 'machinery_equipment',
        'Other Properties': 'other_properties',
        'Leases': 'leases',
        'Gross PPE': 'gross_ppe',
        'Accumulated Depreciation': 'accumulated_depreciation',
        'Net PPE': 'net_ppe',
        'Available For Sale Securities': 'available_sale_securities',
        'Investmentin Financial Assets': 'investment_financial_assets',
        'Other Investments': 'other_investments',
        'Investments And Advances': 'investments_advances',
        'Non Current Deferred Taxes Assets': 'non_current_deferred_taxes_assets',
        'Non Current Deferred Assets': 'non_current_deferred_assets',
        'Other Non Current Assets': 'other_non_current_assets',
        'Total Non Current Assets': 'total_non_current_assets',
        'Total Assets': 'total_assets',
        'Accounts Payable': 'accounts_payable',
        'Income Tax Payable': 'income_tax_payable',
        'Total Tax Payable': 'total_tax_payable',
        'Payables': 'payables',
        'Payables And Accrued Expenses': 'payables_accrued_expenses',
        'Commercial Paper': 'commercial_paper',
        'Other Current Borrowings': 'other_current_borrowings',
        'Current Debt': 'current_debt',
        'Current Capital Lease Obligation': 'current_capital_lease_obligation',
        'Current Debt And Capital Lease Obligation': 'current_debt_capital_lease',
        'Current Deferred Revenue': 'current_deferred_revenue',
        'Current Deferred Liabilities': 'current_deferred_liabilities',
        'Other Current Liabilities': 'other_current_liabilities',
        'Current Liabilities': 'current_liabilities',
        'Long Term Debt': 'long_term_debt',
        'Long Term Capital Lease Obligation': 'long_term_capital_lease_obligation',
        'Long Term Debt And Capital Lease Obligation': 'long_term_debt_capital_lease',
        'Tradeand Other Payables Non Current': 'trade_payables_non_current',
        'Other Non Current Liabilities': 'other_non_current_liabilities',
        'Total Non Current Liabilities Net Minority Interest': 'total_non_current_liabilities',
        'Total Liabilities Net Minority Interest': 'total_liabilities',
        'Common Stock': 'common_stock',
        'Capital Stock': 'capital_stock',
        'Retained Earnings': 'retained_earnings',
        'Other Equity Adjustments': 'other_equity_adjustments',
        'Gains Losses Not Affecting Retained Earnings': 'gains_losses_not_affecting_retained_earnings',
        'Stockholders Equity': 'stockholders_equity',
        'Total Equity Gross Minority Interest': 'total_equity_gross_minority_interest',
        'Total Capitalization': 'total_capitalization',
        'Common Stock Equity': 'common_stock_equity',
        'Capital Lease Obligations': 'capital_lease_obligations',
        'Net Tangible Assets': 'net_tangible_assets',
        'Working Capital': 'working_capital',
        'Invested Capital': 'invested_capital',
        'Tangible Book Value': 'tangible_book_value',
        'Total Debt': 'total_debt',
        'Net Debt': 'net_debt',
        'Share Issued': 'share_issued',
        'Ordinary Shares Number': 'ordinary_shares_number',
        'Treasury Shares Number': 'treasury_shares_number'
    }

    def to_dict(self):
        return {k: v for k, v in self.__dict__.items() if not k.startswith('_')}

class CashFlow(db.Model):
    """现金流量表模型"""
    __tablename__ = 'cash_flow'

    id = db.Column(db.Integer, primary_key=True)
    symbol = db.Column(db.String(20), nullable=False, comment='股票代码')
    date = db.Column(db.Date, nullable=False, comment='财报日期')
    period = db.Column(db.String(10), nullable=False, comment='财报期间(Q/Y)')
    year = db.Column(db.Integer, nullable=False, comment='财报年份')
    
    # 经营活动现金流
    operating_cash_flow = db.Column(db.Float, nullable=True, comment='经营活动现金流')
    cash_flow_from_continuing_operating_activities = db.Column(db.Float, nullable=True, comment='持续经营活动的现金流')
    net_income_from_continuing_operations = db.Column(db.Float, nullable=True, comment='持续经营净利润')
    
    # 折旧摊销
    depreciation_and_amortization = db.Column(db.Float, nullable=True, comment='折旧和摊销')
    depreciation_amortization_depletion = db.Column(db.Float, nullable=True, comment='折旧、摊销和损耗')
    
    # 递延税项
    deferred_income_tax = db.Column(db.Float, nullable=True, comment='递延所得税')
    deferred_tax = db.Column(db.Float, nullable=True, comment='递延税项')
    
    # 非现金项目
    stock_based_compensation = db.Column(db.Float, nullable=True, comment='股票薪酬')
    other_non_cash_items = db.Column(db.Float, nullable=True, comment='其他非现金项目')
    
    # 营运资金变动
    change_in_working_capital = db.Column(db.Float, nullable=True, comment='营运资金变动')
    change_in_other_working_capital = db.Column(db.Float, nullable=True, comment='其他营运资金变动')
    change_in_receivables = db.Column(db.Float, nullable=True, comment='应收账款变动')
    changes_in_account_receivables = db.Column(db.Float, nullable=True, comment='应收账款变动')
    change_in_inventory = db.Column(db.Float, nullable=True, comment='存货变动')
    change_in_account_payable = db.Column(db.Float, nullable=True, comment='应付账款变动')
    change_in_payable = db.Column(db.Float, nullable=True, comment='应付款项变动')
    change_in_payables_and_accrued_expense = db.Column(db.Float, nullable=True, comment='应付款项及应计费用变动')
    change_in_other_current_assets = db.Column(db.Float, nullable=True, comment='其他流动资产变动')
    change_in_other_current_liabilities = db.Column(db.Float, nullable=True, comment='其他流动负债变动')
    
    # 投资活动现金流
    investing_cash_flow = db.Column(db.Float, nullable=True, comment='投资活动现金流')
    cash_flow_from_continuing_investing_activities = db.Column(db.Float, nullable=True, comment='持续投资活动的现金流')
    net_other_investing_changes = db.Column(db.Float, nullable=True, comment='其他投资活动净变动')
    
    # 固定资产相关
    net_ppe_purchase_and_sale = db.Column(db.Float, nullable=True, comment='固定资产买卖净额')
    purchase_of_ppe = db.Column(db.Float, nullable=True, comment='固定资产购置')
    capital_expenditure = db.Column(db.Float, nullable=True, comment='资本支出')
    
    # 投资相关
    net_investment_purchase_and_sale = db.Column(db.Float, nullable=True, comment='投资买卖净额')
    purchase_of_investment = db.Column(db.Float, nullable=True, comment='投资支出')
    sale_of_investment = db.Column(db.Float, nullable=True, comment='投资收入')
    
    # 企业并购
    net_business_purchase_and_sale = db.Column(db.Float, nullable=True, comment='企业买卖净额')
    purchase_of_business = db.Column(db.Float, nullable=True, comment='企业收购')
    
    # 筹资活动现金流
    financing_cash_flow = db.Column(db.Float, nullable=True, comment='筹资活动现金流')
    cash_flow_from_continuing_financing_activities = db.Column(db.Float, nullable=True, comment='持续筹资活动的现金流')
    net_other_financing_charges = db.Column(db.Float, nullable=True, comment='其他筹资费用净额')
    
    # 债务相关
    net_issuance_payments_of_debt = db.Column(db.Float, nullable=True, comment='债务净发行/偿还')
    net_short_term_debt_issuance = db.Column(db.Float, nullable=True, comment='短期债务净发行')
    net_long_term_debt_issuance = db.Column(db.Float, nullable=True, comment='长期债务净发行')
    long_term_debt_issuance = db.Column(db.Float, nullable=True, comment='长期债务发行')
    long_term_debt_payments = db.Column(db.Float, nullable=True, comment='长期债务偿还')
    issuance_of_debt = db.Column(db.Float, nullable=True, comment='债务发行')
    repayment_of_debt = db.Column(db.Float, nullable=True, comment='债务偿还')
    
    # 股票相关
    net_common_stock_issuance = db.Column(db.Float, nullable=True, comment='普通股净发行')
    common_stock_issuance = db.Column(db.Float, nullable=True, comment='普通股发行')
    common_stock_payments = db.Column(db.Float, nullable=True, comment='普通股支付')
    issuance_of_capital_stock = db.Column(db.Float, nullable=True, comment='股本发行')
    repurchase_of_capital_stock = db.Column(db.Float, nullable=True, comment='股本回购')
    
    # 股利相关
    cash_dividends_paid = db.Column(db.Float, nullable=True, comment='现金股利支付')
    common_stock_dividend_paid = db.Column(db.Float, nullable=True, comment='普通股股利支付')
    
    # 现金变动
    changes_in_cash = db.Column(db.Float, nullable=True, comment='现金变动')
    beginning_cash_position = db.Column(db.Float, nullable=True, comment='期初现金余额')
    end_cash_position = db.Column(db.Float, nullable=True, comment='期末现金余额')
    
    # 补充数据
    income_tax_paid_supplemental_data = db.Column(db.Float, nullable=True, comment='所得税支付(补充)')
    interest_paid_supplemental_data = db.Column(db.Float, nullable=True, comment='利息支付(补充)')
    
    # 自由现金流
    free_cash_flow = db.Column(db.Float, nullable=True, comment='自由现金流')
    
    created_at = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    __table_args__ = (
        db.UniqueConstraint('symbol', 'date', 'period', name='uix_cashflow_symbol_date_period'),
    )

    # 字段映射字典，用于与 yfinance 数据对应
    FIELD_MAPPING = {
        'Operating Cash Flow': 'operating_cash_flow',
        'Cash Flow From Continuing Operating Activities': 'cash_flow_from_continuing_operating_activities',
        'Net Income From Continuing Operations': 'net_income_from_continuing_operations',
        'Depreciation And Amortization': 'depreciation_and_amortization',
        'Depreciation Amortization Depletion': 'depreciation_amortization_depletion',
        'Deferred Income Tax': 'deferred_income_tax',
        'Deferred Tax': 'deferred_tax',
        'Stock Based Compensation': 'stock_based_compensation',
        'Other Non Cash Items': 'other_non_cash_items',
        'Change In Working Capital': 'change_in_working_capital',
        'Change In Other Working Capital': 'change_in_other_working_capital',
        'Change In Receivables': 'change_in_receivables',
        'Changes In Account Receivables': 'changes_in_account_receivables',
        'Change In Inventory': 'change_in_inventory',
        'Change In Account Payable': 'change_in_account_payable',
        'Change In Payable': 'change_in_payable',
        'Change In Payables And Accrued Expense': 'change_in_payables_and_accrued_expense',
        'Change In Other Current Assets': 'change_in_other_current_assets',
        'Change In Other Current Liabilities': 'change_in_other_current_liabilities',
        'Investing Cash Flow': 'investing_cash_flow',
        'Cash Flow From Continuing Investing Activities': 'cash_flow_from_continuing_investing_activities',
        'Net Other Investing Changes': 'net_other_investing_changes',
        'Net PPE Purchase And Sale': 'net_ppe_purchase_and_sale',
        'Purchase Of PPE': 'purchase_of_ppe',
        'Capital Expenditure': 'capital_expenditure',
        'Net Investment Purchase And Sale': 'net_investment_purchase_and_sale',
        'Purchase Of Investment': 'purchase_of_investment',
        'Sale Of Investment': 'sale_of_investment',
        'Net Business Purchase And Sale': 'net_business_purchase_and_sale',
        'Purchase Of Business': 'purchase_of_business',
        'Financing Cash Flow': 'financing_cash_flow',
        'Cash Flow From Continuing Financing Activities': 'cash_flow_from_continuing_financing_activities',
        'Net Other Financing Charges': 'net_other_financing_charges',
        'Net Issuance Payments Of Debt': 'net_issuance_payments_of_debt',
        'Net Short Term Debt Issuance': 'net_short_term_debt_issuance',
        'Net Long Term Debt Issuance': 'net_long_term_debt_issuance',
        'Long Term Debt Issuance': 'long_term_debt_issuance',
        'Long Term Debt Payments': 'long_term_debt_payments',
        'Issuance Of Debt': 'issuance_of_debt',
        'Repayment Of Debt': 'repayment_of_debt',
        'Net Common Stock Issuance': 'net_common_stock_issuance',
        'Common Stock Issuance': 'common_stock_issuance',
        'Common Stock Payments': 'common_stock_payments',
        'Issuance Of Capital Stock': 'issuance_of_capital_stock',
        'Repurchase Of Capital Stock': 'repurchase_of_capital_stock',
        'Cash Dividends Paid': 'cash_dividends_paid',
        'Common Stock Dividend Paid': 'common_stock_dividend_paid',
        'Changes In Cash': 'changes_in_cash',
        'Beginning Cash Position': 'beginning_cash_position',
        'End Cash Position': 'end_cash_position',
        'Income Tax Paid Supplemental Data': 'income_tax_paid_supplemental_data',
        'Interest Paid Supplemental Data': 'interest_paid_supplemental_data',
        'Free Cash Flow': 'free_cash_flow'
    }

    def to_dict(self):
        return {k: v for k, v in self.__dict__.items() if not k.startswith('_')}

