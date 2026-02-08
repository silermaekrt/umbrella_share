# -*- coding: utf-8 -*-
"""
还伞模块 - 序列化器
严格1:1对齐接口文档4的请求/响应参数
"""
from rest_framework import serializers
from django.utils.translation import gettext_lazy as _


# ==================== 请求序列化器 ====================

class ReturnUmbrellaSerializer(serializers.Serializer):
    """
    还伞操作请求
    接口: POST /api/v1/umbrellas/return_
    """
    order_id = serializers.IntegerField(
        required=True,
        help_text="订单ID"
    )
    station_return_id = serializers.IntegerField(
        required=True,
        help_text="还伞站点ID"
    )

    def validate_order_id(self, value):
        """验证订单ID为正数"""
        if value <= 0:
            raise serializers.ValidationError(_("订单ID必须为正数"))
        return value

    def validate_station_return_id(self, value):
        """验证站点ID为正数"""
        if value <= 0:
            raise serializers.ValidationError(_("站点ID必须为正数"))
        return value


class ReturnResultQuerySerializer(serializers.Serializer):
    """
    还伞结果查询请求参数
    接口: GET /api/v1/umbrellas/return_/result
    """
    order_id = serializers.IntegerField(
        required=True,
        help_text="订单ID"
    )

    def validate_order_id(self, value):
        """验证订单ID为正数"""
        if value <= 0:
            raise serializers.ValidationError(_("订单ID必须为正数"))
        return value


# ==================== 响应序列化器 ====================

class ReturnResultSerializer(serializers.Serializer):
    """
    还伞操作响应
    接口: POST /api/v1/umbrellas/return_
    """
    order_id = serializers.IntegerField(help_text="订单ID")
    order_no = serializers.CharField(help_text="订单号")
    status = serializers.CharField(help_text="订单状态")
    ended_at = serializers.DateTimeField(
        format="%Y-%m-%d %H:%M:%S",
        help_text="还伞时间"
    )
    is_overdue = serializers.BooleanField(help_text="是否逾期")
    overdue_hours = serializers.DecimalField(
        max_digits=5,
        decimal_places=1,
        help_text="逾期时长（小时）"
    )
    credit_change = serializers.IntegerField(help_text="信用分变化")
    credit_score_after = serializers.IntegerField(help_text="还伞后信用分")
    credit_level_after = serializers.CharField(help_text="还伞后信用等级")
    umbrella_code = serializers.CharField(help_text="雨伞编码")


class ReturnDetailResultSerializer(serializers.Serializer):
    """
    还伞结果详情响应
    接口: GET /api/v1/umbrellas/return_/result
    """
    order = serializers.DictField(help_text="订单信息")
    credit = serializers.DictField(help_text="信用分信息")


class OrderInfoSerializer(serializers.Serializer):
    """
    订单信息（还伞结果详情）
    """
    order_id = serializers.IntegerField(help_text="订单ID")
    order_no = serializers.CharField(help_text="订单号")
    borrow_station = serializers.CharField(help_text="借伞站点名称")
    return_station = serializers.CharField(help_text="还伞站点名称")
    started_at = serializers.DateTimeField(
        format="%Y-%m-%d %H:%M:%S",
        help_text="借伞时间"
    )
    ended_at = serializers.DateTimeField(
        format="%Y-%m-%d %H:%M:%S",
        help_text="还伞时间"
    )
    duration_hours = serializers.DecimalField(
        max_digits=5,
        decimal_places=1,
        help_text="借伞时长（小时）"
    )
    is_overdue = serializers.BooleanField(help_text="是否逾期")
    overdue_hours = serializers.DecimalField(
        max_digits=5,
        decimal_places=1,
        help_text="逾期时长"
    )


class CreditInfoSerializer(serializers.Serializer):
    """
    信用分信息（还伞结果详情）
    """
    credit_before = serializers.IntegerField(help_text="还伞前信用分")
    credit_after = serializers.IntegerField(help_text="还伞后信用分")
    change_amount = serializers.IntegerField(help_text="信用分变化")
    level_before = serializers.CharField(help_text="还伞前等级")
    level_after = serializers.CharField(help_text="还伞后等级")
    change_reason = serializers.CharField(help_text="信用分变化原因说明")


# ==================== 辅助方法 ====================

def get_change_reason(is_overdue: bool, consecutive_returns: int) -> str:
    """
    生成信用分变化原因说明
    
    Args:
        is_overdue: 是否逾期
        consecutive_returns: 连续按时归还次数
    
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


def get_credit_change_amount(is_overdue: bool, consecutive_returns: int, 
                            overdue_hours: float = 0) -> int:
    """
    计算信用分变化
    
    Args:
        is_overdue: 是否逾期
        consecutive_returns: 连续归还次数
        overdue_hours: 逾期时长
    
    Returns:
        int: 信用分变化
    """
    if is_overdue:
        if overdue_hours > 24:
            return -20  # 恶意逾期
        else:
            return -5   # 普通逾期
    
    # 按时归还
    change = 1  # 基础+1
    
    if consecutive_returns == 10:
        change += 5  # 连续10次额外+5
    elif consecutive_returns in [3, 6]:
        change += 3  # 里程碑额外+3
    
    return change