# -*- coding: utf-8 -*-
"""
微信小程序 JWT 认证
"""
from datetime import datetime, timedelta, timezone
import jwt
from django.conf import settings
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from typing import Tuple


JWT_SECRET_KEY = settings.JWT_SECRET_KEY
JWT_ALGORITHM = "HS256"


class WeChatUser:
    """已认证用户"""
    def __init__(self, user_id: int, openid: str):
        self.user_id = user_id
        self.openid = openid
        # 添加 id 属性作为 user_id 的别名，兼容 request.user.id 的访问方式
        self.id = user_id

    @property
    def is_authenticated(self) -> bool:
        """实现 DRF User 接口，始终返回 True"""
        return True


class WeChatMiniProgramAuth(BaseAuthentication):
    """微信小程序 Bearer Token 认证"""

    keyword = "Bearer"

    def authenticate(self, request) -> Tuple[WeChatUser, str]:
        """
        认证逻辑：解析Token并返回用户对象
        Returns: Tuple[WeChatUser, str] (用户对象, token)
        Raises: AuthenticationFailed: 认证失败
        """
        auth_header = request.META.get("HTTP_AUTHORIZATION", "")
        if not auth_header:
            raise AuthenticationFailed("未登录或token已过期")

        parts = auth_header.split()
        if len(parts) != 2 or parts[0] != self.keyword:
            raise AuthenticationFailed("Token格式错误，期望格式: Bearer {token}")

        token = parts[1].strip()
        if not token:
            raise AuthenticationFailed("Token为空")

        try:
            # 精准捕获JWT相关异常，避免吞掉所有异常
            payload = jwt.decode(
                token,
                JWT_SECRET_KEY,
                algorithms=[JWT_ALGORITHM],
                options={"verify_exp": True}  # 显式验证过期时间
            )
        except jwt.ExpiredSignatureError:
            raise AuthenticationFailed("Token已过期") from None
        except jwt.InvalidTokenError:
            raise AuthenticationFailed("Token无效") from None
        except Exception as exc:
            raise AuthenticationFailed("认证异常") from exc

        user_id = payload.get("sub")
        openid = payload.get("openid")

        if not user_id or not isinstance(user_id, str):
            raise AuthenticationFailed("Token缺少有效用户标识")

        if not openid or not isinstance(openid, str):
            raise AuthenticationFailed("Token缺少有效openid")

        try:
            user_id_int = int(user_id)
        except (ValueError, TypeError):
            raise AuthenticationFailed("用户标识格式错误")

        # 检查用户是否存在于数据库且处于激活状态
        from apps.user.models import User
        try:
            user = User.objects.get(id=user_id_int, is_active=True)
        except User.DoesNotExist:
            raise AuthenticationFailed("用户不存在或已注销") from None

        return (WeChatUser(user_id=user_id_int, openid=openid), token)

    def authenticate_header(self, request) -> str:
        return f'{self.keyword} realm="api"'

    @classmethod  # 修复：添加类方法装饰器
    def generate_token(cls, user_id: int, openid: str) -> str:
        """
        生成 JWT Token（类方法，支持外部调用）
        Args:
            user_id: 用户ID
            openid: 微信openid
        Returns: 加密后的JWT字符串
        """
        if not isinstance(user_id, int) or user_id <= 0:
            raise ValueError("user_id必须为正整数")
        if not isinstance(openid, str) or not openid.strip():
            raise ValueError("openid不能为空字符串")
        
        payload = {
            "sub": str(user_id),
            "openid": openid.strip(),
            "iat": datetime.now(timezone.utc),  # 签发时间（UTC时区）
            "exp": datetime.now(timezone.utc) + timedelta(days=30),  # 过期时间
            "jti": str(datetime.now(timezone.utc).timestamp())  # 添加唯一ID，便于追踪
        }
        return jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)