# -*- coding: utf-8 -*-
"""
通用模块 - 路由层
接口路径、请求方式1:1对齐接口文档
"""

from django.urls import path

from apps.common.views import CreditLevelRulesView, BusinessConstantsView

urlpatterns = [
    # 8.1 信用分等级计算规则查询
    path('rules/credit-levels', CreditLevelRulesView.as_view(), name='credit_level_rules'),
    
    # 8.2 业务规则常量查询
    path('rules/constants', BusinessConstantsView.as_view(), name='business_constants'),
]
