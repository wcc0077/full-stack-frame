"""
认证服务模块

提供 JWT Token 生成和验证、短信验证码功能
"""
from datetime import datetime, timedelta, timezone
from typing import Optional, Any
import random
import string
from abc import ABC, abstractmethod

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings
from app.core.redis import get_redis


# 密码哈希上下文
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class TokenData:
    """Token 数据"""
    def __init__(self, user_id: Optional[int] = None, phone: Optional[str] = None):
        self.user_id = user_id
        self.phone = phone


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    创建访问令牌

    Args:
        data: 要编码的数据
        expires_delta: 过期时间增量

    Returns:
        JWT Token 字符串
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(hours=24)  # 默认24小时过期

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm="HS256")
    return encoded_jwt


def verify_token(token: str) -> Optional[TokenData]:
    """
    验证访问令牌

    Args:
        token: JWT Token 字符串

    Returns:
        TokenData 或 None（验证失败时）
    """
    try:
        import jwt as pyjwt
        payload: dict[str, Any] = pyjwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=["HS256"],
            options={"verify_sub": False}
        )
        user_id = payload.get("sub")
        phone = payload.get("phone")
        if user_id is None:
            return None
        return TokenData(user_id=int(user_id), phone=str(phone) if phone else None)
    except Exception:
        return None


def hash_password(password: str) -> str:
    """哈希密码"""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码"""
    return pwd_context.verify(plain_password, hashed_password)


# ============================================================================
# 短信服务
# ============================================================================

class SMSServiceInterface(ABC):
    """短信服务接口定义"""

    @abstractmethod
    async def send_verification_code(self, phone: str, code: str) -> bool:
        """
        发送验证码到手机

        Args:
            phone: 手机号码
            code: 验证码

        Returns:
            发送是否成功
        """
        pass


class MockSMSService(SMSServiceInterface):
    """
    模拟短信服务（开发测试用）

    实际部署时替换为真实的短信服务商实现，如：
    - 阿里云短信
    - 腾讯云短信
    - 云片短信
    """

    async def send_verification_code(self, phone: str, code: str) -> bool:
        """
        模拟发送验证码

        开发环境下直接打印日志，生产环境应调用第三方短信 API
        """
        # TODO: 接入真实短信服务时替换此实现
        print(f"[Mock SMS] 发送验证码到 {phone}: {code}")
        return True


class AliyunSMSService(SMSServiceInterface):
    """
    阿里云短信服务实现（预留）

    使用方法：
    1. 安装依赖: pip install alibabacloud-dysmsapi20170525
    2. 配置 AccessKey 和 Secret
    3. 在 settings 中配置短信模板和签名
    """

    def __init__(self, access_key_id: str, access_key_secret: str):
        self.access_key_id = access_key_id
        self.access_key_secret = access_key_secret
        # self.client = Client(...)  # 初始化阿里云客户端

    async def send_verification_code(self, phone: str, code: str) -> bool:
        """
        通过阿里云发送验证码

        实现示例:
        ```python
        request = SendSmsRequest(
            phone_numbers=phone,
            sign_name=settings.SMS_SIGN_NAME,
            template_code=settings.SMS_TEMPLATE_CODE,
            template_param=json.dumps({"code": code})
        )
        response = self.client.send_sms(request)
        return response.body.code == "OK"
        ```
        """
        # TODO: 实现阿里云短信发送
        raise NotImplementedError("请先配置阿里云短信服务")


class TencentSMSService(SMSServiceInterface):
    """
    腾讯云短信服务实现（预留）

    使用方法：
    1. 安装依赖: pip install tencentcloud-sdk-python
    2. 配置 SecretId 和 SecretKey
    3. 在 settings 中配置短信模板和签名
    """

    def __init__(self, secret_id: str, secret_key: str):
        self.secret_id = secret_id
        self.secret_key = secret_key

    async def send_verification_code(self, phone: str, code: str) -> bool:
        """通过腾讯云发送验证码"""
        # TODO: 实现腾讯云短信发送
        raise NotImplementedError("请先配置腾讯云短信服务")


class VerificationCodeService:
    """验证码管理服务"""

    # 验证码配置
    CODE_LENGTH = 6
    CODE_EXPIRE_SECONDS = 300  # 5分钟过期
    CODE_COOLDOWN_SECONDS = 60  # 发送冷却时间
    MAX_SEND_COUNT = 5  # 每天最大发送次数

    def __init__(self, sms_service: Optional[SMSServiceInterface] = None):
        self.sms_service = sms_service or MockSMSService()

    def _generate_code(self) -> str:
        """生成随机验证码"""
        return ''.join(random.choices(string.digits, k=self.CODE_LENGTH))

    def _get_redis_key(self, phone: str) -> str:
        """获取 Redis 存储键"""
        return f"sms:code:{phone}"

    def _get_count_key(self, phone: str) -> str:
        """获取发送次数统计键"""
        return f"sms:count:{phone}"

    async def send_code(self, phone: str) -> dict:
        """
        发送验证码

        Args:
            phone: 手机号码

        Returns:
            {
                "success": bool,
                "message": str,
                "code": Optional[str]  # 仅开发环境返回
            }
        """
        redis_client = await get_redis()
        code_key = self._get_redis_key(phone)

        # 检查冷却时间
        ttl = await redis_client.ttl(code_key)
        if ttl > self.CODE_EXPIRE_SECONDS - self.CODE_COOLDOWN_SECONDS:
            wait_seconds = ttl - (self.CODE_EXPIRE_SECONDS - self.CODE_COOLDOWN_SECONDS)
            return {
                "success": False,
                "message": f"请{wait_seconds}秒后再试",
            }

        # 生成验证码
        code = self._generate_code()

        # 存储到 Redis
        await redis_client.setex(code_key, self.CODE_EXPIRE_SECONDS, code)

        # 发送短信
        try:
            sent = await self.sms_service.send_verification_code(phone, code)
            if not sent:
                return {
                    "success": False,
                    "message": "短信发送失败",
                }
        except Exception as e:
            return {
                "success": False,
                "message": f"短信发送异常: {str(e)}",
            }

        result = {
            "success": True,
            "message": "验证码已发送",
        }

        # 开发环境返回验证码（生产环境应删除）
        if settings.DEBUG:
            result["code"] = code

        return result

    async def verify_code(self, phone: str, code: str) -> bool:
        """
        验证验证码

        Args:
            phone: 手机号码
            code: 用户输入的验证码

        Returns:
            验证是否通过
        """
        redis_client = await get_redis()
        code_key = self._get_redis_key(phone)

        stored_code = await redis_client.get(code_key)

        if not stored_code:
            return False

        if stored_code != code:
            return False

        # 验证成功后删除验证码
        await redis_client.delete(code_key)
        return True


# 全局验证码服务实例
verification_service = VerificationCodeService()