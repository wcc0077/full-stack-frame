from fastapi import APIRouter, Depends
import redis.asyncio as redis

from app.core.redis import get_redis
from app.modules.user.schema import success, ApiResponse
from pydantic import BaseModel
from typing import Optional


class HealthData(BaseModel):
    """健康检查数据"""
    status: str = "ok"
    redis: Optional[str] = None


router = APIRouter(tags=["health"])


@router.get("/health", response_model=ApiResponse[HealthData])
async def health_check():
    """健康检查"""
    return success(data=HealthData(status="ok"), message="Service is healthy")


@router.get("/health/redis", response_model=ApiResponse[HealthData])
async def redis_health(cache: redis.Redis = Depends(get_redis)):
    """Redis 连接检查"""
    try:
        await cache.ping()
        return success(data=HealthData(status="ok", redis="connected"), message="Redis connected")
    except Exception as e:
        return success(data=HealthData(status="error", redis=str(e)), message="Redis connection failed")