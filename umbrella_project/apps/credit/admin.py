# -*- coding: utf-8 -*-
"""
信用分模块 - 后台管理
含 CreditLog 表的管理配置
"""
from django.contrib import admin
from .models import CreditLog


@admin.register(CreditLog)
class CreditLogAdmin(admin.ModelAdmin):
    """信用分变动记录模型的后台管理配置"""

    # 列表页显示的字段
    list_display = [
        'id',
        'user',
        'change_type',
        'change_amount',
        'before_score',
        'after_score',
        'related_type',
        'related_id',
        'created_at',
    ]

    # 列表页可点击的字段
    list_display_links = ['id', 'user']

    # 列表页筛选器
    list_filter = [
        'change_type',
        'related_type',
        'created_at',
    ]

    # 列表页搜索字段
    search_fields = [
        'user__openid',
        'user__nickname',
        'related_id',
    ]

    # 每页显示数量
    list_per_page = 20

    # 关联对象的外键查找
    raw_id_fields = [
        'user',
        'admin',
    ]

    # 排序方式
    ordering = ['-created_at']

    # 只读字段
    readonly_fields = [
        'user',
        'admin',
        'change_type',
        'change_amount',
        'before_score',
        'after_score',
        'related_type',
        'related_id',
        'created_at',
    ]

    # 字段分组
    fieldsets = (
        ('用户信息', {
            'fields': ('user', 'admin')
        }),
        ('变动信息', {
            'fields': ('change_type', 'change_amount', 'before_score', 'after_score')
        }),
        ('关联业务', {
            'fields': ('related_type', 'related_id')
        }),
        ('时间信息', {
            'fields': ('created_at',)
        }),
    )

    def get_queryset(self, request):
        """优化查询性能"""
        queryset = super().get_queryset(request)
        queryset = queryset.select_related('user', 'admin')
        return queryset

