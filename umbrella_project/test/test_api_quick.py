# -*- coding: utf-8 -*-
"""
接口快速测试工具 - 简单直接，一键测试所有接口
使用方法: python test_api_quick.py

特点：
- 无需写测试代码
- 自动生成测试Token
- 彩色输出，结果一目了然
- 支持所有模块接口快速验证
"""
import os
import sys
import json
import requests
from datetime import datetime, timedelta, timezone

# 配置
BASE_URL = 'http://127.0.0.1:8000/api/v1'
# JWT密钥需要与Django的JWT_SECRET_KEY环境变量一致
# 默认值应与 settings.py 中的 SECRET_KEY 默认值一致
JWT_SECRET = 'django-insecure-br%fr7^pdlf31+h^c0@ap8@=f=xa6ufejn0rgw@r^^_nd0!vr$'

# 测试用户数据
TEST_USER = {
    'id': 1,
    'openid': 'test_openid_001',
}

def generate_token():
    """生成测试Token"""
    import jwt
    payload = {
        "sub": str(TEST_USER['id']),
        "openid": TEST_USER['openid'],
        "iat": datetime.now(timezone.utc),
        "exp": datetime.now(timezone.utc) + timedelta(hours=24),
        "jti": str(datetime.now().timestamp())
    }
    return jwt.encode(payload, JWT_SECRET, algorithm='HS256')

def print_result(name, passed, message=""):
    """打印测试结果"""
    status = "✅ 通过" if passed else "❌ 失败"
    print(f"{status} | {name}")
    if message and not passed:
        print(f"      └─ {message}")

def test_nearby_stations():
    """测试附近站点查询"""
    print("\n" + "="*50)
    print("【6.1】附近站点查询")
    print("="*50)
    
    url = f"{BASE_URL}/stations/nearby"
    params = {
        'latitude': 31.230390,
        'longitude': 121.473701,
        'page_num': 1,
        'page_size': 10
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        passed = response.status_code == 200 and data.get('code') == 200
        print_result("GET /stations/nearby", passed, f"状态码: {response.status_code}, 返回: {data}")
        return passed
    except Exception as e:
        print_result("GET /stations/nearby", False, f"请求错误: {e}")
        return False

def test_station_detail():
    """测试站点详情"""
    print("\n" + "="*50)
    print("【6.2】站点详情查询")
    print("="*50)
    
    url = f"{BASE_URL}/stations/1"
    try:
        response = requests.get(url, timeout=10)
        # 404 也算通过（表示接口正常，只是站点不存在）
        passed = response.status_code in [200, 404]
        print_result("GET /stations/{id}", passed, f"状态码: {response.status_code}")
        return passed
    except Exception as e:
        print_result("GET /stations/{id}", False, f"请求错误: {e}")
        return False

def test_station_umbrellas(token):
    """测试站点可用雨伞列表"""
    print("\n" + "="*50)
    print("【6.3】站点可用雨伞列表")
    print("="*50)
    
    url = f"{BASE_URL}/stations/1/umbrellas"
    headers = {'Authorization': f'Bearer {token}'}
    try:
        response = requests.get(url, headers=headers, timeout=10)
        passed = response.status_code in [200, 404]
        print_result("GET /stations/{id}/umbrellas", passed, f"状态码: {response.status_code}")
        return passed
    except Exception as e:
        print_result("GET /stations/{id}/umbrellas", False, f"请求错误: {e}")
        return False

def test_credit_level_rules():
    """测试信用分等级规则查询"""
    print("\n" + "="*50)
    print("【8.1】信用分等级计算规则查询")
    print("="*50)
    
    url = f"{BASE_URL}/rules/credit-levels"
    try:
        response = requests.get(url, timeout=10)
        data = response.json()
        passed = response.status_code == 200 and data.get('code') == 200
        print_result("GET /rules/credit-levels", passed, f"状态码: {response.status_code}")
        return passed
    except Exception as e:
        print_result("GET /rules/credit-levels", False, f"请求错误: {e}")
        return False

def test_business_constants():
    """测试业务规则常量查询"""
    print("\n" + "="*50)
    print("【8.2】业务规则常量查询")
    print("="*50)
    
    url = f"{BASE_URL}/rules/constants"
    try:
        response = requests.get(url, timeout=10)
        data = response.json()
        passed = response.status_code == 200 and data.get('code') == 200
        print_result("GET /rules/constants", passed, f"状态码: {response.status_code}")
        return passed
    except Exception as e:
        print_result("GET /rules/constants", False, f"请求错误: {e}")
        return False

def test_order_list(token):
    """测试订单列表"""
    print("\n" + "="*50)
    print("【5.1】用户订单列表")
    print("="*50)
    
    url = f"{BASE_URL}/orders"
    headers = {'Authorization': f'Bearer {token}'}
    params = {'page_num': 1, 'page_size': 10}
    
    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        data = response.json()
        passed = response.status_code == 200 and data.get('code') == 200
        print_result("GET /orders", passed, f"状态码: {response.status_code}")
        return passed
    except Exception as e:
        print_result("GET /orders", False, f"请求错误: {e}")
        return False

def test_current_order(token):
    """测试当前订单"""
    print("\n" + "="*50)
    print("【5.4】获取当前进行中订单")
    print("="*50)
    
    url = f"{BASE_URL}/orders/current"
    headers = {'Authorization': f'Bearer {token}'}
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        data = response.json()
        passed = response.status_code == 200 and data.get('code') == 200
        print_result("GET /orders/current", passed, f"状态码: {response.status_code}")
        return passed
    except Exception as e:
        print_result("GET /orders/current", False, f"请求错误: {e}")
        return False

def test_user_info(token):
    """测试用户信息"""
    print("\n" + "="*50)
    print("【2.2】用户基础信息查询")
    print("="*50)
    
    url = f"{BASE_URL}/user/profile"
    headers = {'Authorization': f'Bearer {token}'}
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        data = response.json()
        passed = response.status_code == 200 and data.get('code') == 200
        print_result("GET /user/profile", passed, f"状态码: {response.status_code}")
        return passed
    except Exception as e:
        print_result("GET /user/profile", False, f"请求错误: {e}")
        return False

def test_user_credit(token):
    """测试信用分查询"""
    print("\n" + "="*50)
    print("【2.3】用户信用分/等级查询")
    print("="*50)
    
    url = f"{BASE_URL}/user/credit"
    headers = {'Authorization': f'Bearer {token}'}
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        data = response.json()
        passed = response.status_code == 200 and data.get('code') == 200
        print_result("GET /user/credit", passed, f"状态码: {response.status_code}")
        return passed
    except Exception as e:
        print_result("GET /user/credit", False, f"请求错误: {e}")
        return False

def test_wx_login():
    """测试微信登录"""
    print("\n" + "="*50)
    print("【2.1】微信登录/注册")
    print("="*50)
    
    url = f"{BASE_URL}/user/wx_login"
    data = {'js_code': 'test_code_12345'}
    
    try:
        response = requests.post(url, json=data, timeout=10)
        data = response.json()
        # 微信登录需要真实的 js_code，这里测试接口是否正常返回
        passed = response.status_code == 200 and 'code' in data
        print_result("POST /user/wx_login", passed, f"状态码: {response.status_code}")
        return passed
    except Exception as e:
        print_result("POST /user/wx_login", False, f"请求错误: {e}")
        return False

def test_borrow_check(token):
    """测试借伞前校验"""
    print("\n" + "="*50)
    print("【3.1】借伞前校验")
    print("="*50)
    
    url = f"{BASE_URL}/umbrellas/borrow/check"
    headers = {'Authorization': f'Bearer {token}'}
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        data = response.json()
        passed = response.status_code == 200 and data.get('code') == 200
        # 正常响应应该包含 can_borrow, reasons, user_credit, active_order
        if passed:
            result = data.get('data', {})
            print(f"  可借: {result.get('can_borrow')}")
            print(f"  信用分: {result.get('user_credit', {}).get('score')}")
            print(f"  信用等级: {result.get('user_credit', {}).get('level')}")
        print_result("GET /umbrellas/borrow/check", passed, f"状态码: {response.status_code}")
        return passed
    except Exception as e:
        print_result("GET /umbrellas/borrow/check", False, f"请求错误: {e}")
        return False

def test_borrow_create(token):
    """测试创建借伞订单"""
    print("\n" + "="*50)
    print("【3.2】创建借伞订单")
    print("="*50)
    
    url = f"{BASE_URL}/umbrellas/borrow"
    headers = {'Authorization': f'Bearer {token}'}
    data = {
        'umbrella_code': 'UMB-TEST-001',
        'station_borrow_id': 1
    }
    
    try:
        response = requests.post(url, json=data, headers=headers, timeout=10)
        data = response.json()
        passed = response.status_code == 200 and data.get('code') == 200
        if passed:
            result = data.get('data', {})
            print(f"  订单ID: {result.get('order_id')}")
            print(f"  订单号: {result.get('order_no')}")
            print(f"  雨伞编码: {result.get('umbrella_code')}")
            print(f"  状态: {result.get('status')}")
        print_result("POST /umbrellas/borrow", passed, f"状态码: {response.status_code}")
        return passed
    except Exception as e:
        print_result("POST /umbrellas/borrow", False, f"请求错误: {e}")
        return False

def test_return_umbrella(token):
    """测试还伞操作"""
    print("\n" + "="*50)
    print("【4.1】还伞操作")
    print("="*50)
    
    url = f"{BASE_URL}/umbrellas/return_"
    headers = {'Authorization': f'Bearer {token}'}
    data = {
        'order_id': 1,
        'station_return_id': 1
    }
    
    try:
        response = requests.post(url, json=data, headers=headers, timeout=10)
        data = response.json()
        passed = response.status_code == 200 and data.get('code') == 200
        if passed:
            result = data.get('data', {})
            print(f"  订单ID: {result.get('order_id')}")
            print(f"  订单号: {result.get('order_no')}")
            print(f"  状态: {result.get('status')}")
            print(f"  是否逾期: {result.get('is_overdue')}")
            print(f"  信用分变化: {result.get('credit_change')}")
        print_result("POST /umbrellas/return_", passed, f"状态码: {response.status_code}")
        return passed
    except Exception as e:
        print_result("POST /umbrellas/return_", False, f"请求错误: {e}")
        return False

def test_return_result(token):
    """测试还伞结果查询"""
    print("\n" + "="*50)
    print("【4.2】还伞结果查询")
    print("="*50)
    
    url = f"{BASE_URL}/umbrellas/return_/result"
    headers = {'Authorization': f'Bearer {token}'}
    params = {'order_id': 1}
    
    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        data = response.json()
        passed = response.status_code == 200 and data.get('code') == 200
        if passed:
            result = data.get('data', {})
            order_info = result.get('order', {})
            credit_info = result.get('credit', {})
            print(f"  订单号: {order_info.get('order_no')}")
            print(f"  借伞站点: {order_info.get('borrow_station')}")
            print(f"  还伞站点: {order_info.get('return_station')}")
            print(f"  信用分变化: {credit_info.get('change_amount')}")
            print(f"  变化原因: {credit_info.get('change_reason')}")
        print_result("GET /umbrellas/return_/result", passed, f"状态码: {response.status_code}")
        return passed
    except Exception as e:
        print_result("GET /umbrellas/return_/result", False, f"请求错误: {e}")
        return False

def test_order_detail(token):
    """测试单个订单详情查询"""
    print("\n" + "="*50)
    print("【5.2】单个订单详情查询")
    print("="*50)
    
    url = f"{BASE_URL}/orders/1"
    headers = {'Authorization': f'Bearer {token}'}
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        data = response.json()
        passed = response.status_code == 200 and data.get('code') == 200
        if passed:
            result = data.get('data', {})
            print(f"  订单ID: {result.get('order_id')}")
            print(f"  订单号: {result.get('order_no')}")
            print(f"  状态: {result.get('status')}")
            if result.get('umbrella'):
                print(f"  雨伞编码: {result.get('umbrella', {}).get('code')}")
            if result.get('borrow_station'):
                print(f"  借伞站点: {result.get('borrow_station', {}).get('name')}")
        print_result("GET /orders/{order_id}", passed, f"状态码: {response.status_code}")
        return passed
    except Exception as e:
        print_result("GET /orders/{order_id}", False, f"请求错误: {e}")
        return False

def main():
    """主测试流程"""
    print("\n" + "🔔"*25)
    print("   共享雨伞接口快速测试工具")
    print("   " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("🔔"*25 + "\n")
    
    print("📡 测试环境:", BASE_URL)
    
    # 生成Token
    token = generate_token()
    print(f"🔑 已生成测试Token\n")
    
    results = []
    
    # 测试无需登录的接口
    print("📋 测试无需登录的接口...")
    results.append(('附近站点查询', test_nearby_stations()))
    results.append(('站点详情', test_station_detail()))
    results.append(('信用分等级规则', test_credit_level_rules()))
    results.append(('业务规则常量', test_business_constants()))
    results.append(('微信登录', test_wx_login()))
    
    # 测试需要登录的接口
    print("\n📋 测试需要登录的接口...")
    results.append(('站点雨伞列表', test_station_umbrellas(token)))
    results.append(('订单列表', test_order_list(token)))
    results.append(('当前订单', test_current_order(token)))
    results.append(('用户信息', test_user_info(token)))
    results.append(('信用分查询', test_user_credit(token)))
    results.append(('借伞前校验', test_borrow_check(token)))
    results.append(('创建借伞订单', test_borrow_create(token)))
    results.append(('还伞操作', test_return_umbrella(token)))
    results.append(('还伞结果查询', test_return_result(token)))
    results.append(('订单详情', test_order_detail(token)))
    
    # 汇总结果
    print("\n" + "="*50)
    print("📊 测试结果汇总")
    print("="*50)
    
    passed = sum(1 for _, r in results if r)
    total = len(results)
    
    for name, result in results:
        status = "✅" if result else "❌"
        print(f"  {status} {name}")
    
    print(f"\n总计: {passed}/{total} 通过")
    
    if passed == total:
        print("\n🎉 所有接口测试通过！")
    elif passed == 0:
        print(f"\n⚠️  所有接口都失败了，请检查:")
        print("  1. Django服务是否已启动: python manage.py runserver")
        print("  2. 是否有语法错误")
    else:
        print(f"\n⚠️  有 {total - passed} 个接口需要检查")

if __name__ == '__main__':
    main()
