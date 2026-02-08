# -*- coding: utf-8 -*-
"""
用户模块 - 序列化器
严格1:1对齐接口文档2的请求/响应参数
"""
from rest_framework import serializers
from django.utils.translation import gettext_lazy as _




# ==================== 请求序列化器 ====================

class WxLoginSerializer(serializers.Serializer):
    """
    微信登录/注册请求
    接口: POST /api/v1/user/wx_login
    """
    js_code = serializers.CharField(
        max_length=128,
        required=True,
        help_text="微信登录凭证code"
    )
    nickname = serializers.CharField(
        max_length=50,
        required=False,
        allow_blank=True,
        default='',
        help_text="用户昵称（仅新用户注册时有效）"
    )
    avatar = serializers.CharField(
        max_length=255,
        required=False,
        allow_blank=True,
        default='',
        help_text="用户头像URL（仅新用户注册时有效）"
    )

    def validate_js_code(self, value):
        """验证js_code不为空"""
        if not value or not value.strip():
            raise serializers.ValidationError(_("js_code不能为空"))
        return value.strip()

    def validate_nickname(self, value):
        """验证昵称长度"""
        if value and len(value) > 50:
            raise serializers.ValidationError(_("昵称长度不能超过50字符"))
        return value