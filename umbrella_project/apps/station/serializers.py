# 站点模块 - 序列化器

# -*- coding: utf-8 -*-
"""
站点模块 - 序列化器
严格1:1对齐接口文档6的请求/响应参数
"""
from rest_framework import serializers
from django.utils.translation import gettext_lazy as _
from decimal import Decimal, InvalidOperation

from apps.station.models import Station
from core.constants import (
    Coord as Coordinate,  # 经纬度配置类
    Pg as Pagination,       # 分页配置类
)


# ==================== 请求序列化器 ====================

class NearbyStationsQuerySerializer(serializers.Serializer):
    """
    附近站点查询请求参数
    接口: GET /api/v1/stations/nearby
    """
    latitude = serializers.DecimalField(
        max_digits=15,
        decimal_places=6,
        required=True,
        min_value=Decimal(str(Coordinate.LATITUDE_MIN)),
        max_value=Decimal(str(Coordinate.LATITUDE_MAX)),
        help_text="用户当前纬度"
    )
    longitude = serializers.DecimalField(
        max_digits=15,
        decimal_places=6,
        required=True,
        min_value=Decimal(str(Coordinate.LONGITUDE_MIN)),
        max_value=Decimal(str(Coordinate.LONGITUDE_MAX)),
        help_text="用户当前经度"
    )
    radius = serializers.IntegerField(
        required=False,
        default=3000,
        min_value=1,
        max_value=20000,
        help_text="搜索半径（米），默认3000，最大20000米"
    )
    page_num = serializers.IntegerField(
        default=Pagination.DEFAULT_PAGE_NUM,
        min_value=1,
        help_text="页码"
    )
    page_size = serializers.IntegerField(
        default=Pagination.DEFAULT_PAGE_SIZE,
        min_value=1,
        max_value=Pagination.MAX_PAGE_SIZE,
        help_text="每页条数"
    )

    def validate_latitude(self, value):
        """验证纬度范围"""
        if not (Decimal(str(Coordinate.LATITUDE_MIN)) <= value <= Decimal(str(Coordinate.LATITUDE_MAX))):
            raise serializers.ValidationError(
                _("纬度必须在%(min)s和%(max)s之间") % {
                    'min': Coordinate.LATITUDE_MIN,
                    'max': Coordinate.LATITUDE_MAX
                }
            )
        return value

    def validate_longitude(self, value):
        """验证经度范围"""
        if not (Decimal(str(Coordinate.LONGITUDE_MIN)) <= value <= Decimal(str(Coordinate.LONGITUDE_MAX))):
            raise serializers.ValidationError(
                _("经度必须在%(min)s和%(max)s之间") % {
                    'min': Coordinate.LONGITUDE_MIN,
                    'max': Coordinate.LONGITUDE_MAX
                }
            )
        return value

    def validate_radius(self, value):
        """验证半径范围，最大20000米"""
        if value > 20000:
            raise serializers.ValidationError(_("搜索半径最大20000米"))
        return value


# ==================== 响应序列化器 ====================




