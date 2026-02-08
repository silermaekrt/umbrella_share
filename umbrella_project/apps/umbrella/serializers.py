# 雨伞模块 - 序列化器

# -*- coding: utf-8 -*-
"""
雨伞模块 - 序列化器
严格1:1对齐接口文档7的请求/响应参数
"""
from rest_framework import serializers
from django.utils.translation import gettext_lazy as _

from apps.umbrella.models import Umbrella
from apps.station.serializers import NestedStationSerializer
from core.constants import UmbrellaStatus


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


# ==================== 响应序列化器 ====================

class UmbrellaScanResultSerializer(serializers.Serializer):
    """
    雨伞扫码查询响应
    接口: GET /api/v1/umbrellas/scan
    """
    umbrella_id = serializers.IntegerField(help_text="雨伞ID")
    code = serializers.CharField(help_text="雨伞编码")
    status = serializers.CharField(help_text="雨伞状态")
    station = NestedStationSerializer(help_text="所在站点信息")
    total_rentals = serializers.IntegerField(help_text="累计借出次数")
    can_borrow = serializers.BooleanField(help_text="是否可借")
    unavailable_reason = serializers.CharField(
        allow_blank=True,
        allow_null=True,
        help_text="不可借原因"
    )


class UmbrellaScanValidateResultSerializer(serializers.Serializer):
    """
    扫码验证响应（借伞前校验）
    接口: POST /api/v1/umbrellas/scan
    """
    umbrella_id = serializers.IntegerField(help_text="雨伞ID")
    umbrella_code = serializers.CharField(help_text="雨伞编码")
    status = serializers.CharField(help_text="雨伞状态")
    can_borrow = serializers.BooleanField(help_text="是否可借")
    unavailable_reason = serializers.CharField(
        allow_blank=True,
        allow_null=True,
        help_text="不可借原因"
    )
    station = NestedStationSerializer(help_text="所在站点信息")


class UmbrellaDetailSerializer(serializers.ModelSerializer):
    """
    雨伞详情响应
    接口: GET /api/v1/umbrellas/{umbrella_id}
    """
    umbrella_id = serializers.IntegerField(source='id', read_only=True)
    station_id = serializers.IntegerField(
        source='station_id',
        read_only=True,
        allow_null=True
    )
    created_at = serializers.DateTimeField(
        format="%Y-%m-%d %H:%M:%S",
        read_only=True
    )
    updated_at = serializers.DateTimeField(
        format="%Y-%m-%d %H:%M:%S",
        read_only=True
    )

    class Meta:
        model = Umbrella
        fields = [
            'umbrella_id',
            'code',
            'status',
            'station_id',
            'total_rentals',
            'created_at',
            'updated_at',
        ]


class UmbrellaStatusChoiceSerializer(serializers.Serializer):
    """
    雨伞状态选项
    """
    value = serializers.CharField()
    label = serializers.CharField()


# ==================== 辅助方法 ====================

def get_can_borrow_by_status(status: str) -> bool:
    """
    根据状态判断是否可借
    
    Args:
        status: 雨伞状态
    
    Returns:
        bool: 是否可借
    """
    return status == UmbrellaStatus.AVAILABLE