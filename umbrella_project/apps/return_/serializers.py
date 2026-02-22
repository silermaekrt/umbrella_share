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










