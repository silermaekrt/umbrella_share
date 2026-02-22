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

