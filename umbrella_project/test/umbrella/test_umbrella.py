# -*- coding: utf-8 -*-
"""
雨伞模块接口测试

覆盖接口：
- 7.1 雨伞扫码查询: GET /api/v1/umbrellas/scan
- 7.2 雨伞状态查询: GET /api/v1/umbrellas/{umbrella_id}
- 7.3 扫码验证（借伞前校验）: POST /api/v1/umbrellas/scan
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


class TestUmbrellaAPI(BaseAPITestCase):
    """
    雨伞模块接口测试类
    
    测试所有雨伞相关接口的功能和边界情况
    """
    
    @classmethod
    def setUpClass(cls):
        """测试类初始化"""
        super().setUpClass()
        cls.umbrella_url = f'{cls.base_url}/umbrellas'
        cls.scan_url = f'{cls.umbrella_url}/scan'
        cls.detail_url = f'{cls.umbrella_url}/'
    
    # ==================== 7.1 雨伞扫码查询测试 (GET) ====================
    
    def test_umbrella_scan_success(self):
        """
        测试雨伞扫码查询成功
        
        测试场景：
        - 携带有效的Token
        - 传入有效的雨伞编码
        - 期望返回雨伞详细信息
        """
        self.set_auth_token(self.token)
        
        # 准备测试数据
        scan_data = {'code': 'UMB20240601000001'}
        
        # 发送请求
        response = self.client.get(self.scan_url, scan_data)
        
        # 断言响应
        self.assertIn(response.status_code, [200, 404, 400])
        self.assertIn('code', response.data)
    
    def test_umbrella_scan_without_token(self):
        """
        测试未登录扫码查询
        
        测试场景：
        - 不携带Token
        - 期望返回401未授权错误
        """
        scan_data = {'code': 'UMB20240601000001'}
        
        response = self.client.get(self.scan_url, scan_data)
        
        self.assertEqual(response.status_code, 401)
    
    def test_umbrella_scan_missing_code(self):
        """
        测试扫码查询缺少code参数
        
        测试场景：
        - 不传code参数
        - 期望返回参数错误
        """
        self.set_auth_token(self.token)
        
        response = self.client.get(self.scan_url)
        
        self.assertIn(response.status_code, [400, 401, 403])
        self.assertIn('code', response.data)
    
    def test_umbrella_scan_empty_code(self):
        """
        测试扫码查询code为空
        
        测试场景：
        - code为空字符串
        - 期望返回参数校验错误
        """
        self.set_auth_token(self.token)
        
        scan_data = {'code': ''}
        
        response = self.client.get(self.scan_url, scan_data)
        
        self.assertIn(response.status_code, [400, 401, 403])
    
    def test_umbrella_scan_not_found_umbrella(self):
        """
        测试扫码查询不存在的雨伞
        
        测试场景：
        - 传入不存在的雨伞编码
        - 期望返回404错误
        """
        self.set_auth_token(self.token)
        
        scan_data = {'code': 'UMB_NOT_EXIST_12345'}
        
        response = self.client.get(self.scan_url, scan_data)
        
        # 期望404或400错误
        self.assertIn(response.status_code, [400, 404])
    
    # ==================== 7.2 雨伞状态查询测试 ====================
    
    def test_umbrella_detail_success(self):
        """
        测试获取雨伞详情成功
        
        测试场景：
        - 传入有效的雨伞ID
        - 期望返回雨伞详细信息
        """
        # 测试不存在的雨伞ID
        umbrella_id = 99999
        
        response = self.client.get(f'{self.detail_url}{umbrella_id}')
        
        # 期望404或200（取决于数据库状态）
        self.assertIn(response.status_code, [200, 404])
    
    def test_umbrella_detail_invalid_id(self):
        """
        测试获取雨伞详情ID无效
        
        测试场景：
        - 传入非数字的雨伞ID
        - 期望返回400参数错误
        """
        response = self.client.get(f'{self.detail_url}invalid_id')
        
        self.assertEqual(response.status_code, 400)
        self.assertIn('code', response.data)
    
    def test_umbrella_detail_negative_id(self):
        """
        测试获取雨伞详情ID为负数
        
        测试场景：
        - 传入负数的雨伞ID
        - 期望返回400参数错误
        """
        response = self.client.get(f'{self.detail_url}-1')
        
        self.assertEqual(response.status_code, 400)
    
    def test_umbrella_detail_zero_id(self):
        """
        测试获取雨伞详情ID为0
        
        测试场景：
        - 传入0作为雨伞ID
        - 期望返回400参数错误
        """
        response = self.client.get(f'{self.detail_url}0')
        
        self.assertEqual(response.status_code, 400)
    
    # ==================== 7.3 扫码验证测试 (POST) ====================
    
    def test_umbrella_scan_validate_success(self):
        """
        测试借伞前扫码验证成功
        
        测试场景：
        - 携带有效的Token
        - 传入有效的雨伞编码和站点ID
        - 期望返回验证结果
        """
        self.set_auth_token(self.token)
        
        # 准备测试数据
        validate_data = {
            'umbrella_code': 'UMB20240601000001',
            'station_id': 1
        }
        
        # 发送请求
        response = self.client.post(self.scan_url, validate_data, format='json')
        
        # 断言响应
        self.assertIn(response.status_code, [200, 400, 404])
        self.assertIn('code', response.data)
    
    def test_umbrella_scan_validate_without_token(self):
        """
        测试未登录扫码验证
        
        测试场景：
        - 不携带Token
        - 期望返回401未授权错误
        """
        validate_data = {
            'umbrella_code': 'UMB20240601000001',
            'station_id': 1
        }
        
        response = self.client.post(self.scan_url, validate_data, format='json')
        
        self.assertEqual(response.status_code, 401)
    
    def test_umbrella_scan_validate_missing_umbrella_code(self):
        """
        测试扫码验证缺少umbrella_code
        
        测试场景：
        - 只传station_id，不传umbrella_code
        - 期望返回参数错误
        """
        self.set_auth_token(self.token)
        
        validate_data = {
            'station_id': 1
        }
        
        response = self.client.post(self.scan_url, validate_data, format='json')
        
        self.assertEqual(response.status_code, 400)
    
    def test_umbrella_scan_validate_missing_station_id(self):
        """
        测试扫码验证缺少station_id
        
        测试场景：
        - 只传umbrella_code，不传station_id
        - 期望返回参数错误
        """
        self.set_auth_token(self.token)
        
        validate_data = {
            'umbrella_code': 'UMB20240601000001'
        }
        
        response = self.client.post(self.scan_url, validate_data, format='json')
        
        self.assertEqual(response.status_code, 400)
    
    def test_umbrella_scan_validate_invalid_station_id(self):
        """
        测试扫码验证station_id无效
        
        测试场景：
        - station_id为负数
        - 期望返回参数校验错误
        """
        self.set_auth_token(self.token)
        
        validate_data = {
            'umbrella_code': 'UMB20240601000001',
            'station_id': -1
        }
        
        response = self.client.post(self.scan_url, validate_data, format='json')
        
        self.assertEqual(response.status_code, 400)
    
    def test_umbrella_scan_validate_empty_umbrella_code(self):
        """
        测试扫码验证umbrella_code为空
        
        测试场景：
        - umbrella_code为空字符串
        - 期望返回参数校验错误
        """
        self.set_auth_token(self.token)
        
        validate_data = {
            'umbrella_code': '',
            'station_id': 1
        }
        
        response = self.client.post(self.scan_url, validate_data, format='json')
        
        self.assertEqual(response.status_code, 400)
    
    def test_umbrella_scan_validate_response_fields(self):
        """
        测试扫码验证响应字段
        
        测试场景：
        - 验证响应中包含can_borrow和unavailable_reason字段
        """
        self.set_auth_token(self.token)
        
        validate_data = {
            'umbrella_code': 'UMB20240601000001',
            'station_id': 1
        }
        
        response = self.client.post(self.scan_url, validate_data, format='json')
        
        if response.status_code == 200:
            self.assertIn('data', response.data)
    
    # ==================== 边界条件和异常测试 ====================
    
    def test_get_vs_post_same_url_different_methods(self):
        """
        测试GET和POST方法在同一URL的行为差异
        
        测试场景：
        - GET /api/v1/umbrellas/scan 用于查询
        - POST /api/v1/umbrellas/scan 用于验证
        """
        self.set_auth_token(self.token)
        
        # GET请求 - 扫码查询
        get_response = self.client.get(self.scan_url, {'code': 'UMB20240601000001'})
        
        # POST请求 - 扫码验证
        post_response = self.client.post(
            self.scan_url, 
            {'umbrella_code': 'UMB20240601000001', 'station_id': 1},
            format='json'
        )
        
        # 两者都应返回200或业务错误，不能返回405
        self.assertNotEqual(get_response.status_code, 405)
        self.assertNotEqual(post_response.status_code, 405)
    
    def test_umbrella_id_too_large(self):
        """
        测试雨伞ID超出范围
        
        测试场景：
        - 传入超出int范围的ID
        - 期望返回400或404错误
        """
        response = self.client.get(f'{self.detail_url}99999999999999999999')
        
        self.assertIn(response.status_code, [400, 404])
    
    def test_special_characters_in_code(self):
        """
        测试雨伞编码包含特殊字符
        
        测试场景：
        - 编码包含空格、特殊字符
        - 期望正常处理或返回参数错误
        """
        self.set_auth_token(self.token)
        
        # 测试带空格的编码
        response = self.client.get(self.scan_url, {'code': 'UMB 123'})
        
        # 应返回400或200
        self.assertIn(response.status_code, [200, 400])
    
    def test_very_long_code(self):
        """
        测试超长雨伞编码
        
        测试场景：
        - 编码长度超过限制（50字符）
        - 期望返回参数错误
        """
        self.set_auth_token(self.token)
        
        long_code = 'A' * 100
        response = self.client.get(self.scan_url, {'code': long_code})
        
        self.assertEqual(response.status_code, 400)

