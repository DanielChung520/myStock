from newsapi import NewsApiClient
import pandas as pd
from datetime import datetime, timedelta
from models.ai import Article
from extensions import db  # 引用extensions.py中的db對象
import uuid

api_key = '5c78eef1c97d4ba49d0dc74c972a2e14'

class AiNewsAPI:
    def __init__(self, api_key):
        self.newsapi = NewsApiClient(api_key=api_key)

    def get_sentiment_and_frequency(self, query: str, period: str, type: str) -> dict[str, dict[str, float]]:
        """
        根據查詢詞和時間週期，獲取關注度和討論頻次，並將資料記錄到MySQL表中。

        :param query: 查詢詞（汽車品牌、零件名稱或零件品牌名稱）
        :param period: 時間週期（'week', 'month', 'quarter'）
        :param type: 類型（'c' for car, 'p' for part, 'pb' for part_brand）
        :return: 包含正面評價、負面評價和討論頻次的字典
        """
        try:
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

            # 獲取新聞文章
            response = self.newsapi.get_everything(
                q=query,
                from_param=start_date.strftime("%Y-%m-%d"),
                to=end_date.strftime("%Y-%m-%d"),
                language='en',
                sort_by='relevancy',
                page_size=100
            )

            articles = []
            for article in response['articles']:
                articles.append([
                    article['publishedAt'],
                    article['title'],
                    article['source']['name'],
                    article['url']
                ])

            # 將新聞文章轉換為DataFrame
            df = pd.DataFrame(articles, columns=['articles_time', 'title', 'source', 'url'])

            # 情感分析
            positive_keywords = ['good', 'great', 'excellent', 'love', 'like']
            negative_keywords = ['bad', 'terrible', 'hate', 'dislike', 'poor']

            positive_count = df['title'].str.contains('|'.join(positive_keywords), case=False).sum()
            negative_count = df['title'].str.contains('|'.join(negative_keywords), case=False).sum()

            # 計算情感比例和頻次
            total_count = positive_count + negative_count
            positive_ratio = positive_count / total_count if total_count > 0 else 0
            negative_ratio = negative_count / total_count if total_count > 0 else 0
            frequency = len(df)

            # 保存到數據庫
            for _, row in df.iterrows():
                try:
                    article_id = str(uuid.uuid4())
                    sentiment = 'positive' if positive_ratio > negative_ratio else 'negative'
                    new_article = Article(
                        id=article_id,
                        key_word=query,
                        type=type,
                        source=row['url'],
                        title=row['title'],
                        sentiment=sentiment,
                        articles_time=datetime.strptime(row['articles_time'], "%Y-%m-%dT%H:%M:%SZ"),
                        crawl_time=datetime.now()
                    )
                    db.session.add(new_article)
                except Exception as e:
                    db.session.rollback()
                    raise Exception(f"保存文章失敗: {str(e)}")

            db.session.commit()

            return {
                'sentiment': {
                    'positive': positive_ratio,
                    'negative': negative_ratio
                },
                'frequency': frequency,
                'period': period,
                'query': query,
                'type': type,
                'articles_count': len(df)
            }

        except Exception as e:
            db.session.rollback()
            raise Exception(f"新聞分析失敗: {str(e)}")

    def get_brand_sentiment(self, brands: list[str], period: str) -> dict[str, dict[str, float]]:
        """
        獲取多個汽車品牌的關注度和討論頻次。

        :param brands: 汽車品牌列表
        :param period: 時間週期（'week', 'month', 'quarter'）
        :return: 包含每個品牌的關注度和討論頻次的字典
        """
        result = {}
        for brand in brands:
            result[brand] = self.get_sentiment_and_frequency(brand, period, 'c')
        return result

    def get_part_sentiment(self, part_name: str, period: str) -> dict[str, float]:
        """
        獲取特定零件名稱的關注度和討論頻次。

        :param part_name: 零件名稱
        :param period: 時間週期（'week', 'month', 'quarter'）
        :return: 包含正面評價、負面評價和討論頻次的字典
        """
        return self.get_sentiment_and_frequency(part_name, period, 'p')

    def get_part_brand_sentiment(self, part_brand: str, period: str) -> dict[str, float]:
        """
        獲取特定零件品牌名稱的關注度和討論頻次。

        :param part_brand: 零件品牌名稱
        :param period: 時間週期（'week', 'month', 'quarter'）
        :return: 包含正面評價、負面評價和討論頻次的字典
        """
        return self.get_sentiment_and_frequency(part_brand, period, 'pb')

if __name__ == "__main__":
    try:
        # 創建Flask應用程序
        app = create_app()
        print("Flask application created successfully")

        # 使用應用程序上下文
        with app.app_context():
            try:
                print("Entering application context")
                
                # 測試數據庫連接
                try:
                    db.session.query(db.text("1")).first()
                    print("Database connection test successful")
                except Exception as e:
                    print(f"Database connection test failed: {e}")
                    raise

                # 創建AiNewsAPI實例
                ai_news_api = AiNewsAPI(api_key)
                print("AiNewsAPI instance created")

                # 檢查現有文章數量
                existing_articles = Article.query.count()
                print(f"Current articles in database: {existing_articles}")

                # 測試獲取特定零件品牌名稱的關注度和討論頻次
                part_brand = "Bosch"
                period = "week"
                print(f"Starting to fetch news for {part_brand}")
                part_brand_sentiment = ai_news_api.get_part_brand_sentiment(part_brand, period)
                print(f"\n零件品牌 '{part_brand}' 的關注度和討論頻次: {part_brand_sentiment}")

                # 再次檢查文章數量
                new_articles = Article.query.count()
                print(f"Articles in database after operation: {new_articles}")
                print(f"Added {new_articles - existing_articles} new articles")

                # 顯示最新添加的5條記錄
                latest_articles = Article.query.order_by(Article.crawl_time.desc()).limit(5).all()
                print("\nLatest 5 articles:")
                for article in latest_articles:
                    print(f"ID: {article.id}")
                    print(f"Title: {article.title}")
                    print(f"Type: {article.type}")
                    print("---")

            except Exception as e:
                print(f"Error in application context: {e}")
                db.session.rollback()
                raise
    except Exception as e:
        print(f"Error creating application: {e}")
        raise

