# -*- coding: utf-8 -*-
"""
雨伞模块 - 路由层
接口路径、请求方式1:1对齐接口文档
"""

from django.urls import path

from apps.umbrella.views import UmbrellaScanView, UmbrellaDetailView, umbrella_qrcode_view

urlpatterns = [
    # 7.1/7.3 雨伞扫码查询与验证（同一个路径，GET/POST）
    path('umbrellas/scan', UmbrellaScanView.as_view(), name='umbrella_scan'),

    # 7.2 雨伞状态查询
    path('umbrellas/<int:umbrella_id>', UmbrellaDetailView.as_view(), name='umbrella_detail'),

    # 7.4 获取雨伞二维码图片
    path('umbrellas/qrcode/<str:umbrella_code>', umbrella_qrcode_view, name='umbrella_qrcode'),
]
