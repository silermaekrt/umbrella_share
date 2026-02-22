# -*- coding: utf-8 -*-
"""
站点模块 - 路由层
接口路径、请求方式1:1对齐接口文档
"""

from django.urls import path

from apps.station.views import NearbyStationsView, StationDetailView, StationUmbrellasView

urlpatterns = [
    # 6.1 附近站点查询
    path('stations/nearby', NearbyStationsView.as_view(), name='stations_nearby'),
    
    # 6.2 站点详情查询
    path('stations/<int:station_id>', StationDetailView.as_view(), name='station_detail'),
    
    # 6.3 站点可用雨伞列表
    path('stations/<int:station_id>/umbrellas', StationUmbrellasView.as_view(), name='station_umbrellas'),
]
