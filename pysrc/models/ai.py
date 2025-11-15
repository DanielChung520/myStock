from sqlalchemy import Column, String, DateTime
from extensions import db

# 使用Flask-SQLAlchemy的db對象


class Article(db.Model):
    __tablename__ = 'articles'

    id = db.Column(db.String(50), primary_key=True)
    key_word = db.Column(db.String(45))
    type = db.Column(db.String(45))
    source = db.Column(db.String(500))
    title = db.Column(db.String(500))
    sentiment = db.Column(db.String(45))
    articles_time = db.Column(db.DateTime)
    crawl_time = db.Column(db.DateTime)

    def __init__(self, id, key_word, type, source, title, sentiment, articles_time, crawl_time):
        self.id = id
        self.key_word = key_word
        self.type = type
        self.source = source
        self.title = title
        self.sentiment = sentiment
        self.articles_time = articles_time
        self.crawl_time = crawl_time

    def __repr__(self):
        return f"<Article(id='{self.id}', key_word='{self.key_word}', type='{self.type}', source='{self.source}', title='{self.title}', sentiment='{self.sentiment}', articles_time='{self.articles_time}', crawl_time='{self.crawl_time}')>"

# 創建表
# 這個步驟現在由Flask-SQLAlchemy自動處理
# Base.metadata.create_all(db.engine)

# 創建會話
# 這個步驟現在由Flask-SQLAlchemy自動處理
# Session = sessionmaker(bind=db.engine)
# session = Session()
