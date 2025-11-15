import yfinance as yf
def main():
    try:
        # 在應用上下文中運行測試
#       下载2317.TW的历史数据
        ticker = "2317.TW"
        data = yf.download(ticker)

# 显示下载的数据
        print(data)
    except Exception as e:
        print(f"測試失敗: {str(e)}") 

if __name__ == "__main__":
    main() 