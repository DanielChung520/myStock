from typing import Dict, List, Optional, Any
from langchain.cache import (
    InMemoryCache,
    SQLiteCache,
    RedisCache
)
import redis
import sqlite3
import json
import hashlib
from datetime import datetime, timedelta

class CacheManager:
    def __init__(self):
        self.caches: Dict[str, Any] = {}
        self.cache_configs: Dict[str, Dict] = {}
        
    def create_memory_cache(
        self,
        cache_id: str,
        ttl: Optional[int] = None
    ) -> InMemoryCache:
        """創建內存緩存"""
        cache = InMemoryCache()
        self.caches[cache_id] = cache
        self.cache_configs[cache_id] = {
            "type": "memory",
            "ttl": ttl
        }
        return cache
    
    def create_sqlite_cache(
        self,
        cache_id: str,
        db_path: str,
        ttl: Optional[int] = None
    ) -> SQLiteCache:
        """創建 SQLite 緩存"""
        cache = SQLiteCache(database_path=db_path)
        self.caches[cache_id] = cache
        self.cache_configs[cache_id] = {
            "type": "sqlite",
            "db_path": db_path,
            "ttl": ttl
        }
        return cache
    
    def create_redis_cache(
        self,
        cache_id: str,
        redis_url: str,
        ttl: Optional[int] = None
    ) -> RedisCache:
        """創建 Redis 緩存"""
        cache = RedisCache(redis_url=redis_url)
        self.caches[cache_id] = cache
        self.cache_configs[cache_id] = {
            "type": "redis",
            "redis_url": redis_url,
            "ttl": ttl
        }
        return cache
    
    def get_cache(self, cache_id: str) -> Optional[Any]:
        """獲取緩存實例"""
        return self.caches.get(cache_id)
    
    def set_value(
        self,
        cache_id: str,
        key: str,
        value: Any,
        ttl: Optional[int] = None
    ):
        """設置緩存值"""
        if cache_id not in self.caches:
            raise ValueError(f"Cache {cache_id} not found")
            
        cache = self.caches[cache_id]
        cache_type = self.cache_configs[cache_id]["type"]
        
        if cache_type == "memory":
            cache[key] = value
        elif cache_type == "sqlite":
            with sqlite3.connect(self.cache_configs[cache_id]["db_path"]) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT OR REPLACE INTO cache (key, value, expires) VALUES (?, ?, ?)",
                    (key, json.dumps(value), datetime.now() + timedelta(seconds=ttl or 0))
                )
                conn.commit()
        elif cache_type == "redis":
            redis_client = redis.from_url(self.cache_configs[cache_id]["redis_url"])
            redis_client.setex(
                key,
                ttl or self.cache_configs[cache_id]["ttl"] or 0,
                json.dumps(value)
            )
    
    def get_value(
        self,
        cache_id: str,
        key: str
    ) -> Optional[Any]:
        """獲取緩存值"""
        if cache_id not in self.caches:
            raise ValueError(f"Cache {cache_id} not found")
            
        cache = self.caches[cache_id]
        cache_type = self.cache_configs[cache_id]["type"]
        
        if cache_type == "memory":
            return cache.get(key)
        elif cache_type == "sqlite":
            with sqlite3.connect(self.cache_configs[cache_id]["db_path"]) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT value FROM cache WHERE key = ? AND (expires IS NULL OR expires > ?)",
                    (key, datetime.now())
                )
                result = cursor.fetchone()
                return json.loads(result[0]) if result else None
        elif cache_type == "redis":
            redis_client = redis.from_url(self.cache_configs[cache_id]["redis_url"])
            value = redis_client.get(key)
            return json.loads(value) if value else None
    
    def delete_value(
        self,
        cache_id: str,
        key: str
    ):
        """刪除緩存值"""
        if cache_id not in self.caches:
            raise ValueError(f"Cache {cache_id} not found")
            
        cache = self.caches[cache_id]
        cache_type = self.cache_configs[cache_id]["type"]
        
        if cache_type == "memory":
            if key in cache:
                del cache[key]
        elif cache_type == "sqlite":
            with sqlite3.connect(self.cache_configs[cache_id]["db_path"]) as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM cache WHERE key = ?", (key,))
                conn.commit()
        elif cache_type == "redis":
            redis_client = redis.from_url(self.cache_configs[cache_id]["redis_url"])
            redis_client.delete(key)
    
    def clear_cache(self, cache_id: str):
        """清除緩存"""
        if cache_id not in self.caches:
            raise ValueError(f"Cache {cache_id} not found")
            
        cache = self.caches[cache_id]
        cache_type = self.cache_configs[cache_id]["type"]
        
        if cache_type == "memory":
            cache.clear()
        elif cache_type == "sqlite":
            with sqlite3.connect(self.cache_configs[cache_id]["db_path"]) as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM cache")
                conn.commit()
        elif cache_type == "redis":
            redis_client = redis.from_url(self.cache_configs[cache_id]["redis_url"])
            redis_client.flushdb()
    
    def generate_cache_key(
        self,
        *args,
        **kwargs
    ) -> str:
        """生成緩存鍵"""
        key_parts = [str(arg) for arg in args]
        key_parts.extend(f"{k}:{v}" for k, v in sorted(kwargs.items()))
        key_string = "|".join(key_parts)
        return hashlib.md5(key_string.encode()).hexdigest() 