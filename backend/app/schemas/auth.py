from pydantic import BaseModel, Field
from typing import Optional


class SendCodeRequest(BaseModel):
    """发送验证码请求"""
    phone: str = Field(..., pattern=r"^1[3-9]\d{9}$", description="手机号码")


class SendCodeResponse(BaseModel):
    """发送验证码响应"""
    success: bool
    message: str
    code: Optional[str] = None  # 仅开发环境返回


class PhoneLoginRequest(BaseModel):
    """手机号登录请求"""
    phone: str = Field(..., pattern=r"^1[3-9]\d{9}$", description="手机号码")
    code: str = Field(..., min_length=4, max_length=6, description="验证码")


class TokenResponse(BaseModel):
    """Token 响应"""
    access_token: str
    token_type: str = "bearer"
    expires_in: int = 86400  # 24小时


class LoginResponse(BaseModel):
    """登录响应"""
    token: TokenResponse
    user_id: int
    phone: str
    username: Optional[str] = None