import yfinance as yf
import datetime

# 获取股票信息
def get_stock_info(ticker, start_date):
    end_date = datetime.date.today()
    start_date = end_date - datetime.timedelta(days=100)

    # 抓取资料
    stock_data = yf.download(ticker, start=start_date, end=end_date)
    # Print 到屏幕
    print(stock_data)

    # 暂存资料集
    # stock_data.to_csv(f"{ticker}.csv")

# # 询问输入：股票代号和起始日期
# ticker = input("请输入股票代号：")
# start_date = input("请输入起始日期（格式：yyyymmdd）：")
#
# # 调用函数
# get_stock_info(ticker, start_date)
