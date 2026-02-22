# 雨伞模块 - 序列化器

# -*- coding: utf-8 -*-
"""
雨伞模块 - 序列化器
严格1:1对齐接口文档7的请求/响应参数
"""
from rest_framework import serializers
from django.utils.translation import gettext_lazy as _

from apps.umbrella.models import Umbrella




# ==================== 请求序列化器 ====================

class UmbrellaScanQuerySerializer(serializers.Serializer):
    """
    雨伞扫码查询请求参数
    接口: GET /api/v1/umbrellas/scan
    """
    code = serializers.CharField(
        max_length=50,
        required=True,
        help_text="雨伞编码（二维码扫描结果）"
    )

    def validate_code(self, value):
        """验证编码不为空"""
        if not value or not value.strip():
            raise serializers.ValidationError(_("雨伞编码不能为空"))
        return value.strip()


class UmbrellaScanValidateSerializer(serializers.Serializer):
    """
    扫码验证请求（借伞前校验）
    接口: POST /api/v1/umbrellas/scan
    """
    umbrella_code = serializers.CharField(
        max_length=50,
        required=True,
        help_text="雨伞编码（二维码扫描结果）"
    )
    station_id = serializers.IntegerField(
        required=True,
        help_text="当前所在站点ID"
    )

    def validate_umbrella_code(self, value):
        """验证编码不为空"""
        if not value or not value.strip():
            raise serializers.ValidationError(_("雨伞编码不能为空"))
        return value.strip()

    def validate_station_id(self, value):
        """验证站点ID为正数"""
        if value <= 0:
            raise serializers.ValidationError(_("站点ID必须为正数"))
        return value





