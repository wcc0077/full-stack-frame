from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import timedelta
from typing import Optional
import redis.asyncio as redis

from app.core.database import get_db
from app.core.redis import get_redis
from app.modules.user.model import User
from app.modules.user.service import UserService
from app.modules.user.schema import ApiResponse, success
from app.modules.auth.schema import (
    SendCodeRequest,
    SendCodeResponse,
    PhoneLoginRequest,
    LoginResponse,
    TokenResponse,
)
from app.modules.auth.service import (
    create_access_token,
    verify_token,
    verification_service,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/send-code", response_model=ApiResponse[SendCodeResponse])
async def send_verification_code(request: SendCodeRequest):
    """
    发送短信验证码

    - 验证码有效期 5 分钟
    - 发送冷却时间 60 秒
    - 开发环境下会在响应中返回验证码（生产环境不返回）
    """
    result = await verification_service.send_code(request.phone)

    if result["success"]:
        return success(
            data=SendCodeResponse(
                success=True,
                message=result["message"],
                code=result.get("code")
            ),
            message=result["message"]
        )
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result["message"]
        )


@router.post("/login/phone", response_model=ApiResponse[LoginResponse])
async def login_with_phone(
    request: PhoneLoginRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    手机号验证码登录/注册

    - 如果手机号已注册，直接登录
    - 如果手机号未注册，自动创建账号并登录
    """
    # 验证验证码
    is_valid = await verification_service.verify_code(request.phone, request.code)
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="验证码错误或已过期"
        )

    # 查找用户
    user = await UserService.get_by_phone(db, request.phone)

    # 如果用户不存在，自动注册
    if not user:
        user = await UserService.create_from_phone(db, request.phone)

    # 检查用户状态
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="账号已被禁用"
        )

    # 生成 Token
    access_token = create_access_token(
        data={"sub": user.id, "phone": user.phone},
        expires_delta=timedelta(hours=24)
    )

    return success(
        data=LoginResponse(
            token=TokenResponse(
                access_token=access_token,
                token_type="bearer",
                expires_in=86400
            ),
            user_id=user.id,
            phone=user.phone,
            username=user.username
        ),
        message="登录成功"
    )


@router.post("/logout", response_model=ApiResponse[None])
async def logout(
    authorization: Optional[str] = Header(None),
    cache: redis.Redis = Depends(get_redis)
):
    """
    退出登录

    将 Token 加入黑名单，使其失效
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="未提供认证信息"
        )

    token = authorization.replace("Bearer ", "")

    # 验证 Token
    token_data = verify_token(token)
    if not token_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token 无效"
        )

    # 将 Token 加入黑名单（存储到 Redis，过期时间与 Token 一致）
    blacklist_key = f"token:blacklist:{token}"
    await cache.setex(blacklist_key, 86400, "1")  # 24小时过期

    return success(message="退出成功")