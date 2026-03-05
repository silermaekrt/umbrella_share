# -*- coding: utf-8 -*-
"""
订单模块 - 路由层
接口路径、请求方式1:1对齐接口文档
"""

from django.urls import path

from apps.order.views import (
    OrderListView,
    OrderDetailView,
    CurrentOrderView,
    ForceCloseOrdersView
)

# 订单相关路由（/api/v1/orders/*）
urlpatterns = [
    # 5.1 用户订单列表查询
    path('orders', OrderListView.as_view(), name='order_list'),

    # 5.2 单个订单详情查询
    path('orders/<int:order_id>', OrderDetailView.as_view(), name='order_detail'),

    # 5.4 获取当前进行中订单
    path('orders/current', CurrentOrderView.as_view(), name='order_current'),
]

# 后台管理相关路由（/api/v1/admin/*）
# 注意：由于Django URLconf的限制，admin路由需要在这里定义
# 在根urls.py中直接使用这些路径
admin_urlpatterns = [
    # 5.5 后台定时任务-强制买断处理
    path('admin/orders/force-close', ForceCloseOrdersView.as_view(), name='order_force_close'),
]
