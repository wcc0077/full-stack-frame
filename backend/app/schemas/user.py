from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, Generic, TypeVar, List

# 泛型类型变量
T = TypeVar("T")


class ResponseCode:
    """响应码定义"""
    SUCCESS = 200
    CREATED = 201
    BAD_REQUEST = 400
    UNAUTHORIZED = 401
    FORBIDDEN = 403
    NOT_FOUND = 404
    INTERNAL_ERROR = 500


class ApiResponse(BaseModel, Generic[T]):
    """统一 API 响应格式"""
    code: int = ResponseCode.SUCCESS
    message: str = "success"
    data: Optional[T] = None

    class Config:
        from_attributes = True


def success(data: T = None, message: str = "success") -> ApiResponse[T]:
    """成功响应"""
    return ApiResponse(code=ResponseCode.SUCCESS, message=message, data=data)


def created(data: T = None, message: str = "created successfully") -> ApiResponse[T]:
    """创建成功响应"""
    return ApiResponse(code=ResponseCode.CREATED, message=message, data=data)


def error(code: int = ResponseCode.INTERNAL_ERROR, message: str = "error") -> ApiResponse[None]:
    """错误响应"""
    return ApiResponse(code=code, message=message, data=None)


# User Schemas
class UserBase(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None


class UserCreate(UserBase):
    password: Optional[str] = None


class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UserUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    is_active: Optional[bool] = None


class UserListResponse(BaseModel):
    """用户列表响应"""
    items: List[UserResponse]
    total: int