# -*- coding: utf-8 -*-
"""
用户模块 - 视图层
严格遵循轻量原则：仅做3件事
1. 实例化序列化器校验参数
2. 调用services函数
3. 返回标准成功响应
"""

from rest_framework.views import APIView
from rest_framework.permissions import AllowAny


from core.exceptions import BusinessException
from core.constants import ErrorCode
from core.responses import success_response

from apps.user.serializers import WxLoginSerializer
from apps.user.services import wx_login, get_user_profile, get_user_credit_info


# ==================== 2.1 微信登录/注册 ====================

class WxLoginView(APIView):
    """
    微信登录/注册
    接口: POST /api/v1/user/wx_login
    权限: 前端可调用（无需登录）
    """
    permission_classes = [AllowAny]  # 允许未登录访问

    def post(self, request):
        # 1. 实例化序列化器校验参数
        serializer = WxLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # 2. 调用services函数
        result = wx_login(
            js_code=serializer.validated_data['js_code'],
            nickname=serializer.validated_data.get('nickname'),
            avatar=serializer.validated_data.get('avatar')
        )

        # 3. 返回标准成功响应
        return success_response(data=result)


# ==================== 2.2 用户基础信息查询 ====================

class UserProfileView(APIView):
    """
    用户基础信息查询
    接口: GET /api/v1/user/profile
    权限: 需携带Token
    """

    def get(self, request):
        # 登录态校验
        if not request.user or not request.user.is_authenticated:
            raise BusinessException(
                code=ErrorCode.UNAUTHORIZED,
                message="未登录或token已过期"
            )

        # 1. 无需序列化器校验参数（无需额外参数）

        # 2. 调用services函数
        result = get_user_profile(user_id=request.user.id)

        # 3. 返回标准成功响应
        return success_response(data=result)


# ==================== 2.3 用户信用分/等级查询 ====================

class UserCreditView(APIView):
    """
    用户信用分/等级查询
    接口: GET /api/v1/user/credit
    权限: 需携带Token
    """

    def get(self, request):
        # 登录态校验
        if not request.user or not request.user.is_authenticated:
            raise BusinessException(
                code=ErrorCode.UNAUTHORIZED,
                message="未登录或token已过期"
            )

        # 1. 无需序列化器校验参数（无需额外参数）

        # 2. 调用services函数
        result = get_user_credit_info(user_id=request.user.id)

        # 3. 返回标准成功响应
        return success_response(data=result)
