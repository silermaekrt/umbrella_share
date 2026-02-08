# -*- coding: utf-8 -*-
"""
订单模块 - 序列化器
严格1:1对齐接口文档5的请求/响应参数
"""
from decimal import Decimal

from django.utils.translation import gettext_lazy as _
from rest_framework import serializers
from apps.order.models import Order
from core.constants import Pg as Pagination


# ==================== 请求序列化器 ====================

class OrderListQuerySerializer(serializers.Serializer):
    """
    订单列表查询请求参数
    接口: GET /api/v1/orders
    """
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
    status = serializers.ChoiceField(
        choices=[('', '全部'), ('RENTING', '借出中'), ('RETURNED', '已归还')],
        required=False,
        allow_blank=True,
        help_text="订单状态筛选"
    )


class OrderDetailQuerySerializer(serializers.Serializer):
    """
    订单详情查询请求参数
    接口: GET /api/v1/orders/{order_id}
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


class CreateOrderSerializer(serializers.Serializer):
    """
    创建借伞订单请求
    接口: POST /api/v1/orders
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


class CurrentOrderQuerySerializer(serializers.Serializer):
    """
    获取当前进行中订单请求参数
    接口: GET /api/v1/orders/current
    """
    # 无特殊请求参数


class ForceCloseOrderRequestSerializer(serializers.Serializer):
    """
    强制买断订单请求（后台定时任务）
    接口: POST /api/v1/admin/orders/force-close
    """
    dry_run = serializers.BooleanField(
        required=False,
        default=False,
        help_text="试运行模式"
    )


# ==================== 响应序列化器 ====================

class OrderListItemSerializer(serializers.ModelSerializer):
    """
    订单列表项
    接口: GET /api/v1/orders
    """
    order_id = serializers.IntegerField(source='id', read_only=True)
    started_at = serializers.DateTimeField(
        format="%Y-%m-%d %H:%M:%S",
        read_only=True
    )
    ended_at = serializers.DateTimeField(
        format="%Y-%m-%d %H:%M:%S",
        read_only=True,
        allow_null=True
    )
    created_at = serializers.DateTimeField(
        format="%Y-%m-%d %H:%M:%S",
        read_only=True
    )

    class Meta:
        model = Order
        fields = [
            'order_id',
            'order_no',
            'umbrella_id',
            'station_borrow_id',
            'station_return_id',
            'status',
            'started_at',
            'ended_at',
            'is_overdue',
            'created_at',
        ]


class OrderListItemSerializerV2(serializers.Serializer):
    """
    订单列表项（手动指定字段，不依赖模型）
    用于关联查询结果
    """
    order_id = serializers.IntegerField(source='id')  # 使用 id 作为 order_id
    order_no = serializers.CharField()
    umbrella_code = serializers.CharField()
    station_borrow_name = serializers.CharField(allow_blank=True)
    station_return_name = serializers.CharField(allow_blank=True)
    status = serializers.CharField()
    started_at = serializers.DateTimeField(format="%Y-%m-%d %H:%M:%S")
    ended_at = serializers.DateTimeField(format="%Y-%m-%d %H:%M:%S", allow_null=True)
    is_overdue = serializers.BooleanField()
    created_at = serializers.DateTimeField(format="%Y-%m-%d %H:%M:%S")


class OrderDetailSerializer(serializers.ModelSerializer):
    """
    订单详情响应
    接口: GET /api/v1/orders/{order_id}
    """
    order_id = serializers.IntegerField(source='id', read_only=True)
    user_id = serializers.IntegerField(source='user_id', read_only=True)
    started_at = serializers.DateTimeField(
        format="%Y-%m-%d %H:%M:%S",
        read_only=True
    )
    ended_at = serializers.DateTimeField(
        format="%Y-%m-%d %H:%M:%S",
        read_only=True,
        allow_null=True
    )
    duration_hours = serializers.SerializerMethodField()
    is_overdue = serializers.BooleanField(read_only=True)
    overdue_hours = serializers.DecimalField(
        max_digits=5,
        decimal_places=1,
        read_only=True,
        allow_null=True
    )
    credit_deducted = serializers.BooleanField(read_only=True)
    created_at = serializers.DateTimeField(
        format="%Y-%m-%d %H:%M:%S",
        read_only=True
    )
    updated_at = serializers.DateTimeField(
        format="%Y-%m-%d %H:%M:%S",
        read_only=True
    )

    # 嵌套序列化
    umbrella = serializers.SerializerMethodField()
    borrow_station = serializers.SerializerMethodField()
    return_station = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = [
            'order_id',
            'order_no',
            'user_id',
            'umbrella',
            'borrow_station',
            'return_station',
            'status',
            'started_at',
            'ended_at',
            'duration_hours',
            'is_overdue',
            'overdue_hours',
            'credit_deducted',
            'created_at',
            'updated_at',
        ]

    def get_umbrella(self, obj):
        """获取雨伞信息"""
        return {
            'code': obj.umbrella.code if obj.umbrella else None,
            'total_rentals': obj.umbrella.total_rentals if obj.umbrella else 0
        }

    def get_borrow_station(self, obj):
        """获取借伞站点信息"""
        if obj.station_borrow:
            return {
                'station_id': obj.station_borrow.id,
                'name': obj.station_borrow.name,
                'address': obj.station_borrow.address or ''
            }
        return None

    def get_return_station(self, obj):
        """获取还伞站点信息"""
        if obj.station_return:
            return {
                'station_id': obj.station_return.id,
                'name': obj.station_return.name,
                'address': obj.station_return.address or ''
            }
        return None

    def get_duration_hours(self, obj):
        """计算借伞时长"""
        if obj.ended_at and obj.started_at:
            delta = obj.ended_at - obj.started_at
            hours = delta.total_seconds() / 3600
            return round(hours, 1)
        return None


class CreateOrderResponseSerializer(serializers.Serializer):
    """
    创建订单响应
    接口: POST /api/v1/orders
    """
    order_id = serializers.IntegerField(help_text="订单ID")
    order_no = serializers.CharField(help_text="订单号")
    umbrella_code = serializers.CharField(help_text="雨伞编码")
    umbrella_id = serializers.IntegerField(help_text="雨伞ID")
    station_borrow_id = serializers.IntegerField(help_text="借伞站点ID")
    started_at = serializers.DateTimeField(
        format="%Y-%m-%d %H:%M:%S",
        help_text="借伞时间"
    )
    status = serializers.CharField(help_text="订单状态")


class CurrentOrderSerializer(serializers.Serializer):
    """
    当前进行中订单响应
    接口: GET /api/v1/orders/current
    """
    order_id = serializers.IntegerField(help_text="订单ID")
    order_no = serializers.CharField(help_text="订单号")
    umbrella_code = serializers.CharField(help_text="雨伞编码")
    station_borrow_name = serializers.CharField(
        allow_blank=True,
        help_text="借伞站点名称"
    )
    started_at = serializers.DateTimeField(
        format="%Y-%m-%d %H:%M:%S",
        help_text="借伞时间"
    )
    elapsed_hours = serializers.DecimalField(
        max_digits=5,
        decimal_places=1,
        help_text="已借时长（小时）"
    )


class ProcessedOrderSerializer(serializers.Serializer):
    """
    已处理订单项
    """
    order_id = serializers.IntegerField(help_text="订单ID")
    order_no = serializers.CharField(help_text="订单号")
    user_id = serializers.IntegerField(help_text="用户ID")
    umbrella_code = serializers.CharField(help_text="雨伞编码")
    credit_deducted = serializers.IntegerField(help_text="扣除的信用分")


class SkippedOrderSerializer(serializers.Serializer):
    """
    跳过订单项
    """
    order_id = serializers.IntegerField(help_text="订单ID")
    order_no = serializers.CharField(help_text="订单号")
    reason = serializers.CharField(help_text="跳过原因")


class ForceCloseResultSerializer(serializers.Serializer):
    """
    强制买断处理结果
    """
    scanned_count = serializers.IntegerField(help_text="扫描到的超时订单数")
    processed_count = serializers.IntegerField(help_text="实际处理的订单数")
    processed_orders = serializers.ListField(
        child=serializers.DictField(),
        help_text="已处理订单列表"
    )
    skipped_orders = serializers.ListField(
        child=serializers.DictField(),
        help_text="跳过的订单列表"
    )
    skipped_count = serializers.IntegerField(help_text="跳过数量")


# ==================== 辅助方法 ====================

def get_elapsed_hours(started_at):
    """
    计算已借时长

    Args:
        started_at: 借伞时间

    Returns:
        Decimal: 已借时长（小时）
    """
    from django.utils import timezone

    if not started_at:
        return Decimal('0')

    now = timezone.now()
    delta = now - started_at
    hours = delta.total_seconds() / 3600
    return round(Decimal(str(hours)), 1)


def get_duration_hours(started_at, ended_at):
    """
    计算借伞时长

    Args:
        started_at: 借伞时间
        ended_at: 还伞时间

    Returns:
        Decimal: 借伞时长（小时）
    """
    if not started_at or not ended_at:
        return None

    delta = ended_at - started_at
    hours = delta.total_seconds() / 3600
    return round(Decimal(str(hours)), 1)