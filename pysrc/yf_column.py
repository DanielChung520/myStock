import yfinance as yf

ticker = yf.Ticker("AAPL")
df = ticker.cashflow
print("行标签（财务科目）:")
print(df.index)
print("\n列标签（报告日期）:")
print(df.columns)
print("\n数据预览:")
print(df.head())