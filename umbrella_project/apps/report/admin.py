# -*- coding: utf-8 -*-
"""
报修模块 - 后台管理
含 Report 表的管理配置
"""
from django.contrib import admin
from .models import Report


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    """报修申请模型的后台管理配置"""

    # 列表页显示的字段
    list_display = [
        'id',
        'report_no',
        'user',
        'umbrella',
        'damage_type',
        'status',
        'reviewer',
        'created_at',
    ]

    # 列表页可点击的字段
    list_display_links = ['id', 'report_no']

    # 列表页筛选器
    list_filter = [
        'status',
        'damage_type',
        'created_at',
    ]

    # 列表页搜索字段
    search_fields = [
        'report_no',
        'user__openid',
        'user__nickname',
        'umbrella__code',
    ]

    # 每页显示数量
    list_per_page = 20

    # 日期层次结构
    date_hierarchy = 'created_at'

    # 关联对象的外键查找
    raw_id_fields = [
        'user',
        'order',
        'umbrella',
        'reviewer',
    ]

    # 排序方式
    ordering = ['-created_at']

    # 只读字段
    readonly_fields = [
        'report_no',
        'created_at',
        'updated_at',
    ]

    # 字段分组
    fieldsets = (
        ('报修信息', {
            'fields': ('report_no', 'status', 'damage_type', 'description')
        }),
        ('用户信息', {
            'fields': ('user',)
        }),
        ('关联信息', {
            'fields': ('order', 'umbrella'),
            'description': '关联订单和雨伞信息'
        }),
        ('现场照片', {
            'fields': ('images',),
            'classes': ('collapse',)
        }),
        ('审核信息', {
            'fields': ('reviewer', 'reviewer_remark', 'approved_at'),
            'classes': ('collapse',)
        }),
        ('时间信息', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def get_queryset(self, request):
        """优化查询性能，预取关联对象"""
        queryset = super().get_queryset(request)
        queryset = queryset.select_related(
            'user',
            'order',
            'umbrella',
            'reviewer',
        )
        return queryset

