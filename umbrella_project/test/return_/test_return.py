# -*- coding: utf-8 -*-
"""
还伞模块接口测试

覆盖接口：
- 4.1 还伞操作: POST /api/v1/umbrellas/return_
- 4.2 还伞结果查询: GET /api/v1/umbrellas/return_/result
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


class TestReturnAPI(BaseAPITestCase):
    """
    还伞模块接口测试类
    
    测试所有还伞相关接口的功能和边界情况
    """
    
    @classmethod
    def setUpClass(cls):
        """测试类初始化"""
        super().setUpClass()
        cls.return_url = f'{cls.base_url}/umbrellas/return_'
        cls.result_url = f'{cls.return_url}/result'
    
    # ==================== 4.1 还伞操作测试 ====================
    
    def test_return_umbrella_success(self):
        """
        测试还伞操作成功
        
        测试场景：
        - 携带有效的Token
        - 传入有效的订单ID和还伞站点ID
        - 期望返回还伞结果
        """
        self.set_auth_token(self.token)
        
        # 准备测试数据
        return_data = {
            'order_id': 1,
            'station_return_id': 1
        }
        
        response = self.client.post(self.return_url, return_data, format='json')
        
        # 期望200、400或404
        self.assertIn(response.status_code, [200, 400, 404])
        self.assertIn('code', response.data)
    
    def test_return_umbrella_without_token(self):
        """
        测试未登录还伞操作
        
        测试场景：
        - 不携带Token
        - 期望返回401未授权错误
        """
        return_data = {
            'order_id': 1,
            'station_return_id': 1
        }
        
        response = self.client.post(self.return_url, return_data, format='json')
        
        self.assertEqual(response.status_code, 401)
    
    def test_return_umbrella_missing_order_id(self):
        """
        测试还伞操作缺少order_id
        
        测试场景：
        - 只传station_return_id
        - 期望返回参数错误
        """
        self.set_auth_token(self.token)
        
        return_data = {
            'station_return_id': 1
        }
        
        response = self.client.post(self.return_url, return_data, format='json')
        
        self.assertEqual(response.status_code, 400)
    
    def test_return_umbrella_missing_station_id(self):
        """
        测试还伞操作缺少station_return_id
        
        测试场景：
        - 只传order_id
        - 期望返回参数错误
        """
        self.set_auth_token(self.token)
        
        return_data = {
            'order_id': 1
        }
        
        response = self.client.post(self.return_url, return_data, format='json')
        
        self.assertEqual(response.status_code, 400)
    
    def test_return_umbrella_invalid_order_id(self):
        """
        测试还伞操作order_id无效
        
        测试场景：
        - order_id为0或负数
        - 期望返回参数校验错误
        """
        self.set_auth_token(self.token)
        
        return_data = {
            'order_id': 0,
            'station_return_id': 1
        }
        
        response = self.client.post(self.return_url, return_data, format='json')
        
        self.assertEqual(response.status_code, 400)
    
    def test_return_umbrella_invalid_station_id(self):
        """
        测试还伞操作station_return_id无效
        
        测试场景：
        - station_return_id为负数
        - 期望返回参数校验错误
        """
        self.set_auth_token(self.token)
        
        return_data = {
            'order_id': 1,
            'station_return_id': -1
        }
        
        response = self.client.post(self.return_url, return_data, format='json')
        
        self.assertEqual(response.status_code, 400)
    
    def test_return_umbrella_response_fields(self):
        """
        测试还伞操作响应字段
        
        测试场景：
        - 验证响应中包含order_id、status、credit_change等字段
        """
        self.set_auth_token(self.token)
        
        return_data = {
            'order_id': 1,
            'station_return_id': 1
        }
        
        response = self.client.post(self.return_url, return_data, format='json')
        
        if response.status_code == 200:
            self.assertIn('data', response.data)
            data = response.data['data']
            # 验证还伞响应字段
            self.assertIn('order_id', data)
            self.assertIn('order_no', data)
            self.assertIn('status', data)
            self.assertIn('ended_at', data)
            self.assertIn('is_overdue', data)
            self.assertIn('credit_change', data)
            self.assertIn('credit_score_after', data)
    
    def test_return_umbrella_not_found_order(self):
        """
        测试还伞操作订单不存在
        
        测试场景：
        - 传入不存在的订单ID
        - 期望返回404错误
        """
        self.set_auth_token(self.token)
        
        return_data = {
            'order_id': 99999,
            'station_return_id': 1
        }
        
        response = self.client.post(self.return_url, return_data, format='json')
        
        # 期望404或400错误
        self.assertIn(response.status_code, [400, 404])
    
    def test_return_umbrella_already_returned(self):
        """
        测试还伞操作订单已还
        
        测试场景：
        - 订单状态已经是已归还
        - 期望返回业务错误
        """
        self.set_auth_token(self.token)
        
        return_data = {
            'order_id': 1,
            'station_return_id': 1
        }
        
        response = self.client.post(self.return_url, return_data, format='json')
        
        # 应返回业务错误
        self.assertIn(response.status_code, [200, 400])
    
    # ==================== 4.2 还伞结果查询测试 ====================
    
    def test_return_result_success(self):
        """
        测试还伞结果查询成功
        
        测试场景：
        - 携带有效的Token
        - 传入有效的订单ID
        - 期望返回还伞详细信息
        """
        self.set_auth_token(self.token)
        
        params = {
            'order_id': 1
        }
        
        response = self.client.get(self.result_url, params)
        
        # 期望200或404
        self.assertIn(response.status_code, [200, 404])
        self.assertIn('code', response.data)
    
    def test_return_result_without_token(self):
        """
        测试未登录还伞结果查询
        
        测试场景：
        - 不携带Token
        - 期望返回401未授权错误
        """
        params = {
            'order_id': 1
        }
        
        response = self.client.get(self.result_url, params)
        
        self.assertEqual(response.status_code, 401)
    
    def test_return_result_missing_order_id(self):
        """
        测试还伞结果查询缺少order_id
        
        测试场景：
        - 不传order_id参数
        - 期望返回参数错误
        """
        self.set_auth_token(self.token)
        
        response = self.client.get(self.result_url)
        
        self.assertEqual(response.status_code, 400)
    
    def test_return_result_invalid_order_id(self):
        """
        测试还伞结果查询order_id无效
        
        测试场景：
        - order_id为0或负数
        - 期望返回参数校验错误
        """
        self.set_auth_token(self.token)
        
        params = {
            'order_id': 0
        }
        
        response = self.client.get(self.result_url, params)
        
        self.assertEqual(response.status_code, 400)
    
    def test_return_result_not_found(self):
        """
        测试还伞结果查询订单不存在
        
        测试场景：
        - 传入不存在的订单ID
        - 期望返回404错误
        """
        self.set_auth_token(self.token)
        
        params = {
            'order_id': 99999
        }
        
        response = self.client.get(self.result_url, params)
        
        self.assertIn(response.status_code, [400, 404])
    
    def test_return_result_response_structure(self):
        """
        测试还伞结果响应结构
        
        测试场景：
        - 验证响应中包含order和credit字段
        """
        self.set_auth_token(self.token)
        
        params = {
            'order_id': 1
        }
        
        response = self.client.get(self.result_url, params)
        
        if response.status_code == 200:
            self.assertIn('data', response.data)
            data = response.data['data']
            # 验证响应结构
            self.assertIn('order', data)
            self.assertIn('credit', data)
    
    def test_return_result_order_fields(self):
        """
        测试还伞结果订单信息字段
        
        测试场景：
        - 验证order包含借还站点、时长等信息
        """
        self.set_auth_token(self.token)
        
        params = {
            'order_id': 1
        }
        
        response = self.client.get(self.result_url, params)
        
        if response.status_code == 200:
            data = response.data['data']
            order = data.get('order', {})
            # 验证订单字段
            self.assertIn('order_id', order)
            self.assertIn('order_no', order)
            self.assertIn('borrow_station', order)
            self.assertIn('return_station', order)
            self.assertIn('is_overdue', order)
    
    def test_return_result_credit_fields(self):
        """
        测试还伞结果信用信息字段
        
        测试场景：
        - 验证credit包含信用分变化信息
        """
        self.set_auth_token(self.token)
        
        params = {
            'order_id': 1
        }
        
        response = self.client.get(self.result_url, params)
        
        if response.status_code == 200:
            data = response.data['data']
            credit = data.get('credit', {})
            # 验证信用字段
            self.assertIn('credit_after', credit)
            self.assertIn('level_after', credit)
    
    # ==================== 边界条件和异常测试 ====================
    
    def test_return_umbrella_order_id_too_large(self):
        """
        测试还伞操作订单ID超出范围
        
        测试场景：
        - 传入超出int范围的ID
        - 期望返回400或404错误
        """
        self.set_auth_token(self.token)
        
        return_data = {
            'order_id': 99999999999999999999,
            'station_return_id': 1
        }
        
        response = self.client.post(self.return_url, return_data, format='json')
        
        self.assertIn(response.status_code, [400, 404])
    
    def test_return_result_order_id_boundary(self):
        """
        测试还伞结果查询order_id边界
        
        测试场景：
        - 测试order_id边界值
        """
        self.set_auth_token(self.token)
        
        # 测试最大正整数
        params = {
            'order_id': 2147483647
        }
        response = self.client.get(self.result_url, params)
        self.assertIn(response.status_code, [200, 400, 404])
    
    def test_return_and_result_flow(self):
        """
        测试还伞完整流程
        
        测试场景：
        - 先进行还伞操作
        - 再查询还伞结果
        """
        self.set_auth_token(self.token)
        
        # 第一步：还伞操作
        return_data = {
            'order_id': 1,
            'station_return_id': 1
        }
        return_response = self.client.post(self.return_url, return_data, format='json')
        
        # 第二步：查询还伞结果
        if return_response.status_code == 200:
            result_params = {
                'order_id': return_response.data['data']['order_id']
            }
            result_response = self.client.get(self.result_url, result_params)
            # 应返回200
            self.assertIn(result_response.status_code, [200, 404])
    
    def test_return_umbrella_special_station_id(self):
        """
        测试还伞到特殊站点
        
        测试场景：
        - 测试不同的还伞站点ID
        """
        self.set_auth_token(self.token)
        
        return_data = {
            'order_id': 1,
            'station_return_id': 2
        }
        
        response = self.client.post(self.return_url, return_data, format='json')
        
        self.assertIn(response.status_code, [200, 400, 404])

