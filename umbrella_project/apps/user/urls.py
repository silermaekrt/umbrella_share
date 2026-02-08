# -*- coding: utf-8 -*-
"""
用户模块 - 路由层
接口路径、请求方式1:1对齐接口文档
"""

from django.urls import path

from apps.user.views import WxLoginView, UserProfileView, UserCreditView

urlpatterns = [
    # 2.1 微信登录/注册
    path('user/wx_login', WxLoginView.as_view(), name='wx_login'),
    
    # 2.2 用户基础信息查询
    path('user/profile', UserProfileView.as_view(), name='user_profile'),
    
    # 2.3 用户信用分/等级查询
    path('user/credit', UserCreditView.as_view(), name='user_credit'),
]
