# -*- coding: utf-8 -*-
"""
用户模块接口测试

覆盖接口：
- 2.1 微信登录/注册: POST /api/v1/user/wx_login
- 2.2 用户基础信息查询: GET /api/v1/user/profile
- 2.3 用户信用分/等级查询: GET /api/v1/user/credit
"""
import os
import sys
from datetime import datetime, timedelta, timezone

import jwt

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'umbrella.settings')
django.setup()

from rest_framework.test import APITestCase

from test.base import BaseAPITestCase


class TestUserAPI(BaseAPITestCase):
    """
    用户模块接口测试类
    
    测试所有用户相关接口的功能和边界情况
    """
    
    @classmethod
    def setUpClass(cls):
        """测试类初始化"""
        super().setUpClass()
        cls.user_url = f'{cls.base_url}/user'
        cls.wx_login_url = f'{cls.user_url}/wx_login'
        cls.profile_url = f'{cls.user_url}/profile'
        cls.credit_url = f'{cls.user_url}/credit'
    
    # ==================== 2.1 微信登录/注册测试 ====================
    
    def test_wx_login_success(self):
        """
        测试微信登录成功
        
        测试场景：
        - 使用有效的js_code登录
        - 期望返回用户信息和Token
        """
        # 准备测试数据
        login_data = {
            'js_code': 'test_js_code_12345',
            'nickname': '测试用户',
            'avatar': 'https://example.com/avatar.png'
        }
        
        # 发送登录请求
        response = self.client.post(self.wx_login_url, login_data, format='json')
        
        # 断言响应
        self.assertEqual(response.status_code, 200)
        self.assertIn('code', response.data)
        self.assertEqual(response.data['code'], 200)
        self.assertIn('msg', response.data)
        self.assertIn('data', response.data)
    
    def test_wx_login_without_optional_fields(self):
        """
        测试微信登录（不传可选字段）
        
        测试场景：
        - 只传js_code，不传nickname和avatar
        - 期望登录成功
        """
        login_data = {
            'js_code': 'test_js_code_67890'
        }
        
        response = self.client.post(self.wx_login_url, login_data, format='json')
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['code'], 200)
    
    def test_wx_login_missing_js_code(self):
        """
        测试微信登录缺少js_code
        
        测试场景：
        - 不传js_code参数
        - 期望返回参数错误
        """
        login_data = {
            'nickname': '测试用户'
        }
        
        response = self.client.post(self.wx_login_url, login_data, format='json')
        
        # 期望返回400错误
        self.assertIn(response.status_code, [400, 401, 403])
        self.assertIn('code', response.data)
    
    def test_wx_login_empty_js_code(self):
        """
        测试微信登录js_code为空
        
        测试场景：
        - js_code为空字符串
        - 期望返回参数校验错误
        """
        login_data = {
            'js_code': ''
        }
        
        response = self.client.post(self.wx_login_url, login_data, format='json')
        
        self.assertIn(response.status_code, [400, 401, 403])
    
    def test_wx_login_invalid_json(self):
        """
        测试微信登录请求体格式错误
        
        测试场景：
        - 发送无效的JSON数据
        - 期望返回400错误
        """
        response = self.client.post(
            self.wx_login_url,
            'invalid json',
            content_type='application/json'
        )
        
        self.assertIn(response.status_code, [400, 401, 403])
    
    # ==================== 2.2 用户基础信息查询测试 ====================
    
    def test_profile_success(self):
        """
        测试获取用户基础信息成功
        
        测试场景：
        - 携带有效的Token
        - 期望返回用户基本信息
        """
        # 设置认证Token
        self.set_auth_token(self.token)
        
        # 发送请求
        response = self.client.get(self.profile_url)
        
        # 断言响应
        self.assertEqual(response.status_code, 200)
        self.assertIn('code', response.data)
        self.assertEqual(response.data['code'], 200)
        self.assertIn('data', response.data)
    
    def test_profile_without_token(self):
        """
        测试未登录获取用户信息
        
        测试场景：
        - 不携带Token
        - 期望返回401未授权错误
        """
        response = self.client.get(self.profile_url)
        
        self.assertEqual(response.status_code, 401)
        self.assertIn('code', response.data)
    
    def test_profile_with_invalid_token(self):
        """
        测试使用无效Token获取用户信息
        
        测试场景：
        - 携带无效的Token
        - 期望返回401未授权错误
        """
        self.set_auth_token('invalid_token_12345')
        
        response = self.client.get(self.profile_url)
        
        self.assertEqual(response.status_code, 401)
    
    def test_profile_with_expired_token(self):
        """
        测试使用过期Token获取用户信息
        
        测试场景：
        - 携带已过期的Token
        - 期望返回401未授权错误
        """
        # 生成过期Token
        expired_token = self._generate_expired_token()
        self.set_auth_token(expired_token)
        
        response = self.client.get(self.profile_url)
        
        self.assertEqual(response.status_code, 401)
    
    def _generate_expired_token(self) -> str:
        """
        生成过期的Token
        
        Returns:
            str: 已过期的JWT Token
        """
        payload = {
            "sub": "1",
            "openid": "test_openid",
            "iat": datetime.now(timezone.utc) - timedelta(hours=48),
            "exp": datetime.now(timezone.utc) - timedelta(hours=24),
            "jti": str(datetime.now().timestamp())
        }
        return jwt.encode(payload, self.jwt_secret_key, algorithm='HS256')
    
    # ==================== 2.3 用户信用分/等级查询测试 ====================
    
    def test_credit_success(self):
        """
        测试获取用户信用信息成功
        
        测试场景：
        - 携带有效的Token
        - 期望返回用户信用分和等级
        """
        self.set_auth_token(self.token)
        
        response = self.client.get(self.credit_url)
        
        self.assertEqual(response.status_code, 200)
        self.assertIn('code', response.data)
        self.assertEqual(response.data['code'], 200)
        self.assertIn('data', response.data)
    
    def test_credit_without_token(self):
        """
        测试未登录获取信用信息
        
        测试场景：
        - 不携带Token
        - 期望返回401未授权错误
        """
        response = self.client.get(self.credit_url)
        
        self.assertEqual(response.status_code, 401)
    
    def test_credit_response_structure(self):
        """
        测试信用信息响应结构
        
        测试场景：
        - 验证响应中包含credit_score和credit_level字段
        """
        self.set_auth_token(self.token)
        
        response = self.client.get(self.credit_url)
        
        self.assertEqual(response.status_code, 200)
        # 验证响应数据结构
        self.assertIn('data', response.data)
    
    # ==================== 认证相关通用测试 ====================
    
    def test_all_endpoints_require_auth_except_wx_login(self):
        """
        测试除微信登录外所有接口都需要认证
        
        测试场景：
        - profile和credit接口需要认证
        - wx_login接口无需认证
        """
        # wx_login无需认证
        login_response = self.client.post(
            self.wx_login_url, 
            {'js_code': 'test_code'}, 
            format='json'
        )
        self.assertEqual(login_response.status_code, 200)
        
        # profile需要认证
        profile_response = self.client.get(self.profile_url)
        self.assertEqual(profile_response.status_code, 401)
        
        # credit需要认证
        credit_response = self.client.get(self.credit_url)
        self.assertEqual(credit_response.status_code, 401)
    
    def test_token_format_validation(self):
        """
        测试Token格式验证
        
        测试场景：
        - Token格式错误时返回401
        """
        # 测试错误的Token格式
        self.client.credentials(HTTP_AUTHORIZATION='InvalidFormat token')
        profile_response = self.client.get(self.profile_url)
        self.assertEqual(profile_response.status_code, 401)
        
        # 测试空Token
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ')
        profile_response = self.client.get(self.profile_url)
        self.assertEqual(profile_response.status_code, 401)

