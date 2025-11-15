import xgboost as xgb
import pandas as pd
import numpy as np
from datetime import datetime
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import joblib
import os
import logging
from sqlalchemy import create_engine, Column, Integer, String, Date, Float, ForeignKey
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.ext.declarative import declarative_base

# 导入配置类
from config import Config

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

Base = declarative_base()

class SalesOrder(Base):
    __tablename__ = 'sales_order'

    order_id = Column(Integer, primary_key=True)
    order_date = Column(Date, nullable=False)
    total_amount = Column(Float, nullable=False)
    customer_type = Column(String, nullable=False)
    industry_type = Column(String, nullable=False)
    dept_id = Column(Integer, ForeignKey('departments.dept_id'), nullable=False)
    payment_method = Column(String, nullable=False)
    discount_rate = Column(Float, nullable=True)

MODEL_DIR = "models/sales_predict"
os.makedirs(MODEL_DIR, exist_ok=True)

class SalesPredictor:
    def __init__(self, db_session):
        # 确保传入的是有效的数据库会话
        self.db = db_session
        # 验证数据库连接
        self._verify_db_connection()
        self.model = None
        self.features = []
        self.target = 'total_amount'
        self.model_version = None

    def _verify_db_connection(self):
        """验证数据库连接有效性"""
        try:
            # 使用 SalesOrder 模型验证
            orders = self.db.query(SalesOrder).limit(1).all()
            logger.info("数据库连接验证成功")
        except Exception as e:
            logger.error(f"数据库连接失败: {str(e)}")
            raise RuntimeError("无法建立数据库连接") from e

    def _fetch_data(self, params):
        """修正数据获取方法"""
        try:
            # 转换日期字符串为 datetime 对象
            start_date = datetime.strptime(params['start_date'], '%Y-%m-%d')
            end_date = datetime.strptime(params['end_date'], '%Y-%m-%d')

            # 构建查询
            query = self.db.query(SalesOrder).filter(
                SalesOrder.order_date >= start_date,
                SalesOrder.order_date <= end_date
            )
            # if params.get('dept_id'):
            #     query = query.filter(SalesOrder.dept_id == params['dept_id'])

            # 获取查询结果
            orders = query.all()

            # 将 SQLAlchemy 对象转换为字典列表
            data = []
            for order in orders:
                order_dict = {
                    'order_id': order.order_id,
                    'order_date': order.order_date,
                    'total_amount': float(order.total_amount),
                    'customer_type': order.customer_type,
                    'industry_type': order.industry_type,
                    'dept_id': order.dept_id,
                    'payment_method': order.payment_method,
                    'discount_rate': float(order.discount_rate) if order.discount_rate else 0
                }
                data.append(order_dict)

            # 创建 DataFrame
            df = pd.DataFrame(data)
            logger.info(f"获取到的数据列: {df.columns.tolist()}")
            logger.info(f"数据样本: \n{df.head()}")

            return df

        except Exception as e:
            logger.error(f"数据查询失败: {str(e)}")
            raise RuntimeError(f"无法获取数据: {str(e)}")

    def _preprocess_data(self, df, is_prediction=False):
        """数据预处理"""
        try:
            # 1. 时间特征处理
            df['order_date'] = pd.to_datetime(df['order_date'])
            df['order_year'] = df['order_date'].dt.year
            df['order_month'] = df['order_date'].dt.month
            df['order_week'] = df['order_date'].dt.isocalendar().week
            df['is_month_end'] = df['order_date'].dt.is_month_end.astype(int)
            df['is_month_start'] = df['order_date'].dt.is_month_start.astype(int)

            # 2. 季节特征（1-4季度）
            df['season'] = df['order_month'].apply(lambda x: (x-1)//3 + 1)

            # 3. 类别特征编码
            # 部门编码
            if 'dept_id' in df.columns:
                dept_mapping = {dept: idx for idx, dept in enumerate(df['dept_id'].unique())}
                df['dept_code'] = df['dept_id'].map(dept_mapping)

            # 客户类型编码
            if 'customer_type' in df.columns:
                df['customer_type'] = df['customer_type'].astype('category').cat.codes

            # 行业类型编码
            if 'industry_type' in df.columns:
                industry_mapping = {ind: idx for idx, ind in enumerate(df['industry_type'].unique())}
                df['industry_code'] = df['industry_type'].map(industry_mapping)

            # 4. 数值特征
            numeric_features = [
                'total_amount',  # 目标变量
                'order_year',
                'order_month',
                'order_week',
                'season',
                'is_month_end',
                'is_month_start',
                'dept_code',
                'customer_type',
                'industry_code',
                'discount_rate'
            ]

            # 5. 确保所有特征都是数值类型
            for feature in numeric_features:
                if feature in df.columns:
                    df[feature] = pd.to_numeric(df[feature], errors='coerce')

            # 6. 选择最终使用的特征
            self.features = [f for f in numeric_features if f != self.target and f in df.columns]

            # 7. 移除不需要的列
            df = df[self.features + [self.target]]

            logger.info(f"预处理后的特征: {self.features}")
            logger.info(f"特征数据类型: \n{df[self.features].dtypes}")

            return df.dropna()

        except Exception as e:
            logger.error(f"数据预处理失败: {str(e)}")
            raise RuntimeError(f"数据预处理失败: {str(e)}")

    def train(self, start_date, end_date, dept_id=None, test_size=0.2, n_estimators=100, max_depth=5, learning_rate=0.1):
        """修正后的训练方法"""
        params = {
            'start_date': start_date,
            'end_date': end_date,
            'dept_id': dept_id
        }
        # 获取数据
        df = self._fetch_data(params)

        # 数据预处理
        df = self._preprocess_data(df)

        # 划分数据集
        X_train, X_test, y_train, y_test = train_test_split(
            df[self.features], df[self.target],
            test_size=test_size,
            random_state=42
        )

        # 初始化模型
        self.model = xgb.XGBRegressor(
            n_estimators=n_estimators,
            max_depth=max_depth,
            learning_rate=learning_rate
        )

        # 训练
        self.model.fit(X_train, y_train)

        # 评估
        metrics = self._evaluate(X_test, y_test)

        # 保存模型
        version = datetime.now().strftime("%Y%m%d%H%M%S")
        self._save_model(version, metrics, params)

        return {
            "status": "success",
            "model_version": version,
            "metrics": metrics,
            "feature_importance": self._get_feature_importance()
        }

    def _evaluate(self, X_test, y_test):
        """模型评估"""
        preds = self.model.predict(X_test)
        return {
            "mse": mean_squared_error(y_test, preds),
            "mae": mean_absolute_error(y_test, preds),
            "r2": r2_score(y_test, preds),
            "explained_variance": np.var(preds) / np.var(y_test)
        }

    def _get_feature_importance(self):
        """获取特征重要性"""
        return dict(zip(self.features, self.model.feature_importances_))

    def _save_model(self, version, metrics, params):
        """保存模型和元数据"""
        # 保存模型
        model_path = f"{MODEL_DIR}/xgboost_{version}.model"
        joblib.dump(self.model, model_path)

        # 保存元数据
        meta = {
            "version": version,
            "train_date": datetime.now().isoformat(),
            "metrics": metrics,
            "params": params,
            "features": self.features
        }
        pd.DataFrame([meta]).to_csv(f"{MODEL_DIR}/meta_{version}.csv", index=False)

    @classmethod
    def load_model(cls, version):
        """加载指定版本模型"""
        model_path = f"{MODEL_DIR}/xgboost_{version}.model"
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"模型版本 {version} 不存在")
        return joblib.load(model_path)

    def predict(self, input_data):
        """使用训练好的模型进行预测"""
        if not self.model:
            raise ValueError("需要先加载模型")
        # 转换输入数据为模型需要的格式
        df = pd.DataFrame([input_data])
        df = self._preprocess_data(df, is_prediction=True)
        return self.model.predict(df[self.features])[0]

    @classmethod
    def get_model_metadata(cls, version):
        """获取模型元数据"""
        meta_path = f"{MODEL_DIR}/meta_{version}.csv"
        if not os.path.exists(meta_path):
            raise FileNotFoundError(f"元数据文件 {version} 不存在")
        return pd.read_csv(meta_path).iloc[0].to_dict()

# 添加执行入口
if __name__ == "__main__":
    # 使用配置中的数据库连接字符串创建数据库引擎
    engine = create_engine(Config.SQLALCHEMY_DATABASE_URI)

    # 创建数据库会话
    Session = sessionmaker(bind=engine)
    db_session = Session()

    # 创建 SalesPredictor 实例
    predictor = SalesPredictor(db_session)

    # 训练模型
    try:
        result = predictor.train(start_date='2023-01-01', end_date='2023-12-31', dept_id=1)
        print(result)
    except Exception as e:
        logger.error(f"训练模型失败: {str(e)}")

    # 关闭数据库会话
    db_session.close()
