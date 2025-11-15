"""create financial tables

Revision ID: create_financial_tables
Revises: 
Create Date: 2024-03-21 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from datetime import datetime

# revision identifiers, used by Alembic.
revision = 'create_financial_tables'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    # 创建资产负债表
    op.create_table(
        'balance_sheet',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('symbol', sa.String(20), nullable=False),
        sa.Column('date', sa.Date(), nullable=False),
        sa.Column('period', sa.String(10), nullable=False),
        sa.Column('year', sa.Integer(), nullable=False),
        
        # 现金及等价物
        sa.Column('cash', sa.Float(), nullable=True),
        sa.Column('cash_equiv', sa.Float(), nullable=True),
        sa.Column('cash_financial', sa.Float(), nullable=True),
        
        # 短期投资
        sa.Column('short_term_invest', sa.Float(), nullable=True),
        sa.Column('other_short_term_invest', sa.Float(), nullable=True),
        sa.Column('cash_equiv_short_term_invest', sa.Float(), nullable=True),
        
        # 应收账款
        sa.Column('accounts_receivable', sa.Float(), nullable=True),
        sa.Column('other_receivables', sa.Float(), nullable=True),
        sa.Column('receivables', sa.Float(), nullable=True),
        
        # 存货
        sa.Column('inventory', sa.Float(), nullable=True),
        
        # 其他流动资产
        sa.Column('other_current_assets', sa.Float(), nullable=True),
        
        # 流动资产总额
        sa.Column('current_assets', sa.Float(), nullable=True),
        
        # 固定资产
        sa.Column('properties', sa.Float(), nullable=True),
        sa.Column('land_improvements', sa.Float(), nullable=True),
        sa.Column('machinery_equipment', sa.Float(), nullable=True),
        sa.Column('other_properties', sa.Float(), nullable=True),
        sa.Column('leases', sa.Float(), nullable=True),
        sa.Column('gross_ppe', sa.Float(), nullable=True),
        sa.Column('accumulated_depreciation', sa.Float(), nullable=True),
        sa.Column('net_ppe', sa.Float(), nullable=True),
        
        # 投资
        sa.Column('available_sale_securities', sa.Float(), nullable=True),
        sa.Column('investment_financial_assets', sa.Float(), nullable=True),
        sa.Column('other_investments', sa.Float(), nullable=True),
        sa.Column('investments_advances', sa.Float(), nullable=True),
        
        # 递延资产
        sa.Column('non_current_deferred_taxes_assets', sa.Float(), nullable=True),
        sa.Column('non_current_deferred_assets', sa.Float(), nullable=True),
        sa.Column('other_non_current_assets', sa.Float(), nullable=True),
        
        # 非流动资产总额
        sa.Column('total_non_current_assets', sa.Float(), nullable=True),
        
        # 总资产
        sa.Column('total_assets', sa.Float(), nullable=True),
        
        # 流动负债
        sa.Column('accounts_payable', sa.Float(), nullable=True),
        sa.Column('income_tax_payable', sa.Float(), nullable=True),
        sa.Column('total_tax_payable', sa.Float(), nullable=True),
        sa.Column('payables', sa.Float(), nullable=True),
        sa.Column('payables_accrued_expenses', sa.Float(), nullable=True),
        sa.Column('commercial_paper', sa.Float(), nullable=True),
        sa.Column('other_current_borrowings', sa.Float(), nullable=True),
        sa.Column('current_debt', sa.Float(), nullable=True),
        sa.Column('current_capital_lease_obligation', sa.Float(), nullable=True),
        sa.Column('current_debt_capital_lease', sa.Float(), nullable=True),
        sa.Column('current_deferred_revenue', sa.Float(), nullable=True),
        sa.Column('current_deferred_liabilities', sa.Float(), nullable=True),
        sa.Column('other_current_liabilities', sa.Float(), nullable=True),
        sa.Column('current_liabilities', sa.Float(), nullable=True),
        
        # 长期负债
        sa.Column('long_term_debt', sa.Float(), nullable=True),
        sa.Column('long_term_capital_lease_obligation', sa.Float(), nullable=True),
        sa.Column('long_term_debt_capital_lease', sa.Float(), nullable=True),
        sa.Column('trade_payables_non_current', sa.Float(), nullable=True),
        sa.Column('other_non_current_liabilities', sa.Float(), nullable=True),
        sa.Column('total_non_current_liabilities', sa.Float(), nullable=True),
        
        # 总负债
        sa.Column('total_liabilities', sa.Float(), nullable=True),
        
        # 股东权益
        sa.Column('common_stock', sa.Float(), nullable=True),
        sa.Column('capital_stock', sa.Float(), nullable=True),
        sa.Column('retained_earnings', sa.Float(), nullable=True),
        sa.Column('other_equity_adjustments', sa.Float(), nullable=True),
        sa.Column('gains_losses_not_affecting_retained_earnings', sa.Float(), nullable=True),
        sa.Column('stockholders_equity', sa.Float(), nullable=True),
        sa.Column('total_equity_gross_minority_interest', sa.Float(), nullable=True),
        sa.Column('total_capitalization', sa.Float(), nullable=True),
        sa.Column('common_stock_equity', sa.Float(), nullable=True),
        sa.Column('capital_lease_obligations', sa.Float(), nullable=True),
        sa.Column('net_tangible_assets', sa.Float(), nullable=True),
        sa.Column('working_capital', sa.Float(), nullable=True),
        sa.Column('invested_capital', sa.Float(), nullable=True),
        sa.Column('tangible_book_value', sa.Float(), nullable=True),
        sa.Column('total_debt', sa.Float(), nullable=True),
        sa.Column('net_debt', sa.Float(), nullable=True),
        sa.Column('share_issued', sa.Float(), nullable=True),
        sa.Column('ordinary_shares_number', sa.Float(), nullable=True),
        sa.Column('treasury_shares_number', sa.Float(), nullable=True),
        
        sa.Column('created_at', sa.DateTime(), default=datetime.now),
        sa.Column('updated_at', sa.DateTime(), default=datetime.now, onupdate=datetime.now),
        
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('symbol', 'date', 'period', name='uix_balance_symbol_date_period')
    )

    # 创建利润表
    op.create_table(
        'income_statement',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('symbol', sa.String(20), nullable=False),
        sa.Column('date', sa.Date(), nullable=False),
        sa.Column('period', sa.String(10), nullable=False),
        sa.Column('year', sa.Integer(), nullable=False),
        
        # 营业收入相关
        sa.Column('total_revenue', sa.Float(), nullable=True),
        sa.Column('operating_revenue', sa.Float(), nullable=True),
        sa.Column('cost_of_revenue', sa.Float(), nullable=True),
        sa.Column('gross_profit', sa.Float(), nullable=True),
        
        # 营业费用
        sa.Column('operating_expense', sa.Float(), nullable=True),
        sa.Column('selling_general_administration', sa.Float(), nullable=True),
        sa.Column('research_development', sa.Float(), nullable=True),
        sa.Column('total_expenses', sa.Float(), nullable=True),
        
        # 营业利润
        sa.Column('operating_income', sa.Float(), nullable=True),
        sa.Column('total_operating_income', sa.Float(), nullable=True),
        
        # 利息相关
        sa.Column('interest_income', sa.Float(), nullable=True),
        sa.Column('interest_expense', sa.Float(), nullable=True),
        sa.Column('interest_income_non_operating', sa.Float(), nullable=True),
        sa.Column('interest_expense_non_operating', sa.Float(), nullable=True),
        sa.Column('net_non_operating_interest_income_expense', sa.Float(), nullable=True),
        sa.Column('net_interest_income', sa.Float(), nullable=True),
        
        # 其他收入支出
        sa.Column('other_non_operating_income_expenses', sa.Float(), nullable=True),
        sa.Column('other_income_expense', sa.Float(), nullable=True),
        
        # 税前及税后利润
        sa.Column('pretax_income', sa.Float(), nullable=True),
        sa.Column('tax_provision', sa.Float(), nullable=True),
        sa.Column('tax_effect_unusual_items', sa.Float(), nullable=True),
        sa.Column('tax_rate_calcs', sa.Float(), nullable=True),
        
        # 净利润相关
        sa.Column('net_income_continuous_operations', sa.Float(), nullable=True),
        sa.Column('net_income_including_noncontrolling_interests', sa.Float(), nullable=True),
        sa.Column('net_income', sa.Float(), nullable=True),
        sa.Column('net_income_common_stockholders', sa.Float(), nullable=True),
        sa.Column('net_income_from_continuing_and_discontinued_operation', sa.Float(), nullable=True),
        sa.Column('net_income_from_continuing_operation_net_minority_interest', sa.Float(), nullable=True),
        sa.Column('diluted_ni_availto_com_stockholders', sa.Float(), nullable=True),
        
        # 每股指标
        sa.Column('basic_eps', sa.Float(), nullable=True),
        sa.Column('diluted_eps', sa.Float(), nullable=True),
        sa.Column('basic_average_shares', sa.Float(), nullable=True),
        sa.Column('diluted_average_shares', sa.Float(), nullable=True),
        
        # 调整后指标
        sa.Column('normalized_income', sa.Float(), nullable=True),
        sa.Column('normalized_ebitda', sa.Float(), nullable=True),
        sa.Column('reconciled_cost_of_revenue', sa.Float(), nullable=True),
        sa.Column('reconciled_depreciation', sa.Float(), nullable=True),
        
        # 其他指标
        sa.Column('ebit', sa.Float(), nullable=True),
        sa.Column('ebitda', sa.Float(), nullable=True),
        
        sa.Column('created_at', sa.DateTime(), default=datetime.now),
        sa.Column('updated_at', sa.DateTime(), default=datetime.now, onupdate=datetime.now),
        
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('symbol', 'date', 'period', name='uix_income_symbol_date_period')
    )

    # 创建现金流量表
    op.create_table(
        'cash_flow',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('symbol', sa.String(20), nullable=False),
        sa.Column('date', sa.Date(), nullable=False),
        sa.Column('period', sa.String(10), nullable=False),
        sa.Column('year', sa.Integer(), nullable=False),
        
        # 经营活动现金流
        sa.Column('operating_cash_flow', sa.Float(), nullable=True),
        sa.Column('cash_flow_from_continuing_operating_activities', sa.Float(), nullable=True),
        sa.Column('net_income_from_continuing_operations', sa.Float(), nullable=True),
        
        # 折旧摊销
        sa.Column('depreciation_and_amortization', sa.Float(), nullable=True),
        sa.Column('depreciation_amortization_depletion', sa.Float(), nullable=True),
        
        # 递延税项
        sa.Column('deferred_income_tax', sa.Float(), nullable=True),
        sa.Column('deferred_tax', sa.Float(), nullable=True),
        
        # 非现金项目
        sa.Column('stock_based_compensation', sa.Float(), nullable=True),
        sa.Column('other_non_cash_items', sa.Float(), nullable=True),
        
        # 营运资金变动
        sa.Column('change_in_working_capital', sa.Float(), nullable=True),
        sa.Column('change_in_other_working_capital', sa.Float(), nullable=True),
        sa.Column('change_in_receivables', sa.Float(), nullable=True),
        sa.Column('changes_in_account_receivables', sa.Float(), nullable=True),
        sa.Column('change_in_inventory', sa.Float(), nullable=True),
        sa.Column('change_in_account_payable', sa.Float(), nullable=True),
        sa.Column('change_in_payable', sa.Float(), nullable=True),
        sa.Column('change_in_payables_and_accrued_expense', sa.Float(), nullable=True),
        sa.Column('change_in_other_current_assets', sa.Float(), nullable=True),
        sa.Column('change_in_other_current_liabilities', sa.Float(), nullable=True),
        
        # 投资活动现金流
        sa.Column('investing_cash_flow', sa.Float(), nullable=True),
        sa.Column('cash_flow_from_continuing_investing_activities', sa.Float(), nullable=True),
        sa.Column('net_other_investing_changes', sa.Float(), nullable=True),
        
        # 固定资产相关
        sa.Column('net_ppe_purchase_and_sale', sa.Float(), nullable=True),
        sa.Column('purchase_of_ppe', sa.Float(), nullable=True),
        sa.Column('capital_expenditure', sa.Float(), nullable=True),
        
        # 投资相关
        sa.Column('net_investment_purchase_and_sale', sa.Float(), nullable=True),
        sa.Column('purchase_of_investment', sa.Float(), nullable=True),
        sa.Column('sale_of_investment', sa.Float(), nullable=True),
        
        # 企业并购
        sa.Column('net_business_purchase_and_sale', sa.Float(), nullable=True),
        sa.Column('purchase_of_business', sa.Float(), nullable=True),
        
        # 筹资活动现金流
        sa.Column('financing_cash_flow', sa.Float(), nullable=True),
        sa.Column('cash_flow_from_continuing_financing_activities', sa.Float(), nullable=True),
        sa.Column('net_other_financing_charges', sa.Float(), nullable=True),
        
        # 债务相关
        sa.Column('net_issuance_payments_of_debt', sa.Float(), nullable=True),
        sa.Column('net_short_term_debt_issuance', sa.Float(), nullable=True),
        sa.Column('net_long_term_debt_issuance', sa.Float(), nullable=True),
        sa.Column('long_term_debt_issuance', sa.Float(), nullable=True),
        sa.Column('long_term_debt_payments', sa.Float(), nullable=True),
        sa.Column('issuance_of_debt', sa.Float(), nullable=True),
        sa.Column('repayment_of_debt', sa.Float(), nullable=True),
        
        # 股票相关
        sa.Column('net_common_stock_issuance', sa.Float(), nullable=True),
        sa.Column('common_stock_issuance', sa.Float(), nullable=True),
        sa.Column('common_stock_payments', sa.Float(), nullable=True),
        sa.Column('issuance_of_capital_stock', sa.Float(), nullable=True),
        sa.Column('repurchase_of_capital_stock', sa.Float(), nullable=True),
        
        # 股利相关
        sa.Column('cash_dividends_paid', sa.Float(), nullable=True),
        sa.Column('common_stock_dividend_paid', sa.Float(), nullable=True),
        
        # 现金变动
        sa.Column('changes_in_cash', sa.Float(), nullable=True),
        sa.Column('beginning_cash_position', sa.Float(), nullable=True),
        sa.Column('end_cash_position', sa.Float(), nullable=True),
        
        # 补充数据
        sa.Column('income_tax_paid_supplemental_data', sa.Float(), nullable=True),
        sa.Column('interest_paid_supplemental_data', sa.Float(), nullable=True),
        
        # 自由现金流
        sa.Column('free_cash_flow', sa.Float(), nullable=True),
        
        sa.Column('created_at', sa.DateTime(), default=datetime.now),
        sa.Column('updated_at', sa.DateTime(), default=datetime.now, onupdate=datetime.now),
        
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('symbol', 'date', 'period', name='uix_cashflow_symbol_date_period')
    )

def downgrade():
    op.drop_table('balance_sheet')
    op.drop_table('income_statement')
    op.drop_table('cash_flow') 