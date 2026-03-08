import redis.asyncio as redis
from typing import Optional
from app.core.config import settings


class RedisClient:
    """Redis 异步客户端管理"""

    _client: Optional[redis.Redis] = None

    @classmethod
    async def get_client(cls) -> redis.Redis:
        """获取 Redis 客户端"""
        if cls._client is None:
            cls._client = redis.from_url(
                settings.REDIS_URL,
                encoding="utf-8",
                decode_responses=True,
            )
        return cls._client

    @classmethod
    async def close(cls):
        """关闭 Redis 连接"""
        if cls._client:
            await cls._client.close()
            cls._client = None


async def get_redis() -> redis.Redis:
    """获取 Redis 客户端的依赖"""
    return await RedisClient.get_client()


# Redis 操作工具类
class RedisUtil:
    """Redis 常用操作封装"""

    def __init__(self, redis_client: redis.Redis):
        self.client = redis_client

    async def set(self, key: str, value: str, expire: int = None) -> bool:
        """设置键值"""
        return await self.client.set(key, value, ex=expire)

    async def get(self, key: str) -> Optional[str]:
        """获取键值"""
        return await self.client.get(key)

    async def delete(self, key: str) -> int:
        """删除键"""
        return await self.client.delete(key)

    async def exists(self, key: str) -> bool:
        """检查键是否存在"""
        return await self.client.exists(key)

    async def set_json(self, key: str, value: dict, expire: int = None) -> bool:
        """设置 JSON 值"""
        import json
        return await self.client.set(key, json.dumps(value), ex=expire)

    async def get_json(self, key: str) -> Optional[dict]:
        """获取 JSON 值"""
        import json
        value = await self.client.get(key)
        if value:
            return json.loads(value)
        return None