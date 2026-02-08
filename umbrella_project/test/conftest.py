# -*- coding: utf-8 -*-
"""
pytest fixtures和测试配置
"""
import os
import sys
import pytest
from datetime import datetime, timedelta, timezone
import jwt

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import django
import os
# 设置Django环境变量
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'umbrella.settings')

# 设置异常处理器
from core.exceptions import setup_exception_handler
setup_exception_handler()

django.setup()
from rest_framework.test import APIClient


@pytest.fixture(scope='session')
def django_db_setup():
    """数据库配置"""
    pass


@pytest.fixture
def api_client():
    """
    API测试客户端
    
    Yields:
        APIClient: Django REST Framework测试客户端
    """
    client = APIClient()
    yield client


@pytest.fixture
def authenticated_client(api_client):
    """
    已认证的API客户端
    
    Yields:
        APIClient: 带有测试Token的客户端
    """
    token = generate_test_token()
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
    yield api_client
    api_client.credentials()


@pytest.fixture
def test_user_data():
    """
    测试用户数据
    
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


@pytest.fixture
def test_token(test_user_data):
    """
    测试Token
    
    Args:
        test_user_data: 测试用户数据
        
    Returns:
        str: JWT Token
    """
    return generate_test_token(
        user_id=test_user_data['id'],
        openid=test_user_data['openid']
    )


@pytest.fixture
def expired_token(test_user_data):
    """
    过期Token
    
    Args:
        test_user_data: 测试用户数据
        
    Returns:
        str: 已过期的JWT Token
    """
    jwt_secret = os.getenv('JWT_SECRET_KEY', 'django-insecure-br%fr7^pdlf31+h^c0@ap8@=f=xa6ufejn0rgw@r^^_nd0!vr$')
    payload = {
        "sub": str(test_user_data['id']),
        "openid": test_user_data['openid'],
        "iat": datetime.now(timezone.utc) - timedelta(hours=48),
        "exp": datetime.now(timezone.utc) - timedelta(hours=24),
        "jti": str(datetime.now().timestamp())
    }
    return jwt.encode(payload, jwt_secret, algorithm='HS256')


@pytest.fixture
def invalid_token():
    """
    无效Token
    
    Returns:
        str: 无效的JWT Token
    """
    return 'invalid_token_string'


def generate_test_token(user_id: int = 1, openid: str = 'test_openid') -> str:
    """
    生成测试Token
    
    Args:
        user_id: 用户ID
        openid: 微信openid
        
    Returns:
        str: JWT Token
    """
    jwt_secret = os.getenv('JWT_SECRET_KEY', 'django-insecure-br%fr7^pdlf31+h^c0@ap8@=f=xa6ufejn0rgw@r^^_nd0!vr$')
    payload = {
        "sub": str(user_id),
        "openid": openid,
        "iat": datetime.now(timezone.utc),
        "exp": datetime.now(timezone.utc) + timedelta(hours=24),
        "jti": str(datetime.now().timestamp())
    }
    return jwt.encode(payload, jwt_secret, algorithm='HS256')


@pytest.fixture
def sample_station_data():
    """
    样例站点数据
    
    Returns:
        dict: 站点数据字典
    """
    return {
        'name': f'测试站点_{datetime.now().strftime("%Y%m%d%H%M%S")}',
        'latitude': 31.230390,
        'longitude': 121.473701,
        'level': 'A',
        'status': 'NORMAL',
        'address': '上海市浦东新区陆家嘴环路',
        'contact': '13800138000',
    }


@pytest.fixture
def sample_umbrella_data():
    """
    样例雨伞数据
    
    Returns:
        dict: 雨伞数据字典
    """
    return {
        'code': f'UMB{datetime.now().strftime("%Y%m%d%H%M%S%f")}',
        'status': 'AVAILABLE',
        'station_id': None,
        'total_rentals': 0,
    }


@pytest.fixture
def sample_order_data():
    """
    样例订单数据
    
    Returns:
        dict: 订单数据字典
    """
    return {
        'order_no': f'ORD{datetime.now().strftime("%Y%m%d%H%M%S%f")}',
        'status': 'RENTING',
        'started_at': datetime.now(),
        'is_overdue': False,
    }

