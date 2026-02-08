# -*- coding: utf-8 -*-
"""
JWT认证后端
用于验证前端传来的Bearer Token
"""
import jwt
import os
from datetime import datetime, timezone
from rest_framework.authentication import BaseAuthentication
from django.contrib.auth.models import AnonymousUser


class JWTAuthentication(BaseAuthentication):
    """
    JWT Token 认证后端
    
    从 Header 中提取 Bearer Token 并验证
    """

    def authenticate(self, request):
        """
        认证请求
        
        Args:
            request: HTTP请求对象
            
        Returns:
            tuple: (user, token) 或 None
        """
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        
        if not auth_header:
            return None
        
        # 检查是否是 Bearer Token
        if not auth_header.startswith('Bearer '):
            return None
        
        token = auth_header[7:]  # 去掉 'Bearer ' 前缀
        
        try:
            jwt_secret = os.getenv('JWT_SECRET_KEY', 'django-insecure-br%fr7^pdlf31+h^c0@ap8@=f=xa6ufejn0rgw@r^^_nd0!vr$')
            
            # 解码token
            payload = jwt.decode(
                token, 
                jwt_secret, 
                algorithms=['HS256'],
                options={'require': ['exp', 'sub', 'openid']}
            )
            
            # 创建简单的用户对象
            user = JWTUser(
                id=int(payload['sub']),
                openid=payload.get('openid', ''),
                is_authenticated=True
            )
            
            return (user, token)
            
        except jwt.ExpiredSignatureError:
            # Token已过期
            return None
        except jwt.InvalidTokenError as e:
            # 无效的Token
            return None
        except Exception:
            return None

    def authenticate_header(self, request):
        """
        返回认证失败时的WWW-Authenticate头
        """
        return 'Bearer'


class JWTUser:
    """
    简单的JWT用户对象
    
    用于在request.user中存储用户信息
    """
    
    def __init__(self, id: int, openid: str, is_authenticated: bool = True):
        self.id = id
        self.openid = openid
        self._is_authenticated = is_authenticated
        self.is_active = True
    
    @property
    def is_authenticated(self):
        """返回用户是否已认证（只读属性）"""
        return self._is_authenticated
    
    @property
    def is_anonymous(self):
        """返回是否是匿名用户"""
        return False
    
    def __str__(self):
        return f"JWTUser(id={self.id}, openid={self.openid})"

