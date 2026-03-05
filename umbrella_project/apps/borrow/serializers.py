# -*- coding: utf-8 -*-
"""
借伞模块 - 序列化器
严格1:1对齐接口文档3的请求/响应参数
"""
from rest_framework import serializers
from django.utils.translation import gettext_lazy as _


# ==================== 请求序列化器 ====================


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


