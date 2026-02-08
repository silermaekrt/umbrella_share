# -*- coding: utf-8 -*-
"""
通用模块接口测试

覆盖接口：
- 8.1 信用分等级计算规则查询: GET /api/v1/rules/credit-levels
- 8.2 业务规则常量查询: GET /api/v1/rules/constants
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


class TestCommonAPI(BaseAPITestCase):
    """
    通用模块接口测试类
    
    测试所有通用相关接口的功能和边界情况
    """
    
    @classmethod
    def setUpClass(cls):
        """测试类初始化"""
        super().setUpClass()
        cls.rules_url = f'{cls.base_url}/rules'
        cls.credit_levels_url = f'{cls.rules_url}/credit-levels'
        cls.constants_url = f'{cls.rules_url}/constants'
    
    # ==================== 8.1 信用分等级计算规则查询测试 ====================
    
    def test_credit_levels_success(self):
        """
        测试获取信用等级规则成功
        
        测试场景：
        - 请求信用等级规则
        - 期望返回所有信用等级定义
        """
        response = self.client.get(self.credit_levels_url)
        
        self.assertEqual(response.status_code, 200)
        self.assertIn('code', response.data)
        self.assertEqual(response.data['code'], 200)
        self.assertIn('data', response.data)
    
    def test_credit_levels_no_auth_required(self):
        """
        测试信用等级查询无需认证
        
        测试场景：
        - 不携带Token请求
        - 期望正常返回
        """
        response = self.client.get(self.credit_levels_url)
        
        self.assertEqual(response.status_code, 200)
    
    def test_credit_levels_response_structure(self):
        """
        测试信用等级响应结构
        
        测试场景：
        - 验证响应中包含等级列表
        """
        response = self.client.get(self.credit_levels_url)
        
        self.assertEqual(response.status_code, 200)
        self.assertIn('data', response.data)
        data = response.data['data']
        # data应该是等级列表
        self.assertIsInstance(data, list)
    
    def test_credit_levels_contains_all_levels(self):
        """
        测试信用等级包含所有等级
        
        测试场景：
        - 验证响应包含EXCELLENT、GOOD、NORMAL、WARNING、FROZEN等级
        """
        response = self.client.get(self.credit_levels_url)
        
        self.assertEqual(response.status_code, 200)
        data = response.data['data']
        
        if isinstance(data, list) and len(data) > 0:
            levels = [item.get('level') for item in data]
            # 验证包含常见等级
            expected_levels = ['EXCELLENT', 'GOOD', 'NORMAL', 'WARNING', 'FROZEN']
            for level in expected_levels:
                self.assertIn(level, levels, f'缺少{level}等级')
    
    def test_credit_levels_level_fields(self):
        """
        测试信用等级项字段
        
        测试场景：
        - 验证每个等级包含必要字段
        """
        response = self.client.get(self.credit_levels_url)
        
        self.assertEqual(response.status_code, 200)
        data = response.data['data']
        
        if isinstance(data, list) and len(data) > 0:
            level = data[0]
            # 验证等级字段
            self.assertIn('level', level)
            self.assertIn('min_score', level)
            self.assertIn('max_score', level)
            self.assertIn('description', level)
            self.assertIn('benefits', level)
    
    def test_credit_levels_score_range(self):
        """
        测试信用等级分数范围
        
        测试场景：
        - 验证分数范围的逻辑正确性
        """
        response = self.client.get(self.credit_levels_url)
        
        self.assertEqual(response.status_code, 200)
        data = response.data['data']
        
        if isinstance(data, list) and len(data) > 0:
            # 验证分数范围
            for level in data:
                self.assertLessEqual(
                    level['min_score'], 
                    level['max_score'],
                    f"{level['level']}的min_score应小于等于max_score"
                )
    
    def test_credit_levels_benefits_format(self):
        """
        测试信用等级权益格式
        
        测试场景：
        - 验证benefits是字符串列表
        """
        response = self.client.get(self.credit_levels_url)
        
        self.assertEqual(response.status_code, 200)
        data = response.data['data']
        
        if isinstance(data, list) and len(data) > 0:
            level = data[0]
            if 'benefits' in level:
                self.assertIsInstance(level['benefits'], list)
                # 验证每个权益是字符串
                for benefit in level['benefits']:
                    self.assertIsInstance(benefit, str)
    
    # ==================== 8.2 业务规则常量查询测试 ====================
    
    def test_business_constants_success(self):
        """
        测试获取业务常量成功
        
        测试场景：
        - 请求业务规则常量
        - 期望返回所有常量定义
        """
        response = self.client.get(self.constants_url)
        
        self.assertEqual(response.status_code, 200)
        self.assertIn('code', response.data)
        self.assertEqual(response.data['code'], 200)
        self.assertIn('data', response.data)
    
    def test_business_constants_no_auth_required(self):
        """
        测试业务常量查询无需认证
        
        测试场景：
        - 不携带Token请求
        - 期望正常返回
        """
        response = self.client.get(self.constants_url)
        
        self.assertEqual(response.status_code, 200)
    
    def test_business_constants_response_structure(self):
        """
        测试业务常量响应结构
        
        测试场景：
        - 验证响应中包含credit和order分类
        """
        response = self.client.get(self.constants_url)
        
        self.assertEqual(response.status_code, 200)
        self.assertIn('data', response.data)
        data = response.data['data']
        # 验证数据结构
        self.assertIn('credit', data)
        self.assertIn('order', data)
    
    def test_business_constants_credit_fields(self):
        """
        测试信用相关常量字段
        
        测试场景：
        - 验证credit分类包含必要字段
        """
        response = self.client.get(self.constants_url)
        
        self.assertEqual(response.status_code, 200)
        data = response.data['data']
        credit = data.get('credit', {})
        
        # 验证信用常量字段
        self.assertIn('initial_score', credit)
        self.assertIn('min_borrow_score', credit)
        self.assertIn('max_score', credit)
        self.assertIn('on_time_return_bonus', credit)
        self.assertIn('milestone_bonus', credit)
        self.assertIn('consecutive_bonus', credit)
        self.assertIn('overdue_24h_deduct', credit)
        self.assertIn('overdue_24h_plus_deduct', credit)
        self.assertIn('not_return_deduct', credit)
    
    def test_business_constants_order_fields(self):
        """
        测试订单相关常量字段
        
        测试场景：
        - 验证order分类包含必要字段
        """
        response = self.client.get(self.constants_url)
        
        self.assertEqual(response.status_code, 200)
        data = response.data['data']
        order = data.get('order', {})
        
        # 验证订单常量字段
        self.assertIn('overdue_threshold_hours', order)
        self.assertIn('force_close_days', order)
        self.assertIn('check_interval_minutes', order)
    
    def test_business_constants_value_types(self):
        """
        测试业务常量值类型
        
        测试场景：
        - 验证常量值类型正确
        """
        response = self.client.get(self.constants_url)
        
        self.assertEqual(response.status_code, 200)
        data = response.data['data']
        
        # 验证credit常量值类型
        credit = data.get('credit', {})
        for key, value in credit.items():
            self.assertIsInstance(value, int, f'{key}应为整数')
        
        # 验证order常量值类型
        order = data.get('order', {})
        for key, value in order.items():
            self.assertIsInstance(value, int, f'{key}应为整数')
    
    def test_business_constants_value_range(self):
        """
        测试业务常量值范围
        
        测试场景：
        - 验证常量值的逻辑正确性
        """
        response = self.client.get(self.constants_url)
        
        self.assertEqual(response.status_code, 200)
        data = response.data['data']
        
        credit = data.get('credit', {})
        order = data.get('order', {})
        
        # 验证分数范围
        self.assertGreater(credit.get('initial_score', 0), 0, '初始信用分应大于0')
        self.assertGreater(credit.get('min_borrow_score', 0), 0, '最低借伞分数应大于0')
        self.assertGreater(credit.get('max_score', 0), credit.get('initial_score', 0), '最高分应大于初始分')
        
        # 验证时间常量
        self.assertGreater(order.get('overdue_threshold_hours', 0), 0, '逾期阈值应大于0')
        self.assertGreater(order.get('force_close_days', 0), 0, '强制买断天数应大于0')
    
    # ==================== 两个接口对比测试 ====================
    
    def test_both_rules_endpoints_work(self):
        """
        测试两个规则接口都能正常工作
        
        测试场景：
        - 同时请求两个接口
        - 期望都返回200
        """
        credit_response = self.client.get(self.credit_levels_url)
        constants_response = self.client.get(self.constants_url)
        
        self.assertEqual(credit_response.status_code, 200)
        self.assertEqual(constants_response.status_code, 200)
    
    def test_both_endpoints_no_auth(self):
        """
        测试两个规则接口都无需认证
        
        测试场景：
        - 不携带Token请求
        - 期望都返回200
        """
        credit_response = self.client.get(self.credit_levels_url)
        constants_response = self.client.get(self.constants_url)
        
        self.assertEqual(credit_response.status_code, 200)
        self.assertEqual(constants_response.status_code, 200)
    
    # ==================== 边界条件测试 ====================
    
    def test_credit_levels_response_is_list(self):
        """
        测试信用等级响应是列表类型
        
        测试场景：
        - 验证data是列表
        """
        response = self.client.get(self.credit_levels_url)
        
        self.assertEqual(response.status_code, 200)
        self.assertIn('data', response.data)
        self.assertIsInstance(response.data['data'], list)
    
    def test_constants_response_is_dict(self):
        """
        测试业务常量响应是字典类型
        
        测试场景：
        - 验证data是字典
        """
        response = self.client.get(self.constants_url)
        
        self.assertEqual(response.status_code, 200)
        self.assertIn('data', response.data)
        self.assertIsInstance(response.data['data'], dict)
    
    def test_credit_levels_with_post_method(self):
        """
        测试信用等级接口不支持POST
        
        测试场景：
        - 使用POST请求
        - 期望返回405
        """
        response = self.client.post(self.credit_levels_url)
        
        self.assertEqual(response.status_code, 405)
    
    def test_constants_with_post_method(self):
        """
        测试业务常量接口不支持POST
        
        测试场景：
        - 使用POST请求
        - 期望返回405
        """
        response = self.client.post(self.constants_url)
        
        self.assertEqual(response.status_code, 405)

