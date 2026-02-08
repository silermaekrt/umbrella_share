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


class StationUmbrellasQuerySerializer(serializers.Serializer):
    """
    站点可用雨伞列表查询请求参数
    接口: GET /api/v1/stations/{station_id}/umbrellas
    """
    station_id = serializers.IntegerField(
        required=True,
        help_text="站点ID"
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


# ==================== 响应序列化器 ====================

class StationListItemSerializer(serializers.ModelSerializer):
    """
    站点列表项（用于附近站点列表）
    接口: GET /api/v1/stations/nearby
    """
    station_id = serializers.IntegerField(source='id', read_only=True)
    latitude = serializers.DecimalField(
        max_digits=10, decimal_places=6, read_only=True
    )
    longitude = serializers.DecimalField(
        max_digits=10, decimal_places=6, read_only=True
    )
    # 动态字段，不在模型中
    distance = serializers.IntegerField(read_only=True, help_text="距离（米）")
    available_umbrellas = serializers.IntegerField(read_only=True, help_text="可用雨伞数量")

    class Meta:
        model = Station
        fields = [
            'station_id',
            'name',
            'latitude',
            'longitude',
            'level',
            'status',
            'address',
            'contact',
            'distance',
            'available_umbrellas',
        ]


class StationDetailSerializer(serializers.ModelSerializer):
    """
    站点详情响应
    接口: GET /api/v1/stations/{station_id}
    """
    station_id = serializers.IntegerField(source='id', read_only=True)
    latitude = serializers.DecimalField(
        max_digits=10, decimal_places=6, read_only=True
    )
    longitude = serializers.DecimalField(
        max_digits=10, decimal_places=6, read_only=True
    )
    # 统计字段，不在模型中
    total_umbrellas = serializers.IntegerField(read_only=True, help_text="站点雨伞总数")
    available_umbrellas = serializers.IntegerField(read_only=True, help_text="可用雨伞数量")
    borrowed_umbrellas = serializers.IntegerField(read_only=True, help_text="已借出数量")
    lost_umbrellas = serializers.IntegerField(read_only=True, help_text="丢失数量")
    created_at = serializers.DateTimeField(format="%Y-%m-%d %H:%M:%S", read_only=True)

    class Meta:
        model = Station
        fields = [
            'station_id',
            'name',
            'latitude',
            'longitude',
            'level',
            'status',
            'address',
            'contact',
            'total_umbrellas',
            'available_umbrellas',
            'borrowed_umbrellas',
            'lost_umbrellas',
            'created_at',
        ]


class StationUmbrellaListItemSerializer(serializers.Serializer):
    """
    站点可用雨伞列表项
    接口: GET /api/v1/stations/{station_id}/umbrellas
    """
    umbrella_id = serializers.IntegerField(source='id', help_text="雨伞ID")
    code = serializers.CharField(help_text="雨伞编码")
    total_rentals = serializers.IntegerField(help_text="累计借出次数")
    last_rented_at = serializers.DateTimeField(
        source='updated_at',
        format="%Y-%m-%d %H:%M:%S",
        help_text="最近更新时间"
    )


class NestedStationSerializer(serializers.Serializer):
    """
    嵌套站点信息（用于其他模块响应）
    """
    station_id = serializers.IntegerField()
    name = serializers.CharField()
    address = serializers.CharField(allow_blank=True)