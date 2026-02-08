# -*- coding: utf-8 -*-
"""
借伞模块 - 序列化器
严格1:1对齐接口文档3的请求/响应参数
"""
from rest_framework import serializers
from django.utils.translation import gettext_lazy as _


# ==================== 请求序列化器 ====================

class BorrowCheckSerializer(serializers.Serializer):
    """
    借伞前校验请求
    接口: GET /api/v1/umbrellas/borrow/check
    """
    # 无请求参数，仅需Header中的Authorization

    def create(self, validated_data):
        return None

    update = create


class CreateBorrowOrderSerializer(serializers.Serializer):
    """
    创建借伞订单请求
    接口: POST /api/v1/umbrellas/borrow
    """
    umbrella_code = serializers.CharField(
        max_length=50,
        required=True,
        help_text="雨伞编码（二维码扫描结果）"
    )
    station_borrow_id = serializers.IntegerField(
        required=True,
        help_text="借伞站点ID"
    )

    def validate_umbrella_code(self, value):
        """验证编码不为空"""
        if not value or not value.strip():
            raise serializers.ValidationError(_("雨伞编码不能为空"))
        return value.strip()

    def validate_station_borrow_id(self, value):
        """验证站点ID为正数"""
        if value <= 0:
            raise serializers.ValidationError(_("站点ID必须为正数"))
        return value

    def create(self, validated_data):
        return None

    update = create


# ==================== 响应序列化器 ====================

class BorrowCheckResultSerializer(serializers.Serializer):
    """
    借伞前校验响应
    接口: GET /api/v1/umbrellas/borrow/check
    """
    can_borrow = serializers.BooleanField(help_text="是否可借伞")
    reasons = serializers.ListField(
        child=serializers.CharField(),
        help_text="不可借原因列表"
    )
    user_credit = serializers.DictField(help_text="用户信用信息")
    active_order = serializers.DictField(
        allow_null=True,
        help_text="进行中订单信息"
    )

    def create(self, validated_data):
        return None

    update = create


class ActiveOrderSerializer(serializers.Serializer):
    """
    进行中订单信息
    """
    order_id = serializers.IntegerField(help_text="订单ID")
    started_at = serializers.DateTimeField(format="%Y-%m-%d %H:%M:%S", help_text="借伞时间")
    umbrella_code = serializers.CharField(help_text="雨伞编码")

    def create(self, validated_data):
        return None

    update = create


class BorrowOrderResponseSerializer(serializers.Serializer):
    """
    创建借伞订单响应
    接口: POST /api/v1/umbrellas/borrow
    """
    order_id = serializers.IntegerField(help_text="订单ID")
    order_no = serializers.CharField(help_text="订单号")
    umbrella_code = serializers.CharField(help_text="雨伞编码")
    station_borrow_id = serializers.IntegerField(help_text="借伞站点ID")
    started_at = serializers.DateTimeField(
        format="%Y-%m-%d %H:%M:%S",
        help_text="借伞时间"
    )
    status = serializers.CharField(help_text="订单状态")

    def create(self, validated_data):
        return None

    update = create
