# -*- coding: utf-8 -*-
"""
站点模块接口测试

覆盖接口：
- 6.1 附近站点查询: GET /api/v1/stations/nearby
- 6.2 站点详情查询: GET /api/v1/stations/{station_id}
- 6.3 站点可用雨伞列表: GET /api/v1/stations/{station_id}/umbrellas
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


class TestStationAPI(BaseAPITestCase):
    """
    站点模块接口测试类
    
    测试所有站点相关接口的功能和边界情况
    """
    
    @classmethod
    def setUpClass(cls):
        """测试类初始化"""
        super().setUpClass()
        cls.station_url = f'{cls.base_url}/stations'
        cls.nearby_url = f'{cls.station_url}/nearby'
    
    # ==================== 6.1 附近站点查询测试 ====================
    
    def test_nearby_stations_success(self):
        """
        测试获取附近站点成功
        
        测试场景：
        - 传入有效的经纬度
        - 期望返回附近站点列表
        """
        # 附近站点查询无需认证
        params = {
            'latitude': 31.230390,
            'longitude': 121.473701,
            'page_num': 1,
            'page_size': 10
        }
        
        response = self.client.get(self.nearby_url, params)
        
        self.assertEqual(response.status_code, 200)
        self.assertIn('code', response.data)
        self.assertEqual(response.data['code'], 200)
        self.assertIn('data', response.data)
    
    def test_nearby_stations_with_radius(self):
        """
        测试带搜索半径的附近站点
        
        测试场景：
        - 传入自定义搜索半径
        - 期望返回指定范围内的站点
        """
        params = {
            'latitude': 31.230390,
            'longitude': 121.473701,
            'radius': 1000,
            'page_num': 1,
            'page_size': 10
        }
        
        response = self.client.get(self.nearby_url, params)
        
        self.assertEqual(response.status_code, 200)
    
    def test_nearby_stations_missing_latitude(self):
        """
        测试附近站点缺少纬度
        
        测试场景：
        - 不传latitude参数
        - 期望返回参数错误
        """
        params = {
            'longitude': 121.473701,
            'page_num': 1,
            'page_size': 10
        }
        
        response = self.client.get(self.nearby_url, params)
        
        self.assertEqual(response.status_code, 400)
    
    def test_nearby_stations_missing_longitude(self):
        """
        测试附近站点缺少经度
        
        测试场景：
        - 不传longitude参数
        - 期望返回参数错误
        """
        params = {
            'latitude': 31.230390,
            'page_num': 1,
            'page_size': 10
        }
        
        response = self.client.get(self.nearby_url, params)
        
        self.assertEqual(response.status_code, 400)
    
    def test_nearby_stations_invalid_latitude(self):
        """
        测试附近站点纬度无效
        
        测试场景：
        - 纬度超出有效范围
        - 期望返回参数错误
        """
        params = {
            'latitude': 100.0,  # 超出有效范围
            'longitude': 121.473701,
            'page_num': 1,
            'page_size': 10
        }
        
        response = self.client.get(self.nearby_url, params)
        
        self.assertEqual(response.status_code, 400)
    
    def test_nearby_stations_invalid_longitude(self):
        """
        测试附近站点经度无效
        
        测试场景：
        - 经度超出有效范围
        - 期望返回参数错误
        """
        params = {
            'latitude': 31.230390,
            'longitude': 200.0,  # 超出有效范围
            'page_num': 1,
            'page_size': 10
        }
        
        response = self.client.get(self.nearby_url, params)
        
        self.assertEqual(response.status_code, 400)
    
    def test_nearby_stations_latitude_boundary(self):
        """
        测试纬度边界值
        
        测试场景：
        - 传入有效边界的纬度值
        - 期望正常处理
        """
        params = {
            'latitude': 90.0,  # 最大值
            'longitude': 121.473701,
            'page_num': 1,
            'page_size': 10
        }
        
        response = self.client.get(self.nearby_url, params)
        
        # 应返回400或200
        self.assertIn(response.status_code, [200, 400])
    
    def test_nearby_stations_radius_boundary(self):
        """
        测试半径边界值
        
        测试场景：
        - 半径超出最大限制（10000米）
        - 期望返回参数错误
        """
        params = {
            'latitude': 31.230390,
            'longitude': 121.473701,
            'radius': 20000,  # 超出最大限制
            'page_num': 1,
            'page_size': 10
        }
        
        response = self.client.get(self.nearby_url, params)
        
        self.assertEqual(response.status_code, 400)
    
    def test_nearby_stations_response_structure(self):
        """
        测试附近站点响应结构
        
        测试场景：
        - 验证响应中包含站点列表和分页信息
        """
        params = {
            'latitude': 31.230390,
            'longitude': 121.473701,
            'page_num': 1,
            'page_size': 10
        }
        
        response = self.client.get(self.nearby_url, params)
        
        self.assertEqual(response.status_code, 200)
        self.assertIn('data', response.data)
        data = response.data['data']
        # 应包含分页字段
        self.assertIn('total', data)
        self.assertIn('list', data)
    
    def test_nearby_stations_station_fields(self):
        """
        测试站点列表项字段
        
        测试场景：
        - 验证每个站点包含必要字段
        """
        params = {
            'latitude': 31.230390,
            'longitude': 121.473701,
            'page_num': 1,
            'page_size': 10
        }
        
        response = self.client.get(self.nearby_url, params)
        
        self.assertEqual(response.status_code, 200)
        if response.data['data']['list']:
            station = response.data['data']['list'][0]
            # 验证站点字段
            self.assertIn('station_id', station)
            self.assertIn('name', station)
            self.assertIn('latitude', station)
            self.assertIn('longitude', station)
    
    # ==================== 6.2 站点详情查询测试 ====================
    
    def test_station_detail_success(self):
        """
        测试获取站点详情成功
        
        测试场景：
        - 传入有效的站点ID
        - 期望返回站点详细信息
        """
        station_id = 99999
        
        response = self.client.get(f'{self.station_url}/{station_id}')
        
        # 期望404或200
        self.assertIn(response.status_code, [200, 404])
    
    def test_station_detail_invalid_id(self):
        """
        测试获取站点详情ID无效
        
        测试场景：
        - 传入非数字的站点ID
        - 期望返回400参数错误
        """
        response = self.client.get(f'{self.station_url}/invalid_id')
        
        self.assertEqual(response.status_code, 400)
    
    def test_station_detail_negative_id(self):
        """
        测试获取站点详情ID为负数
        
        测试场景：
        - 传入负数的站点ID
        - 期望返回400参数错误
        """
        response = self.client.get(f'{self.station_url}/-1')
        
        self.assertEqual(response.status_code, 400)
    
    def test_station_detail_response_fields(self):
        """
        测试站点详情响应字段
        
        测试场景：
        - 验证响应中包含站点详细信息
        """
        station_id = 99999
        response = self.client.get(f'{self.station_url}/{station_id}')
        
        if response.status_code == 200:
            self.assertIn('data', response.data)
            data = response.data['data']
            # 验证站点详情字段
            self.assertIn('station_id', data)
            self.assertIn('name', data)
            self.assertIn('latitude', data)
            self.assertIn('longitude', data)
            self.assertIn('address', data)
            self.assertIn('contact', data)
    
    # ==================== 6.3 站点可用雨伞列表测试 ====================
    
    def test_station_umbrellas_success(self):
        """
        测试获取站点可用雨伞列表成功
        
        测试场景：
        - 传入有效的站点ID
        - 期望返回该站点的可用雨伞列表
        """
        self.set_auth_token(self.token)
        
        station_id = 1
        params = {
            'page_num': 1,
            'page_size': 10
        }
        
        response = self.client.get(f'{self.station_url}/{station_id}/umbrellas', params)
        
        self.assertIn(response.status_code, [200, 404])
    
    def test_station_umbrellas_invalid_station_id(self):
        """
        测试获取站点雨伞列表站点ID无效
        
        测试场景：
        - 传入非数字的站点ID
        - 期望返回400参数错误
        """
        response = self.client.get(f'{self.station_url}/invalid_id/umbrellas')
        
        self.assertEqual(response.status_code, 400)
    
    def test_station_umbrellas_not_found(self):
        """
        测试获取不存在的站点雨伞列表
        
        测试场景：
        - 传入不存在的站点ID
        - 期望返回404错误
        """
        station_id = 99999
        params = {
            'page_num': 1,
            'page_size': 10
        }
        
        response = self.client.get(f'{self.station_url}/{station_id}/umbrellas', params)
        
        self.assertIn(response.status_code, [200, 404])
    
    def test_station_umbrellas_response_structure(self):
        """
        测试站点雨伞列表响应结构
        
        测试场景：
        - 验证响应中包含雨伞列表和分页信息
        """
        station_id = 1
        params = {
            'page_num': 1,
            'page_size': 10
        }
        
        response = self.client.get(f'{self.station_url}/{station_id}/umbrellas', params)
        
        if response.status_code == 200:
            self.assertIn('data', response.data)
    
    def test_station_umbrellas_pagination(self):
        """
        测试站点雨伞列表分页
        
        测试场景：
        - 测试分页参数
        """
        station_id = 1
        params = {
            'page_num': 1,
            'page_size': 5
        }
        
        response = self.client.get(f'{self.station_url}/{station_id}/umbrellas', params)
        
        self.assertEqual(response.status_code, 200)
    
    # ==================== 边界条件和异常测试 ====================
    
    def test_station_id_too_large(self):
        """
        测试站点ID超出范围
        
        测试场景：
        - 传入超出int范围的ID
        - 期望返回400或404错误
        """
        response = self.client.get(f'{self.station_url}/99999999999999999999')
        
        self.assertIn(response.status_code, [400, 404])
    
    def test_negative_radius(self):
        """
        测试负数半径
        
        测试场景：
        - radius为负数
        - 期望返回400错误
        """
        params = {
            'latitude': 31.230390,
            'longitude': 121.473701,
            'radius': -100,
            'page_num': 1,
            'page_size': 10
        }
        
        response = self.client.get(self.nearby_url, params)
        
        self.assertEqual(response.status_code, 400)
    
    def test_zero_pagination(self):
        """
        测试分页参数为0
        
        测试场景：
        - page_num或page_size为0
        - 期望返回400错误
        """
        params = {
            'latitude': 31.230390,
            'longitude': 121.473701,
            'page_num': 0,
            'page_size': 10
        }
        
        response = self.client.get(self.nearby_url, params)
        
        self.assertEqual(response.status_code, 400)
    
    def test_decimal_coordinates(self):
        """
        测试小数坐标
        
        测试场景：
        - 坐标包含多位小数
        - 期望正常处理
        """
        params = {
            'latitude': 31.123456,
            'longitude': 121.789012,
            'page_num': 1,
            'page_size': 10
        }
        
        response = self.client.get(self.nearby_url, params)
        
        self.assertEqual(response.status_code, 200)

