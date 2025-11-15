"""
本地語義分析器
基於規則和關鍵詞的本地語義分析，避免API調用
"""

import json
import logging
import time
import re
from typing import Dict, List, Any, Optional
from pathlib import Path

# 導入過濾管理器 - 更新路徑
from .filter_manager import FilterManager

# 導入日誌系統 - 更新路徑
from ..logs.semantic_logger import (
    get_semantic_logger, 
    log_semantic_analysis, 
    log_performance
)

logger = logging.getLogger(__name__)

class LocalSemanticAnalyzer:
    """本地語義分析器"""
    
    def __init__(self):
        """初始化分析器"""
        # 初始化結巴分詞
        jieba.initialize()
        
        # 情感詞典
        self.positive_words = {
            '好', '棒', '讚', '優秀', '厲害', 'great', 'good', 'excellent', 'amazing',
            '完美', '理想', '滿意', '喜歡', '愛', '開心', '快樂', '高興', '興奮',
            '成功', '勝利', '贏', '強', '快', '高效', '智能', '聰明', '智慧',
            '創新', '突破', '進步', '提升', '改善', '優化', '解決', '完成'
        }
        
        self.negative_words = {
            '壞', '糟', '差', '爛', 'bad', 'terrible', 'awful', 'horrible',
            '失敗', '錯誤', '問題', '困難', '麻煩', '痛苦', '悲傷', '難過',
            '慢', '低效', '愚蠢', '笨', '無聊', '煩', '討厭', '恨', '討厭',
            '崩潰', '當機', '錯誤', 'bug', '故障', '問題', '困難', '挑戰'
        }
        
        # 主題關鍵詞映射
        self.topic_keywords = {
            '投資理財': ['股票', '投資', '基金', '理財', '證券', '期貨', '外匯', '債券', 'ETF', 'portfolio'],
            '技術開發': ['技術', '程式', '代碼', '開發', '編程', '軟體', '系統', '架構', '設計', '實現'],
            '人工智能': ['ai', '人工智能', '機器學習', 'ml', '深度學習', '神經網絡', '算法', '模型'],
            '數據分析': ['數據', '分析', '統計', '報表', '圖表', '可視化', 'dashboard', 'metrics'],
            '前端開發': ['前端', 'frontend', 'react', 'vue', 'angular', 'javascript', 'html', 'css', 'ui', 'ux'],
            '後端開發': ['後端', 'backend', 'server', 'api', '數據庫', 'database', '服務器', '架構'],
            '移動開發': ['手機', 'app', 'ios', 'android', '移動', 'mobile', '應用'],
            '雲計算': ['雲', 'cloud', 'aws', 'azure', 'gcp', '服務器', '部署', '運維'],
            '區塊鏈': ['區塊鏈', 'blockchain', '比特幣', '以太坊', '智能合約', '加密', 'crypto'],
            '網絡安全': ['安全', 'security', '加密', '防火牆', '漏洞', '攻擊', '防護'],
            '數據庫': ['數據庫', 'database', 'sql', 'mysql', 'postgresql', 'mongodb', 'redis'],
            'API開發': ['api', '接口', '服務', 'rest', 'graphql', '微服務', 'webservice'],
            '測試': ['測試', 'test', 'testing', 'unit', 'integration', 'qa', '質量'],
            '部署運維': ['部署', 'deploy', 'production', '運維', 'devops', 'ci/cd', '監控'],
            '項目管理': ['項目', 'project', '管理', 'pm', '敏捷', 'scrum', 'kanban', '任務'],
            '文檔寫作': ['文檔', 'document', '寫作', '說明', '手冊', '指南', '教程'],
            '會議溝通': ['會議', 'meeting', '溝通', '討論', '協作', '團隊', '合作'],
            '學習教育': ['學習', 'study', '教育', '培訓', '課程', '知識', '技能'],
            '健康醫療': ['健康', 'health', '醫療', 'medicine', '醫生', '醫院', '治療'],
            '娛樂休閒': ['娛樂', 'entertainment', '遊戲', '電影', '音樂', '休閒', '放鬆']
        }
        
        # 意圖識別模式
        self.intent_patterns = {
            'question': [
                r'[?？]',  # 問號
                r'(什麼|如何|為什麼|怎麼|怎樣|哪個|哪裡|何時|誰|多少|幾個)',  # 疑問詞
                r'(請告訴|請解釋|請說明|請介紹|請推薦)',  # 請求說明
                r'(是嗎|對嗎|可以嗎|行嗎|好嗎)',  # 確認性問題
            ],
            'request': [
                r'(請|幫|麻煩|協助|幫忙|拜託)',  # 請求詞
                r'(需要|想要|希望|要求|請求)',  # 需求表達
                r'(請做|請幫|請處理|請解決|請完成)',  # 具體請求
            ],
            'gratitude': [
                r'(謝謝|感謝|thx|thanks|thank you)',  # 感謝詞
                r'(感激|感恩|多謝|謝了)',  # 其他感謝表達
            ],
            'complaint': [
                r'(問題|錯誤|bug|故障|當機|崩潰|失敗)',  # 問題報告
                r'(不好|不行|不能用|不能用|有問題)',  # 負面反饋
                r'(太慢|太差|太爛|太糟)',  # 抱怨
            ],
            'suggestion': [
                r'(建議|提議|想法|意見|推薦)',  # 建議詞
                r'(可以|應該|最好|建議|推薦)',  # 建議表達
            ]
        }
        
        # 實體識別詞典
        self.entity_patterns = {
            'company': [
                r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+(?:Inc|Corp|Ltd|LLC|Company|Corporation))',
                r'([A-Z]{2,}(?:\s+[A-Z]{2,})*)',  # 大寫縮寫
            ],
            'product': [
                r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+(?:Pro|Plus|Max|Ultra|Elite))',
                r'([A-Z][a-z]+\s+\d+[A-Z]*)',  # 產品型號
            ],
            'technology': [
                'Python', 'JavaScript', 'Java', 'C++', 'C#', 'Go', 'Rust', 'Swift',
                'React', 'Vue', 'Angular', 'Node.js', 'Django', 'Flask', 'Spring',
                'MySQL', 'PostgreSQL', 'MongoDB', 'Redis', 'Elasticsearch',
                'Docker', 'Kubernetes', 'AWS', 'Azure', 'GCP', 'Git', 'GitHub'
            ],
            'framework': [
                'LangChain', 'OpenAI', 'Claude', 'GPT', 'BERT', 'Transformer',
                'TensorFlow', 'PyTorch', 'Scikit-learn', 'Pandas', 'NumPy',
                'FastAPI', 'Express', 'Laravel', 'Ruby on Rails'
            ]
        }
    
    def analyze_sentiment(self, text: str) -> Tuple[str, float]:
        """分析情感傾向"""
        text_lower = text.lower()
        words = jieba.lcut(text_lower)
        
        positive_count = sum(1 for word in words if word in self.positive_words)
        negative_count = sum(1 for word in words if word in self.negative_words)
        
        total_sentiment_words = positive_count + negative_count
        
        if total_sentiment_words == 0:
            return "neutral", 0.0
        
        sentiment_score = (positive_count - negative_count) / total_sentiment_words
        
        if sentiment_score > 0.3:
            return "positive", sentiment_score
        elif sentiment_score < -0.3:
            return "negative", sentiment_score
        else:
            return "neutral", sentiment_score
    
    def extract_topics(self, text: str) -> List[str]:
        """提取主題"""
        text_lower = text.lower()
        topics = []
        
        for topic, keywords in self.topic_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                topics.append(topic)
        
        # 使用結巴分詞提取關鍵詞作為額外主題
        keywords = jieba.analyse.extract_tags(text, topK=5, withWeight=False)
        for keyword in keywords:
            if len(keyword) > 1 and keyword not in topics:  # 避免單字符和重複
                topics.append(keyword)
        
        return topics[:5]  # 限制主題數量
    
    def detect_intent(self, text: str) -> str:
        """檢測意圖"""
        text_lower = text.lower()
        
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    return intent
        
        return "statement"  # 默認為陳述
    
    def extract_entities(self, text: str) -> List[str]:
        """提取實體"""
        entities = []
        text_lower = text.lower()
        
        # 檢查技術詞彙
        for tech in self.entity_patterns['technology']:
            if tech.lower() in text_lower:
                entities.append(tech)
        
        # 檢查框架
        for framework in self.entity_patterns['framework']:
            if framework.lower() in text_lower:
                entities.append(framework)
        
        # 使用正則表達式匹配公司和產品
        for entity_type, patterns in self.entity_patterns.items():
            if entity_type in ['company', 'product']:
                for pattern in patterns:
                    matches = re.findall(pattern, text, re.IGNORECASE)
                    entities.extend(matches)
        
        return list(set(entities))  # 去重
    
    def generate_summary(self, text: str, max_length: int = 50) -> str:
        """生成摘要"""
        if len(text) <= max_length:
            return text
        
        # 使用結巴分詞提取關鍵詞
        keywords = jieba.analyse.extract_tags(text, topK=3, withWeight=False)
        
        # 找到包含關鍵詞的句子片段
        sentences = re.split(r'[。！？.!?]', text)
        summary_parts = []
        
        for sentence in sentences:
            if any(keyword in sentence for keyword in keywords):
                summary_parts.append(sentence.strip())
                if len(''.join(summary_parts)) >= max_length:
                    break
        
        if summary_parts:
            summary = ''.join(summary_parts)
            if len(summary) > max_length:
                summary = summary[:max_length] + "..."
            return summary
        
        # 如果沒有找到合適的句子，直接截取
        return text[:max_length] + "..."
    
    def extract_tags(self, text: str, topics: List[str], entities: List[str], intent: str, sentiment: str) -> List[str]:
        """生成標籤"""
        tags = []
        
        # 添加主題標籤
        tags.extend(topics)
        
        # 添加實體標籤
        tags.extend(entities)
        
        # 添加意圖標籤
        tags.append(intent)
        
        # 添加情感標籤
        tags.append(sentiment)
        
        # 使用結巴分詞提取額外標籤
        keywords = jieba.analyse.extract_tags(text, topK=3, withWeight=False)
        for keyword in keywords:
            if len(keyword) > 1 and keyword not in tags:
                tags.append(keyword)
        
        return tags[:10]  # 限制標籤數量
    
    def analyze(self, content: str, role: str = "user") -> Dict[str, Any]:
        """執行完整的語義分析"""
        try:
            if not content or not content.strip():
                return {
                    "sentiment": "neutral",
                    "topics": [],
                    "entities": [],
                    "intent": "statement",
                    "tags": [],
                    "summary": "",
                    "cached": False,
                    "method": "local"
                }
            
            # 執行各項分析
            sentiment, sentiment_score = self.analyze_sentiment(content)
            topics = self.extract_topics(content)
            intent = self.detect_intent(content)
            entities = self.extract_entities(content)
            summary = self.generate_summary(content)
            tags = self.extract_tags(content, topics, entities, intent, sentiment)
            
            # 根據角色添加標籤
            if role == "user":
                tags.append("用戶輸入")
            else:
                tags.append("AI回應")
            
            result = {
                "sentiment": sentiment,
                "sentiment_score": sentiment_score,
                "topics": topics,
                "entities": entities,
                "intent": intent,
                "tags": tags,
                "summary": summary,
                "cached": False,
                "method": "local"
            }
            
            logger.info(f"本地語義分析完成: {role} - 情感: {sentiment}, 主題: {topics[:3]}")
            return result
            
        except Exception as e:
            logger.error(f"本地語義分析失敗: {str(e)}")
            return {
                "sentiment": "neutral",
                "topics": [],
                "entities": [],
                "intent": "statement",
                "tags": ["分析失敗"],
                "summary": content[:50] + "..." if len(content) > 50 else content,
                "cached": False,
                "method": "local",
                "error": str(e)
            } 