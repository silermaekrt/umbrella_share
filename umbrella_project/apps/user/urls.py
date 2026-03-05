# -*- coding: utf-8 -*-
"""
用户模块 - 路由层
接口路径、请求方式1:1对齐接口文档
"""

from django.urls import path

from apps.user.views import WxLoginView, UserProfileView, UserCreditView, UpdateAvatarView, UpdateUserInfoView, UploadAvatarBase64View

urlpatterns = [
    # 2.1 微信登录/注册
    path('user/wx_login', WxLoginView.as_view(), name='wx_login'),

    # 2.2 用户基础信息查询
    path('user/profile', UserProfileView.as_view(), name='user_profile'),

    # 2.3 用户信用分/等级查询
    path('user/credit', UserCreditView.as_view(), name='user_credit'),

    # 2.4 更换用户头像
    path('user/avatar', UpdateAvatarView.as_view(), name='update_avatar'),

    # 2.4.1 Base64 格式上传头像（兼容微信临时文件失效）
    path('user/avatar_base64', UploadAvatarBase64View.as_view(), name='upload_avatar_base64'),

    # 2.5 更新用户信息（昵称和头像）
    path('user/update_info', UpdateUserInfoView.as_view(), name='update_user_info'),
]
