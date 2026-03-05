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

    支持两种参数格式：
    1. 字符串参数（已有头像URL）: avatar="https://..."
    2. 文件上传（微信临时路径上传）: avatar=InMemoryUploadedFile/UploadedFile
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
        help_text="用户头像URL（仅新用户注册时有效）或文件上传"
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


class UpdateUserInfoSerializer(serializers.Serializer):
    """
    更新用户信息请求
    接口: POST /api/v1/user/update_info
    用于完善用户信息（昵称和头像），不创建新用户
    """
    user_id = serializers.IntegerField(
        required=True,
        help_text="用户ID"
    )
    nickname = serializers.CharField(
        max_length=50,
        required=False,
        allow_blank=True,
        help_text="用户昵称"
    )
    avatar = serializers.CharField(
        max_length=255,
        required=False,
        allow_blank=True,
        help_text="用户头像URL（必须是已上传到后端的静态资源URL）"
    )

    def validate_user_id(self, value):
        """验证用户ID存在"""
        from apps.user.models import User
        if not User.objects.filter(id=value, is_active=True).exists():
            raise serializers.ValidationError(_("用户不存在"))
        return value

    def validate_nickname(self, value):
        """验证昵称长度"""
        if value and len(value) > 50:
            raise serializers.ValidationError(_("昵称长度不能超过50字符"))
        return value


class UpdateAvatarSerializer(serializers.Serializer):
    """
    更换用户头像请求
    接口: PUT /api/v1/user/avatar
    """
    avatar = serializers.FileField(
        required=True,
        help_text="头像图片文件（≤2MB），支持 JPG/PNG/GIF/WEBP"
    )

    def validate_avatar(self, value):
        """验证头像文件"""
        from apps.user.services import validate_avatar_file
        is_valid, error_message = validate_avatar_file(value)
        if not is_valid:
            raise serializers.ValidationError(_(error_message))
        return value