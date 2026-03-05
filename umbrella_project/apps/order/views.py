# 订单模块 - 视图层

# -*- coding: utf-8 -*-
"""
订单模块 - 视图层
严格遵循轻量原则：仅做3件事
1. 实例化序列化器校验参数
2. 调用services函数
3. 返回标准成功响应
"""

from rest_framework.views import APIView

from django.utils import timezone
from django.utils.timezone import localtime

from core.exceptions import BusinessException
from core.constants import ErrorCode, TF, Pg
from core.responses import success_response
from core.utils import paginate_queryset

from apps.order.serializers import (
    OrderListQuerySerializer,

)
from apps.order.services import (
    get_user_orders,
    get_order_detail,
    force_close_overdue_orders,
)
from apps.borrow.services import get_user_renting_order


# ==================== 5.1 用户订单列表查询 ====================

class OrderListView(APIView):
    """
    用户订单列表查询
    接口: GET /api/v1/orders
    权限: 需携带Token
    """

    def get(self, request):
        # 登录态校验
        if not request.user or not request.user.is_authenticated:
            raise BusinessException(
                code=ErrorCode.UNAUTHORIZED,
                message="未登录或token已过期"
            )

        # 1. 实例化序列化器校验查询参数
        serializer = OrderListQuerySerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)

        # 2. 调用services函数获取订单查询集
        status = serializer.validated_data.get('status')
        queryset = get_user_orders(
            user_id=request.user.id,
            status=status
        )

        # 3. 获取分页参数（修复：增加异常处理，防止前端传入非法参数导致500错误）
        try:
            page_num_raw = request.query_params.get('page_num', 1)
            page_size_raw = request.query_params.get('page_size', 10)
            page_num = int(page_num_raw) if page_num_raw not in (None, '') else 1
            page_size = int(page_size_raw) if page_size_raw not in (None, '') else 10
        except (ValueError, TypeError):
            page_num = 1
            page_size = 10

        # 边界校验
        page_num = max(1, page_num)
        page_size = max(1, min(page_size, Pg.MAX_PAGE_SIZE))

        # 4. 数据库层面分页（只查询当前页数据）
        page_data, total = paginate_queryset(queryset, page_num, page_size)

        # 5. 构建字典列表（只处理当前页数据）
        result_list = []
        for order in page_data:
            result_list.append({
                'order_id': order.id,
                'order_no': order.order_no,
                'umbrella_code': order.umbrella.code if order.umbrella else '',
                'station_borrow_name': order.station_borrow.name if order.station_borrow else '',
                'station_return_name': order.station_return.name if order.station_return else '',
                'status': order.status,
                'started_at': localtime(order.started_at).strftime(TF.FULL_DATETIME),
                'ended_at': localtime(order.ended_at).strftime(TF.FULL_DATETIME) if order.ended_at else None,
                'is_overdue': order.is_overdue,
                'created_at': localtime(order.created_at).strftime(TF.FULL_DATETIME),
            })

        # 6. 构建响应
        pages = (total + page_size - 1) // page_size if page_size > 0 else 0
        return success_response(data={
            'total': total,
            'pages': pages,
            'page_num': page_num,
            'page_size': page_size,
            'list': result_list
        })


# ==================== 5.2 单个订单详情查询 ====================

class OrderDetailView(APIView):
    """
    单个订单详情查询
    接口: GET /api/v1/orders/{order_id}
    权限: 需携带Token
    """

    def get(self, request, order_id):
        # 登录态校验
        if not request.user or not request.user.is_authenticated:
            raise BusinessException(
                code=ErrorCode.UNAUTHORIZED,
                message="未登录或token已过期"
            )

        # 路径参数简单类型校验
        try:
            order_id = int(order_id)
        except (ValueError, TypeError):
            raise BusinessException(code=ErrorCode.PARAM_ERROR, message="参数错误：订单ID格式不正确")

        # 1. 无需额外序列化器

        # 2. 调用services函数
        result = get_order_detail(order_id=order_id, user_id=request.user.id)

        # 3. 返回标准成功响应
        return success_response(data=result)


# ==================== 5.4 获取当前进行中订单 ====================

class CurrentOrderView(APIView):
    """
    获取当前进行中订单
    接口: GET /api/v1/orders/current
    权限: 需携带Token
    """

    def get(self, request):
        # 登录态校验
        if not request.user or not request.user.is_authenticated:
            raise BusinessException(
                code=ErrorCode.UNAUTHORIZED,
                message="未登录或token已过期"
            )

        # 1. 无需序列化器校验参数

        # 2. 调用services函数
        order = get_user_renting_order(user_id=request.user.id)

        if order:
            now = timezone.now()
            elapsed_hours = (now - order.started_at).total_seconds() / 3600

            result = {
                'order_id': order.id,
                'order_no': order.order_no,
                'umbrella_code': order.umbrella.code if order.umbrella else '',
                'station_borrow_name': order.station_borrow.name if order.station_borrow else '',
                'started_at': localtime(order.started_at).strftime(TF.FULL_DATETIME),
                'elapsed_hours': round(elapsed_hours, 1)
            }
        else:
            result = None

        # 3. 返回标准成功响应
        return success_response(data=result)


# ==================== 5.5 后台定时任务-强制买断处理 ====================

class ForceCloseOrdersView(APIView):
    """
    后台定时任务-强制买断处理
    接口: POST /api/v1/admin/orders/force-close
    权限: 需后台管理员Token
    """

    def post(self, request):
        # 1. 获取dry_run参数（可选）
        dry_run = request.data.get('dry_run', False) if request.data else False

        # 2. 调用services函数
        result = force_close_overdue_orders(dry_run=dry_run)

        # 3. 返回标准成功响应
        return success_response(data=result)
