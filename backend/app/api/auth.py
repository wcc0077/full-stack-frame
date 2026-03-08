from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import timedelta

from app.core.database import get_db
from app.models.user import User
from app.schemas.auth import (
    SendCodeRequest,
    SendCodeResponse,
    PhoneLoginRequest,
    LoginResponse,
    TokenResponse,
)
from app.schemas.user import ApiResponse, success, created
from app.services.sms_service import verification_service
from app.services.auth_service import create_access_token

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
    result = await db.execute(select(User).where(User.phone == request.phone))
    user = result.scalar_one_or_none()

    # 如果用户不存在，自动注册
    if not user:
        user = User(
            phone=request.phone,
            username=f"用户{request.phone[-4:]}",  # 默认用户名
            is_active=True,
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)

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
async def logout():
    """
    退出登录

    客户端清除本地存储的 Token 即可
    """
    return success(message="退出成功")