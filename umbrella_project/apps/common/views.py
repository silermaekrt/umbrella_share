# 通用模块 - 视图层

# -*- coding: utf-8 -*-
"""
通用模块 - 视图层
严格遵循轻量原则：仅做3件事
1. 实例化序列化器校验参数
2. 调用services函数
3. 返回标准成功响应
"""

from rest_framework.views import APIView
from rest_framework.permissions import AllowAny

from core.responses import success_response

from apps.common.serializers import (
    get_credit_level_rules,
    get_business_constants,
)


# ==================== 8.1 信用分等级计算规则查询 ====================

class CreditLevelRulesView(APIView):
    """
    信用分等级计算规则查询
    接口: GET /api/v1/rules/credit-levels
    权限: 前端可调用（无需登录）
    """
    permission_classes = [AllowAny]  # 允许未登录访问

    def get(self, request):
        # 1. 无需序列化器校验参数

        # 2. 调用services函数
        result = get_credit_level_rules()

        # 3. 返回标准成功响应
        return success_response(data=result)


# ==================== 8.2 业务规则常量查询 ====================

class BusinessConstantsView(APIView):
    """
    业务规则常量查询
    接口: GET /api/v1/rules/constants
    权限: 前端可调用（无需登录）
    """
    permission_classes = [AllowAny]  # 允许未登录访问

    def get(self, request):
        # 1. 无需序列化器校验参数

        # 2. 调用services函数
        result = get_business_constants()

        # 3. 返回标准成功响应
        return success_response(data=result)
