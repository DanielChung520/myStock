from datetime import datetime, timedelta
from typing import List, Dict
import requests

class AiTalkwolker:
    def __init__(self):
        self.data = {}  # 這裡可以存儲從Talkwalker獲取的數據
        self.access_token = "demo"  # Talkwalker的access_token

    def get_sentiment_and_frequency(self, query: str, period: str) -> Dict[str, Dict[str, float]]:
        """
        根據查詢詞和時間週期，獲取關注度和討論頻次。

        :param query: 查詢詞（汽車品牌、零件名稱或零件品牌名稱）
        :param period: 時間週期（'week', 'month', 'quarter'）
        :return: 包含正面評價、負面評價和討論頻次的字典
        """
        # 計算時間範圍
        end_date = datetime.now()
        if period == "week":
            start_date = end_date - timedelta(weeks=1)
        elif period == "month":
            start_date = end_date - timedelta(days=7)  # 調整為最近7天
        elif period == "quarter":
            start_date = end_date - timedelta(days=7)  # 調整為最近7天
        else:
            raise ValueError("無效的時間週期")

        # 構建API請求
        url = "https://api.talkwalker.com/api/v3/search"  # 請確認這個端點是否正確
        headers = {
            "Authorization": f"Bearer {self.access_token}"
        }
        params = {
            "q": query,
            "startDate": start_date.strftime("%Y-%m-%d"),
            "endDate": end_date.strftime("%Y-%m-%d"),
            "sentiment": "true",
            "volume": "true"
        }

        # 發送請求並獲取數據
        try:
            response = requests.get(url, headers=headers, params=params)
            response.raise_for_status()
            data = response.json()

            # 解析數據
            sentiment_data = {
                'positive': data.get('sentiment', {}).get('positive', 0),
                'negative': data.get('sentiment', {}).get('negative', 0),
                'frequency': data.get('volume', 0)
            }

            return sentiment_data
        except requests.exceptions.HTTPError as e:
            print(f"發生HTTP錯誤: {e}")
            return None
        except requests.exceptions.RequestException as e:
            print(f"發生請求錯誤: {e}")
            return None
        except KeyError as e:
            print(f"數據解析錯誤: {e}")
            return None

    def get_brand_sentiment(self, brands: List[str], period: str) -> Dict[str, Dict[str, float]]:
        """
        獲取多個汽車品牌的關注度和討論頻次。

        :param brands: 汽車品牌列表
        :param period: 時間週期（'week', 'month', 'quarter'）
        :return: 包含每個品牌的關注度和討論頻次的字典
        """
        result = {}
        for brand in brands:
            result[brand] = self.get_sentiment_and_frequency(brand, period)
        return result

    def get_part_sentiment(self, part_name: str, period: str) -> Dict[str, float]:
        """
        獲取特定零件名稱的關注度和討論頻次。

        :param part_name: 零件名稱
        :param period: 時間週期（'week', 'month', 'quarter'）
        :return: 包含正面評價、負面評價和討論頻次的字典
        """
        return self.get_sentiment_and_frequency(part_name, period)

    def get_part_brand_sentiment(self, part_brand: str, period: str) -> Dict[str, float]:
        """
        獲取特定零件品牌名稱的關注度和討論頻次。

        :param part_brand: 零件品牌名稱
        :param period: 時間週期（'week', 'month', 'quarter'）
        :return: 包含正面評價、負面評價和討論頻次的字典
        """
        return self.get_sentiment_and_frequency(part_brand, period)

if __name__ == "__main__":
    # 創建AiTalkwolker實例
    ai_talker = AiTalkwolker()

    # 測試獲取多個汽車品牌的關注度和討論頻次
    brands = ["Toyota", "Honda", "Ford"]
    period = "week"  # 調整為週期為週
    brand_sentiment = ai_talker.get_brand_sentiment(brands, period)
    if brand_sentiment:
        print("多個汽車品牌的關注度和討論頻次:")
        for brand, sentiment in brand_sentiment.items():
            print(f"{brand}: {sentiment}")
    else:
        print("無法獲取多個汽車品牌的關注度和討論頻次")

    # 測試獲取特定零件名稱的關注度和討論頻次
    part_name = "engine"
    part_sentiment = ai_talker.get_part_sentiment(part_name, period)
    if part_sentiment:
        print(f"\n零件 '{part_name}' 的關注度和討論頻次: {part_sentiment}")
    else:
        print(f"\n無法獲取零件 '{part_name}' 的關注度和討論頻次")

    # 測試獲取特定零件品牌名稱的關注度和討論頻次
    part_brand = "Bosch"
    part_brand_sentiment = ai_talker.get_part_brand_sentiment(part_brand, period)
    if part_brand_sentiment:
        print(f"\n零件品牌 '{part_brand}' 的關注度和討論頻次: {part_brand_sentiment}")
    else:
        print(f"\n無法獲取零件品牌 '{part_brand}' 的關注度和討論頻次") 