# -*- coding: utf-8 -*-
"""
借伞模块 - 路由层
接口路径、请求方式1:1对齐接口文档
"""

from django.urls import path

from apps.borrow.views import BorrowCheckView, BorrowCreateView

urlpatterns = [
    # 3.1 借伞前校验
    path('umbrellas/borrow/check', BorrowCheckView.as_view(), name='borrow_check'),
    
    # 3.2 创建借伞订单
    path('umbrellas/borrow', BorrowCreateView.as_view(), name='borrow_create'),
]
