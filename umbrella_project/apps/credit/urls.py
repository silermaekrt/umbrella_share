# -*- coding: utf-8 -*-
"""
信用分模块 - URL 路由配置
"""
from django.urls import path

from .views import UserCreditView, CreditLogsView

urlpatterns = [
    # 获取用户信用分
    path('user/credit/', UserCreditView.as_view(), name='user-credit'),
    # 信用分变动记录列表
    path('credits/logs/', CreditLogsView.as_view(), name='credit-logs'),
]

