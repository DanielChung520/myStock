from datetime import datetime, timedelta
from typing import List, Dict
import snscrape.modules.twitter as sntwitter
import pandas as pd

class AiSnscrape:
    def __init__(self):
        self.data = {}  # 這裡可以存儲從snscrape獲取的數據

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
            start_date = end_date - timedelta(days=30)
        elif period == "quarter":
            start_date = end_date - timedelta(days=90)
        else:
            raise ValueError("無效的時間週期")

        # 構建查詢
        query_string = f'{query} since:{start_date.strftime("%Y-%m-%d")} until:{end_date.strftime("%Y-%m-%d")}'

        # 獲取推文
        tweets = []
        for tweet in sntwitter.TwitterSearchScraper(query_string).get_items():
            tweets.append([tweet.date, tweet.content, tweet.user.username, tweet.likeCount, tweet.retweetCount])

        # 將推文轉換為DataFrame
        df = pd.DataFrame(tweets, columns=['date', 'content', 'username', 'like_count', 'retweet_count'])

        # 計算討論頻次
        frequency = len(df)

        # 簡單的情感分析（這裡使用一個簡單的規則，實際應用中可能需要更複雜的情感分析工具）
        positive_keywords = ['good', 'great', 'excellent', 'love', 'like']
        negative_keywords = ['bad', 'terrible', 'hate', 'dislike', 'poor']

        positive_count = df['content'].str.contains('|'.join(positive_keywords), case=False).sum()
        negative_count = df['content'].str.contains('|'.join(negative_keywords), case=False).sum()

        # 計算情感比例
        total_count = positive_count + negative_count
        positive_ratio = positive_count / total_count if total_count > 0 else 0
        negative_ratio = negative_count / total_count if total_count > 0 else 0

        sentiment_data = {
            'positive': positive_ratio,
            'negative': negative_ratio,
            'frequency': frequency
        }

        return sentiment_data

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
    # 創建AiSnscrape實例
    ai_snscrape = AiSnscrape()

    # 測試獲取多個汽車品牌的關注度和討論頻次
    brands = ["Toyota", "Honda", "Ford"]
    period = "week"
    brand_sentiment = ai_snscrape.get_brand_sentiment(brands, period)
    print("多個汽車品牌的關注度和討論頻次:")
    for brand, sentiment in brand_sentiment.items():
        print(f"{brand}: {sentiment}")

    # 測試獲取特定零件名稱的關注度和討論頻次
    part_name = "engine"
    part_sentiment = ai_snscrape.get_part_sentiment(part_name, period)
    print(f"\n零件 '{part_name}' 的關注度和討論頻次: {part_sentiment}")

    # 測試獲取特定零件品牌名稱的關注度和討論頻次
    part_brand = "Bosch"
    part_brand_sentiment = ai_snscrape.get_part_brand_sentiment(part_brand, period)
    print(f"\n零件品牌 '{part_brand}' 的關注度和討論頻次: {part_brand_sentiment}")
