from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
import redis.asyncio as redis

from app.core.database import get_db
from app.core.redis import get_redis
from app.modules.user.model import User
from app.modules.user.schema import (
    UserCreate,
    UserResponse,
    UserUpdate,
    UserListResponse,
    ApiResponse,
    success,
    created,
)
from app.modules.user.service import UserService

router = APIRouter(prefix="/users", tags=["users"])


@router.get("", response_model=ApiResponse[UserListResponse])
async def get_users(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    cache: redis.Redis = Depends(get_redis)
):
    """获取用户列表"""
    # 尝试从缓存获取
    cache_key = f"users:list:{skip}:{limit}"
    # 这里简化处理，实际可以使用缓存的值

    users, total = await UserService.get_list(db, skip, limit)

    user_responses = [UserResponse.model_validate(user) for user in users]
    return success(
        data=UserListResponse(items=user_responses, total=total),
        message="获取用户列表成功"
    )


@router.get("/{user_id}", response_model=ApiResponse[UserResponse])
async def get_user(
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取单个用户"""
    user = await UserService.get_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return success(data=UserResponse.model_validate(user), message="获取用户成功")


@router.post("", response_model=ApiResponse[UserResponse], status_code=status.HTTP_201_CREATED)
async def create_user(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建用户"""
    # 检查用户名是否存在
    existing_user = await UserService.get_by_username(db, user_data.username)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )

    user = await UserService.create(db, user_data)
    return created(data=UserResponse.model_validate(user), message="创建用户成功")


@router.patch("/{user_id}", response_model=ApiResponse[UserResponse])
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    db: AsyncSession = Depends(get_db)
):
    """更新用户"""
    user = await UserService.get_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    user = await UserService.update(db, user, user_data)
    return success(data=UserResponse.model_validate(user), message="更新用户成功")


@router.delete("/{user_id}", response_model=ApiResponse[None])
async def delete_user(
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """删除用户"""
    user = await UserService.get_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    await UserService.delete(db, user)
    return success(message="删除用户成功")