import eventlet
eventlet.monkey_patch()

from finrl.featureNormalStateDesign import FeatureNormalStateDesign
import logging

# 配置日誌
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

if __name__ == "__main__":
    # 初始化類
    portfolio_path = "data/portfolio.json"
    days = 365  # 抓取過去 365 天的數據
    processor = FeatureNormalStateDesign(portfolio_path, days)
    
    # 執行處理流程
    processed_data = processor.process()
    if not processed_data.empty:
        print("處理後的數據:")
        print(processed_data.head())

try:
    app = create_app()
    if __name__ == '__main__':
        app.run(host='0.0.0.0', port=5000)
except Exception as e:
    logger.error(f"應用程序運行錯誤: {str(e)}")
finally:
    logger.info("應用程序已正常關閉")