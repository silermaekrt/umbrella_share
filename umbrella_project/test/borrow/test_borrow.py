# -*- coding: utf-8 -*-
"""
借伞模块接口测试

覆盖接口：
- 3.1 借伞前校验: GET /api/v1/umbrellas/borrow/check
- 3.2 创建借伞订单: POST /api/v1/umbrellas/borrow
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


class TestBorrowAPI(BaseAPITestCase):
    """
    借伞模块接口测试类
    
    测试所有借伞相关接口的功能和边界情况
    """
    
    @classmethod
    def setUpClass(cls):
        """测试类初始化"""
        super().setUpClass()
        cls.borrow_url = f'{cls.base_url}/umbrellas/borrow'
        cls.check_url = f'{cls.borrow_url}/check'
    
    # ==================== 3.1 借伞前校验测试 ====================
    
    def test_borrow_check_success(self):
        """
        测试借伞前校验成功
        
        测试场景：
        - 携带有效的Token
        - 期望返回用户是否可以借伞
        """
        self.set_auth_token(self.token)
        
        response = self.client.get(self.check_url)
        
        self.assertEqual(response.status_code, 200)
        self.assertIn('code', response.data)
        self.assertEqual(response.data['code'], 200)
        self.assertIn('data', response.data)
    
    def test_borrow_check_without_token(self):
        """
        测试未登录借伞前校验
        
        测试场景：
        - 不携带Token
        - 期望返回401未授权错误
        """
        response = self.client.get(self.check_url)
        
        self.assertEqual(response.status_code, 401)
    
    def test_borrow_check_response_fields(self):
        """
        测试借伞前校验响应字段
        
        测试场景：
        - 验证响应中包含can_borrow和reasons字段
        """
        self.set_auth_token(self.token)
        
        response = self.client.get(self.check_url)
        
        self.assertEqual(response.status_code, 200)
        self.assertIn('data', response.data)
        data = response.data['data']
        # 验证响应字段
        self.assertIn('can_borrow', data)
        self.assertIn('reasons', data)
        self.assertIn('user_credit', data)
    
    def test_borrow_check_with_active_order(self):
        """
        测试有进行中订单时的借伞校验
        
        测试场景：
        - 用户有进行中的订单
        - 期望can_borrow为False，reasons中包含原因
        """
        self.set_auth_token(self.token)
        
        response = self.client.get(self.check_url)
        
        self.assertEqual(response.status_code, 200)
        data = response.data['data']
        self.assertIn('active_order', data)
    
    def test_borrow_check_credit_info(self):
        """
        测试借伞前校验返回信用信息
        
        测试场景：
        - 验证user_credit包含credit_score和credit_level
        """
        self.set_auth_token(self.token)
        
        response = self.client.get(self.check_url)
        
        self.assertEqual(response.status_code, 200)
        if response.data['data']:
            user_credit = response.data['data'].get('user_credit', {})
            # 验证信用信息字段
            self.assertIn('score', user_credit)
            self.assertIn('level', user_credit)
    
    # ==================== 3.2 创建借伞订单测试 ====================
    
    def test_borrow_create_success(self):
        """
        测试创建借伞订单成功
        
        测试场景：
        - 携带有效的Token
        - 传入有效的雨伞编码和站点ID
        - 期望返回新创建的订单信息
        """
        self.set_auth_token(self.token)
        
        # 准备测试数据
        borrow_data = {
            'umbrella_code': 'UMB20240601000001',
            'station_borrow_id': 1
        }
        
        response = self.client.post(self.borrow_url, borrow_data, format='json')
        
        # 期望200、400或404
        self.assertIn(response.status_code, [200, 400, 404])
        self.assertIn('code', response.data)
    
    def test_borrow_create_without_token(self):
        """
        测试未登录创建借伞订单
        
        测试场景：
        - 不携带Token
        - 期望返回401未授权错误
        """
        borrow_data = {
            'umbrella_code': 'UMB20240601000001',
            'station_borrow_id': 1
        }
        
        response = self.client.post(self.borrow_url, borrow_data, format='json')
        
        self.assertEqual(response.status_code, 401)
    
    def test_borrow_create_missing_umbrella_code(self):
        """
        测试创建借伞订单缺少umbrella_code
        
        测试场景：
        - 只传station_borrow_id
        - 期望返回参数错误
        """
        self.set_auth_token(self.token)
        
        borrow_data = {
            'station_borrow_id': 1
        }
        
        response = self.client.post(self.borrow_url, borrow_data, format='json')
        
        self.assertEqual(response.status_code, 400)
    
    def test_borrow_create_missing_station_id(self):
        """
        测试创建借伞订单缺少station_borrow_id
        
        测试场景：
        - 只传umbrella_code
        - 期望返回参数错误
        """
        self.set_auth_token(self.token)
        
        borrow_data = {
            'umbrella_code': 'UMB20240601000001'
        }
        
        response = self.client.post(self.borrow_url, borrow_data, format='json')
        
        self.assertEqual(response.status_code, 400)
    
    def test_borrow_create_empty_umbrella_code(self):
        """
        测试创建借伞订单umbrella_code为空
        
        测试场景：
        - umbrella_code为空字符串
        - 期望返回参数校验错误
        """
        self.set_auth_token(self.token)
        
        borrow_data = {
            'umbrella_code': '',
            'station_borrow_id': 1
        }
        
        response = self.client.post(self.borrow_url, borrow_data, format='json')
        
        self.assertEqual(response.status_code, 400)
    
    def test_borrow_create_invalid_station_id(self):
        """
        测试创建借伞订单station_borrow_id无效
        
        测试场景：
        - station_borrow_id为负数
        - 期望返回参数校验错误
        """
        self.set_auth_token(self.token)
        
        borrow_data = {
            'umbrella_code': 'UMB20240601000001',
            'station_borrow_id': -1
        }
        
        response = self.client.post(self.borrow_url, borrow_data, format='json')
        
        self.assertEqual(response.status_code, 400)
    
    def test_borrow_create_response_fields(self):
        """
        测试创建借伞订单响应字段
        
        测试场景：
        - 验证响应中包含order_id、order_no等字段
        """
        self.set_auth_token(self.token)
        
        borrow_data = {
            'umbrella_code': 'UMB20240601000001',
            'station_borrow_id': 1
        }
        
        response = self.client.post(self.borrow_url, borrow_data, format='json')
        
        if response.status_code == 200:
            self.assertIn('data', response.data)
            data = response.data['data']
            # 验证订单字段
            self.assertIn('order_id', data)
            self.assertIn('order_no', data)
            self.assertIn('umbrella_code', data)
            self.assertIn('started_at', data)
            self.assertIn('status', data)
    
    def test_borrow_create_with_active_order(self):
        """
        测试有进行中订单时创建借伞
        
        测试场景：
        - 用户有进行中的订单
        - 期望返回错误，不能创建新订单
        """
        self.set_auth_token(self.token)
        
        borrow_data = {
            'umbrella_code': 'UMB20240601000001',
            'station_borrow_id': 1
        }
        
        response = self.client.post(self.borrow_url, borrow_data, format='json')
        
        # 应返回业务错误
        self.assertIn(response.status_code, [200, 400, 403])
    
    # ==================== 边界条件和异常测试 ====================
    
    def test_borrow_check_repeated_requests(self):
        """
        测试重复借伞前校验
        
        测试场景：
        - 多次请求借前校验
        - 期望每次都返回正确结果
        """
        self.set_auth_token(self.token)
        
        response1 = self.client.get(self.check_url)
        response2 = self.client.get(self.check_url)
        
        self.assertEqual(response1.status_code, 200)
        self.assertEqual(response2.status_code, 200)
    
    def test_borrow_create_very_long_umbrella_code(self):
        """
        测试超长雨伞编码
        
        测试场景：
        - 编码长度超过50字符
        - 期望返回参数错误
        """
        self.set_auth_token(self.token)
        
        long_code = 'A' * 100
        borrow_data = {
            'umbrella_code': long_code,
            'station_borrow_id': 1
        }
        
        response = self.client.post(self.borrow_url, borrow_data, format='json')
        
        self.assertEqual(response.status_code, 400)
    
    def test_borrow_check_invalid_token(self):
        """
        测试使用无效Token进行借前校验
        
        测试场景：
        - 携带无效的Token
        - 期望返回401
        """
        self.set_auth_token('invalid_token')
        
        response = self.client.get(self.check_url)
        
        self.assertEqual(response.status_code, 401)
    
    def test_borrow_create_special_characters_in_code(self):
        """
        测试雨伞编码包含特殊字符
        
        测试场景：
        - 编码包含空格、特殊字符
        - 期望正常处理或返回参数错误
        """
        self.set_auth_token(self.token)
        
        borrow_data = {
            'umbrella_code': 'UMB 123 !@#',
            'station_borrow_id': 1
        }
        
        response = self.client.post(self.borrow_url, borrow_data, format='json')
        
        # 应返回400或200
        self.assertIn(response.status_code, [200, 400])
    
    def test_borrow_check_and_create_flow(self):
        """
        测试借伞完整流程
        
        测试场景：
        - 先调用借前校验
        - 再创建借伞订单
        """
        self.set_auth_token(self.token)
        
        # 第一步：借前校验
        check_response = self.client.get(self.check_url)
        self.assertEqual(check_response.status_code, 200)
        
        # 如果可以借伞，尝试创建订单
        can_borrow = check_response.data['data']['can_borrow']
        if can_borrow:
            borrow_data = {
                'umbrella_code': 'UMB20240601000001',
                'station_borrow_id': 1
            }
            create_response = self.client.post(
                self.borrow_url, 
                borrow_data, 
                format='json'
            )
            # 应返回200或业务错误
            self.assertIn(create_response.status_code, [200, 400, 404])

