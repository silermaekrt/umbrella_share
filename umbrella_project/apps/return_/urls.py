# -*- coding: utf-8 -*-
"""
还伞模块 - 路由层
接口路径、请求方式1:1对齐接口文档
"""

from django.urls import path

from apps.return_.views import ReturnUmbrellaView, ReturnResultView

urlpatterns = [
    # 4.1 还伞操作
    path('umbrellas/return_', ReturnUmbrellaView.as_view(), name='return_umbrella'),
    
    # 4.2 还伞结果查询
    path('umbrellas/return_/result', ReturnResultView.as_view(), name='return_result'),
]
