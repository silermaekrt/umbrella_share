# 还伞模块 - 视图层

# -*- coding: utf-8 -*-
"""
还伞模块 - 视图层
严格遵循轻量原则：仅做3件事
1. 实例化序列化器校验参数
2. 调用services函数
3. 返回标准成功响应
"""

from rest_framework.views import APIView
from django.utils.translation import gettext_lazy as _

from core.exceptions import BusinessException
from core.constants import ErrorCode
from core.responses import success_response

from apps.return_.serializers import (
    ReturnUmbrellaSerializer,
    ReturnResultQuerySerializer,
)
from apps.return_.services import process_return
from apps.order.services import get_order_detail
from apps.user.models import User
from core.utils import calculate_credit_level


# ==================== 4.1 还伞操作 ====================

class ReturnUmbrellaView(APIView):
    """
    还伞操作（核心还伞操作）
    接口: POST /api/v1/umbrellas/return_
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
        serializer = ReturnUmbrellaSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # 2. 调用services函数
        result = process_return(
            user_id=request.user.id,
            order_id=serializer.validated_data['order_id'],
            station_return_id=serializer.validated_data['station_return_id']
        )

        # 获取更新后的用户信用等级
        try:
            user = User.objects.get(id=request.user.id)
            credit_level_after = user.credit_level
        except User.DoesNotExist:
            credit_level_after = result['credit_result'].get('level_after', '')

        # 3. 返回标准成功响应
        return success_response(data={
            'order_id': result['order_id'],
            'order_no': result['order_no'],
            'status': result['status'],
            'started_at': result.get('started_at'),  # 添加借伞时间，用于计算租借时长
            'ended_at': result['ended_at'],
            'is_overdue': result['is_overdue'],
            'overdue_hours': result['overdue_hours'],
            'credit_change': result['credit_result']['score_change'],
            'credit_score_after': result['credit_result']['new_score'],
            'credit_level_after': credit_level_after,
            'umbrella_code': result.get('umbrella_code'),
            'station_return_id': result.get('station_return_id'),
        })


# ==================== 4.2 还伞结果查询 ====================

class ReturnResultView(APIView):
    """
    还伞结果查询
    接口: GET /api/v1/umbrellas/return_/result
    权限: 需携带Token
    """

    def get(self, request):
        # 登录态校验
        if not request.user or not request.user.is_authenticated:
            raise BusinessException(
                code=ErrorCode.UNAUTHORIZED,
                message="未登录或token已过期"
            )

        # 1. 实例化序列化器校验查询参数
        serializer = ReturnResultQuerySerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)

        # 2. 调用services函数
        order = get_order_detail(
            order_id=serializer.validated_data['order_id'],
            user_id=request.user.id
        )

        # 获取当前用户信息用于信用分比较
        try:
            current_user = User.objects.get(id=request.user.id)
            # 获取订单原始状态
            from apps.order.models import Order
            try:
                order_obj = Order.objects.get(id=serializer.validated_data['order_id'])
                # 获取还伞前的信用分和等级（通过用户对象获取还伞前的状态）
                # 由于无法精确获取归还前的连续次数，使用简化计算
                # 实际项目中应在订单表中记录信用变化明细
                credit_before = current_user.credit_score
                # 根据是否逾期计算信用分变化
                if order.get('status') == 'RETURNED' and order.get('ended_at'):
                    if order.get('is_overdue'):
                        if order.get('overdue_hours', 0) > 24:
                            change_amount = -20
                        else:
                            change_amount = -5
                    else:
                        change_amount = 1  # 简化处理：按时归还+1
                    level_before = calculate_credit_level(credit_before - change_amount)
                else:
                    change_amount = 0
                    level_before = current_user.credit_level
            except Order.DoesNotExist:
                credit_before = current_user.credit_score
                change_amount = 0
                level_before = current_user.credit_level

            # 构建响应数据
            borrow_station = order.get('borrow_station') or {}
            return_station = order.get('return_station') or {}
            result = {
                'order': {
                    'order_id': order['order_id'],
                    'order_no': order['order_no'],
                    'borrow_station': borrow_station.get('name', ''),
                    'return_station': return_station.get('name', ''),
                    'started_at': order['started_at'],
                    'ended_at': order['ended_at'] or '',
                    'duration_hours': order.get('duration_hours', 0),
                    'is_overdue': order['is_overdue'],
                    'overdue_hours': order.get('overdue_hours', 0)
                },
                'credit': {
                    'credit_before': credit_before,
                    'credit_after': current_user.credit_score,
                    'change_amount': change_amount,
                    'level_before': level_before,
                    'level_after': current_user.credit_level,
                    'change_reason': _get_change_reason(order.get('is_overdue', False), 0)
                }
            }

        except User.DoesNotExist:
            borrow_station = order.get('borrow_station') or {}
            return_station = order.get('return_station') or {}
            result = {
                'order': {
                    'order_id': order['order_id'],
                    'order_no': order['order_no'],
                    'borrow_station': borrow_station.get('name', ''),
                    'return_station': return_station.get('name', ''),
                    'started_at': order['started_at'],
                    'ended_at': order['ended_at'] or '',
                    'duration_hours': order.get('duration_hours', 0),
                    'is_overdue': order['is_overdue'],
                    'overdue_hours': order.get('overdue_hours', 0)
                },
                'credit': {
                    'credit_before': 0,
                    'credit_after': 0,
                    'change_amount': 0,
                    'level_before': '',
                    'level_after': '',
                    'change_reason': ''
                }
            }

        # 3. 返回标准成功响应
        return success_response(data=result)


def _get_change_reason(is_overdue: bool, consecutive_returns: int = 0) -> str:
    """
    生成信用分变化原因说明

    Args:
        is_overdue: 是否逾期
        consecutive_returns: 连续归还次数

    Returns:
        str: 变化原因说明
    """
    if is_overdue:
        return "逾期还伞，信用分已扣除"

    # 按时归还
    if consecutive_returns == 10:
        return "连续10次按时归还，额外+5分"
    elif consecutive_returns in [3, 6]:
        return "归还里程碑达成，额外+3分"
    else:
        return "按时归还，信用分+1"
