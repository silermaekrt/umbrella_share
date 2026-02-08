# 借伞模块 - 视图层
# 接收请求/调用service/返回响应，无复杂逻辑

# -*- coding: utf-8 -*-
"""
借伞模块 - 视图层
严格遵循轻量原则：仅做3件事
1. 实例化序列化器校验参数
2. 调用services函数
3. 返回标准成功响应
"""

from rest_framework.views import APIView
from django.utils.translation import gettext_lazy as _
from django.utils.timezone import localtime

from core.exceptions import BusinessException
from core.constants import ErrorCode, TF
from core.responses import success_response

from apps.borrow.serializers import (
    BorrowCheckSerializer,
    CreateBorrowOrderSerializer,
)
from apps.borrow.services import (
    pre_borrow_check,
    create_borrow_order,
    get_user_renting_order,
)
from apps.user.services import get_user_credit_info, validate_borrow_permission


# ==================== 3.1 借伞前校验 ====================

class BorrowCheckView(APIView):
    """
    借伞前校验
    接口: GET /api/v1/umbrellas/borrow/check
    权限: 需携带Token
    """

    def get(self, request):
        # 登录态校验
        if not request.user or not request.user.is_authenticated:
            raise BusinessException(
                code=ErrorCode.UNAUTHORIZED,
                message="未登录或token已过期"
            )

        # 1. 无需序列化器校验参数

        # 2. 调用services函数
        user_id = request.user.id

        # 获取用户信用信息
        credit_info = get_user_credit_info(user_id=user_id)

        # 检查借伞权限
        can_borrow, reason = validate_borrow_permission(user_id)
        reasons = [] if can_borrow else [reason]

        # 检查进行中订单
        active_order_data = None
        active_order = get_user_renting_order(user_id)
        if active_order:
            active_order_data = {
                'order_id': active_order.id,
                'started_at': localtime(active_order.started_at).strftime(TF.FULL_DATETIME),
                'umbrella_code': active_order.umbrella.code if active_order.umbrella else None,
                'station_borrow_name': active_order.station_borrow.name if active_order.station_borrow else None
            }

        result = {
            'can_borrow': can_borrow,
            'reasons': reasons,
            'user_credit': {
                'score': credit_info['credit_score'],
                'level': credit_info['credit_level']
            },
            'active_order': active_order_data
        }

        # 3. 返回标准成功响应
        return success_response(data=result)


# ==================== 3.2 创建借伞订单 ====================

class BorrowCreateView(APIView):
    """
    创建借伞订单（核心借伞操作）
    接口: POST /api/v1/umbrellas/borrow
    权限: 需携带Token
    """

    def post(self, request):
        # 登录态校验
        if not request.user or not request.user.is_authenticated:
            raise BusinessException(
                code=ErrorCode.UNAUTHORIZED,
                message="未登录或token已过期"
            )

        # 1. 实例化序列化器校验请求体参数
        serializer = CreateBorrowOrderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # 2. 调用services函数
        # 先进行借伞前置校验
        check_result = pre_borrow_check(
            user_id=request.user.id,
            umbrella_code=serializer.validated_data['umbrella_code'],
            station_id=serializer.validated_data['station_borrow_id']
        )

        # 创建借伞订单
        order_result = create_borrow_order(
            user_id=request.user.id,
            umbrella_id=check_result['umbrella_id'],
            station_borrow_id=serializer.validated_data['station_borrow_id']
        )

        # 3. 返回标准成功响应
        return success_response(data=order_result)
