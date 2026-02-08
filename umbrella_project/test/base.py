# -*- coding: utf-8 -*-
"""
测试基础类和方法
提供通用的测试工具、fixtures和断言方法
"""
import os
import sys
import jwt
from datetime import datetime, timedelta, timezone
from typing import Optional

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'umbrella.settings')
django.setup()

from django.test import TestCase, Client
from rest_framework.test import APITestCase, APIClient


class BaseAPITestCase(APITestCase):
    """
    API测试基础类
    
    提供：
    - 认证Token管理
    - 通用测试数据初始化
    - 统一的响应断言
    """
    
    @classmethod
    def setUpClass(cls):
        """测试类初始化"""
        super().setUpClass()
        cls.client = APIClient()
        cls.base_url = '/api/v1'
        cls.jwt_secret_key = 'django-insecure-br%fr7^pdlf31+h^c0@ap8@=f=xa6ufejn0rgw@r^^_nd0!vr$'
    
    def setUp(self):
        """每个测试方法执行前的初始化"""
        self.user = self._create_test_user()
        self.token = self._generate_token(user_id=self.user.get('id'), openid=self.user.get('openid'))
    
    def _create_test_user(self) -> dict:
        """
        创建测试用户数据
        
        Returns:
            dict: 用户数据字典
        """
        return {
            'id': 1,
            'openid': f'test_openid_{datetime.now().strftime("%Y%m%d%H%M%S")}',
            'nickname': '测试用户',
            'avatar': 'https://example.com/avatar.png',
            'credit_score': 100,
            'credit_level': 'GOOD',
        }
    
    def _generate_token(self, user_id: int, openid: str, expired_hours: int = 24) -> str:
        """
        生成JWT Token
        
        Args:
            user_id: 用户ID
            openid: 微信openid
            expired_hours: 过期时间（小时）
            
        Returns:
            str: JWT Token字符串
        """
        payload = {
            "sub": str(user_id),
            "openid": openid,
            "iat": datetime.now(timezone.utc),
            "exp": datetime.now(timezone.utc) + timedelta(hours=expired_hours),
            "jti": str(datetime.now().timestamp())
        }
        return jwt.encode(payload, self.jwt_secret_key, algorithm='HS256')
    
    def set_auth_token(self, token: str):
        """
        设置请求认证Token
        
        Args:
            token: JWT Token字符串
        """
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
    
    def clear_auth_token(self):
        """清除认证Token"""
        self.client.credentials()
    
    def assert_success_response(self, response, expected_data_keys: Optional[list] = None):
        """
        断言成功响应
        
        Args:
            response: API响应对象
            expected_data_keys: 期望在data中包含的键列表
        """
        self.assertEqual(response.status_code, 200)
        self.assertIn('code', response.data)
        self.assertEqual(response.data['code'], 200)
        self.assertIn('msg', response.data)
        self.assertIn('data', response.data)
        
        if expected_data_keys:
            for key in expected_data_keys:
                self.assertIn(key, response.data['data'])
    
    def assert_error_response(self, response, expected_code: int, expected_msg_contains: Optional[str] = None):
        """
        断言错误响应
        
        Args:
            response: API响应对象
            expected_code: 期望的错误码
            expected_msg_contains: 错误消息应包含的字符串
        """
        self.assertIn('code', response.data)
        self.assertEqual(response.data['code'], expected_code)
        self.assertIn('msg', response.data)
        
        if expected_msg_contains:
            self.assertIn(expected_msg_contains, response.data['msg'])


class BaseModelTestCase(TestCase):
    """
    模型测试基础类
    
    提供：
    - 测试数据库管理
    - 通用测试数据创建
    """
    
    @classmethod
    def setUpClass(cls):
        """测试类初始化"""
        super().setUpClass()
    
    def setUp(self):
        """每个测试方法执行前的初始化"""
        self._clean_test_data()
    
    def _clean_test_data(self):
        """清理测试数据"""
        pass  # 可根据需要重写
    
    def create_test_station(self, **kwargs) -> dict:
        """
        创建测试站点
        
        Returns:
            dict: 站点数据
        """
        defaults = {
            'name': f'测试站点_{datetime.now().strftime("%Y%m%d%H%M%S")}',
            'latitude': 31.230390,
            'longitude': 121.473701,
            'level': 'A',
            'status': 'NORMAL',
            'address': '测试地址',
            'contact': '13800138000',
        }
        defaults.update(kwargs)
        return defaults
    
    def create_test_umbrella(self, **kwargs) -> dict:
        """
        创建测试雨伞
        
        Returns:
            dict: 雨伞数据
        """
        defaults = {
            'code': f'UMB{datetime.now().strftime("%Y%m%d%H%M%S%f")}',
            'status': 'AVAILABLE',
            'station_id': None,
            'total_rentals': 0,
        }
        defaults.update(kwargs)
        return defaults
    
    def create_test_order(self, **kwargs) -> dict:
        """
        创建测试订单
        
        Returns:
            dict: 订单数据
        """
        defaults = {
            'order_no': f'ORD{datetime.now().strftime("%Y%m%d%H%M%S%f")}',
            'status': 'RENTING',
            'started_at': datetime.now(),
            'is_overdue': False,
        }
        defaults.update(kwargs)
        return defaults


class AuthMixin:
    """
    认证Mixin
    
    提供认证相关的方法
    """
    
    @staticmethod
    def generate_test_token(user_id: int = 1, openid: str = 'test_openid') -> str:
        """
        生成测试Token
        
        Args:
            user_id: 用户ID
            openid: 微信openid
            
        Returns:
            str: JWT Token
        """
        jwt_secret = 'django-insecure-br%fr7^pdlf31+h^c0@ap8@=f=xa6ufejn0rgw@r^^_nd0!vr$'
        payload = {
            "sub": str(user_id),
            "openid": openid,
            "iat": datetime.now(timezone.utc),
            "exp": datetime.now(timezone.utc) + timedelta(hours=24),
            "jti": str(datetime.now().timestamp())
        }
        return jwt.encode(payload, jwt_secret, algorithm='HS256')

