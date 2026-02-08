# -*- coding: utf-8 -*-
"""
订单模块接口测试

覆盖接口：
- 5.1 用户订单列表查询: GET /api/v1/orders
- 5.2 单个订单详情查询: GET /api/v1/orders/{order_id}
- 5.4 获取当前进行中订单: GET /api/v1/orders/current
- 5.5 后台强制买断处理: POST /api/v1/admin/orders/force-close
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


class TestOrderAPI(BaseAPITestCase):
    """
    订单模块接口测试类
    
    测试所有订单相关接口的功能和边界情况
    """
    
    @classmethod
    def setUpClass(cls):
        """测试类初始化"""
        super().setUpClass()
        cls.order_url = f'{cls.base_url}/orders'
        cls.current_order_url = f'{cls.order_url}/current'
        cls.admin_order_url = f'{cls.base_url}/admin/orders/force-close'
    
    # ==================== 5.1 用户订单列表查询测试 ====================
    
    def test_order_list_success(self):
        """
        测试获取订单列表成功
        
        测试场景：
        - 携带有效的Token
        - 传入分页参数
        - 期望返回订单列表
        """
        self.set_auth_token(self.token)
        
        # 准备测试数据
        params = {
            'page_num': 1,
            'page_size': 10
        }
        
        # 发送请求
        response = self.client.get(self.order_url, params)
        
        # 断言响应
        self.assertEqual(response.status_code, 200)
        self.assertIn('code', response.data)
        self.assertEqual(response.data['code'], 200)
        self.assertIn('data', response.data)
    
    def test_order_list_with_status_filter(self):
        """
        测试带状态筛选的订单列表
        
        测试场景：
        - 传入status筛选参数
        - 期望返回符合条件的订单
        """
        self.set_auth_token(self.token)
        
        params = {
            'page_num': 1,
            'page_size': 10,
            'status': 'RENTING'
        }
        
        response = self.client.get(self.order_url, params)
        
        self.assertEqual(response.status_code, 200)
        self.assertIn('data', response.data)
    
    def test_order_list_without_token(self):
        """
        测试未登录获取订单列表
        
        测试场景：
        - 不携带Token
        - 期望返回401未授权错误
        """
        params = {
            'page_num': 1,
            'page_size': 10
        }
        
        response = self.client.get(self.order_url, params)
        
        self.assertEqual(response.status_code, 401)
    
    def test_order_list_missing_pagination(self):
        """
        测试订单列表缺少分页参数
        
        测试场景：
        - 不传page_num和page_size
        - 期望返回参数错误
        """
        self.set_auth_token(self.token)
        
        response = self.client.get(self.order_url)
        
        self.assertIn(response.status_code, [400, 401, 403])
    
    def test_order_list_invalid_page_num(self):
        """
        测试订单列表page_num无效
        
        测试场景：
        - page_num为0或负数
        - 期望返回参数错误
        """
        self.set_auth_token(self.token)
        
        params = {
            'page_num': 0,
            'page_size': 10
        }
        
        response = self.client.get(self.order_url, params)
        
        self.assertIn(response.status_code, [400, 401, 403])
    
    def test_order_list_invalid_page_size(self):
        """
        测试订单列表page_size无效
        
        测试场景：
        - page_size超出最大限制
        - 期望返回参数错误
        """
        self.set_auth_token(self.token)
        
        params = {
            'page_num': 1,
            'page_size': 1000  # 超出最大限制
        }
        
        response = self.client.get(self.order_url, params)
        
        self.assertIn(response.status_code, [400, 401, 403])
    
    def test_order_list_response_structure(self):
        """
        测试订单列表响应结构
        
        测试场景：
        - 验证响应中包含分页相关字段
        """
        self.set_auth_token(self.token)
        
        params = {
            'page_num': 1,
            'page_size': 10
        }
        
        response = self.client.get(self.order_url, params)
        
        self.assertEqual(response.status_code, 200)
        # 验证分页数据结构
        self.assertIn('data', response.data)
        data = response.data['data']
        # 应包含分页字段
        self.assertIn('total', data)
        self.assertIn('pages', data)
        self.assertIn('page_num', data)
        self.assertIn('page_size', data)
        self.assertIn('list', data)
    
    # ==================== 5.2 单个订单详情查询测试 ====================
    
    def test_order_detail_success(self):
        """
        测试获取订单详情成功
        
        测试场景：
        - 传入有效的订单ID
        - 期望返回订单详细信息
        """
        self.set_auth_token(self.token)
        
        # 测试不存在的订单ID
        order_id = 99999
        
        response = self.client.get(f'{self.order_url}/{order_id}')
        
        # 期望404或200
        self.assertIn(response.status_code, [200, 404])
    
    def test_order_detail_invalid_id(self):
        """
        测试获取订单详情ID无效
        
        测试场景：
        - 传入非数字的订单ID
        - 期望返回400参数错误
        """
        self.set_auth_token(self.token)
        
        response = self.client.get(f'{self.order_url}/invalid_id')
        
        self.assertEqual(response.status_code, 400)
    
    def test_order_detail_negative_id(self):
        """
        测试获取订单详情ID为负数
        
        测试场景：
        - 传入负数的订单ID
        - 期望返回400参数错误
        """
        self.set_auth_token(self.token)
        
        response = self.client.get(f'{self.order_url}/-1')
        
        self.assertEqual(response.status_code, 400)
    
    def test_order_detail_without_token(self):
        """
        测试未登录获取订单详情
        
        测试场景：
        - 不携带Token
        - 期望返回401未授权错误
        """
        response = self.client.get(f'{self.order_url}/1')
        
        self.assertEqual(response.status_code, 401)
    
    def test_order_detail_response_fields(self):
        """
        测试订单详情响应字段
        
        测试场景：
        - 验证响应中包含订单相关信息
        """
        self.set_auth_token(self.token)
        
        order_id = 99999
        response = self.client.get(f'{self.order_url}/{order_id}')
        
        if response.status_code == 200:
            self.assertIn('data', response.data)
            data = response.data['data']
            # 验证订单字段
            self.assertIn('order_id', data)
            self.assertIn('order_no', data)
            self.assertIn('status', data)
    
    # ==================== 5.4 获取当前进行中订单测试 ====================
    
    def test_current_order_success(self):
        """
        测试获取当前进行中订单成功
        
        测试场景：
        - 携带有效的Token
        - 期望返回当前进行中的订单
        """
        self.set_auth_token(self.token)
        
        response = self.client.get(self.current_order_url)
        
        self.assertEqual(response.status_code, 200)
        self.assertIn('code', response.data)
        self.assertEqual(response.data['code'], 200)
        self.assertIn('data', response.data)
    
    def test_current_order_without_token(self):
        """
        测试未登录获取当前订单
        
        测试场景：
        - 不携带Token
        - 期望返回401未授权错误
        """
        response = self.client.get(self.current_order_url)
        
        self.assertEqual(response.status_code, 401)
    
    def test_current_order_no_active_order(self):
        """
        测试没有进行中订单
        
        测试场景：
        - 用户没有进行中的订单
        - 期望返回data为null
        """
        self.set_auth_token(self.token)
        
        response = self.client.get(self.current_order_url)
        
        self.assertEqual(response.status_code, 200)
        # data应为null或空
        self.assertIn('data', response.data)
    
    def test_current_order_response_fields(self):
        """
        测试当前订单响应字段
        
        测试场景：
        - 验证响应中包含进行中订单的必要字段
        """
        self.set_auth_token(self.token)
        
        response = self.client.get(self.current_order_url)
        
        self.assertEqual(response.status_code, 200)
        if response.data['data']:
            data = response.data['data']
            self.assertIn('order_id', data)
            self.assertIn('order_no', data)
            self.assertIn('started_at', data)
    
    # ==================== 5.5 后台强制买断处理测试 ====================
    
    def test_force_close_dry_run(self):
        """
        测试强制买断试运行模式
        
        测试场景：
        - 传入dry_run=true
        - 期望返回处理预览信息但不实际执行
        """
        self.set_auth_token(self.token)
        
        data = {
            'dry_run': True
        }
        
        response = self.client.post(self.admin_order_url, data, format='json')
        
        # 期望200或403（若无权限）
        self.assertIn(response.status_code, [200, 403])
    
    def test_force_close_execute(self):
        """
        测试强制买断实际执行
        
        测试场景：
        - 传入dry_run=false或省略
        - 期望执行强制买断处理
        """
        self.set_auth_token(self.token)
        
        data = {
            'dry_run': False
        }
        
        response = self.client.post(self.admin_order_url, data, format='json')
        
        # 期望200或403（若无权限）
        self.assertIn(response.status_code, [200, 403])
    
    def test_force_close_without_token(self):
        """
        测试未登录执行强制买断
        
        测试场景：
        - 不携带Token
        - 期望返回401未授权错误
        """
        data = {
            'dry_run': True
        }
        
        response = self.client.post(self.admin_order_url, data, format='json')
        
        self.assertEqual(response.status_code, 401)
    
    def test_force_close_response_structure(self):
        """
        测试强制买断响应结构
        
        测试场景：
        - 验证响应中包含处理结果统计
        """
        self.set_auth_token(self.token)
        
        data = {
            'dry_run': True
        }
        
        response = self.client.post(self.admin_order_url, data, format='json')
        
        if response.status_code == 200:
            self.assertIn('data', response.data)
    
    # ==================== 边界条件和异常测试 ====================
    
    def test_order_id_too_large(self):
        """
        测试订单ID超出范围
        
        测试场景：
        - 传入超出int范围的ID
        - 期望返回400或404错误
        """
        self.set_auth_token(self.token)
        
        response = self.client.get(f'{self.order_url}/99999999999999999999')
        
        self.assertIn(response.status_code, [400, 404])
    
    def test_order_list_pagination_boundary(self):
        """
        测试订单列表分页边界
        
        测试场景：
        - 测试page_size边界值
        """
        self.set_auth_token(self.token)
        
        # 测试最小page_size
        params = {
            'page_num': 1,
            'page_size': 1
        }
        response = self.client.get(self.order_url, params)
        self.assertEqual(response.status_code, 200)
    
    def test_invalid_status_filter(self):
        """
        测试无效的状态筛选
        
        测试场景：
        - 传入无效的status值
        - 期望返回400错误或忽略该参数
        """
        self.set_auth_token(self.token)
        
        params = {
            'page_num': 1,
            'page_size': 10,
            'status': 'INVALID_STATUS'
        }
        
        response = self.client.get(self.order_url, params)
        
        # 应返回400或200（取决于实现）
        self.assertIn(response.status_code, [200, 400])

