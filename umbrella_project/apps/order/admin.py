# 订单模块 - 后台管理
# 含 Order 表的管理配置
from django.contrib import admin
from .models import Order


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """订单模型的后台管理配置"""

    # 列表页显示的字段
    list_display = [
        'order_no',
        'user',
        'umbrella',
        'station_borrow',
        'status',
        'started_at',
        'ended_at',
        'is_overdue',
        'created_at',
    ]

    # 列表页可点击的字段
    list_display_links = ['order_no']

    # 列表页筛选器
    list_filter = [
        'status',
        'is_overdue',
        'credit_deducted',
        'started_at',
        'created_at',
    ]

    # 列表页搜索字段
    search_fields = [
        'order_no',
        'user__openid',
        'user__nickname',
        'umbrella__code',
    ]

    # 每页显示数量
    list_per_page = 20

    # 日期层次结构（方便按日期筛选）
    date_hierarchy = 'started_at'

    # 关联对象的外键查找（使用弹出窗口）
    raw_id_fields = [
        'user',
        'umbrella',
        'station_borrow',
        'station_return',
    ]

    # 排序方式（按借伞时间和状态）
    ordering = ['-started_at', '-created_at']

    # 只读字段（不允许修改）
    readonly_fields = [
        'order_no',
        'started_at',
        'is_overdue',
        'overdue_hours',
        'created_at',
        'updated_at',
    ]

    # 字段分组（用于表单布局）
    fieldsets = (
        ('订单信息', {
            'fields': ('order_no', 'status')
        }),
        ('用户信息', {
            'fields': ('user',)
        }),
        ('雨伞信息', {
            'fields': ('umbrella',)
        }),
        ('借还站点', {
            'fields': ('station_borrow', 'station_return'),
            'description': '借伞站点和还伞站点信息'
        }),
        ('时间信息', {
            'fields': ('started_at', 'ended_at'),
            'description': '借伞时间和还伞时间'
        }),
        ('逾期信息', {
            'fields': ('is_overdue', 'overdue_hours'),
            'classes': ('collapse',)  # 可折叠
        }),
        ('信用信息', {
            'fields': ('credit_deducted',),
            'classes': ('collapse',)  # 可折叠
        }),
        ('系统信息', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)  # 可折叠
        }),
    )

    # 在列表页显示数量统计
    show_full_result_count = True

    # 自定义模板
    save_on_top = True  # 在表单顶部也显示保存按钮

    def get_queryset(self, request):
        """优化查询性能，预取关联对象"""
        queryset = super().get_queryset(request)
        queryset = queryset.select_related(
            'user',
            'umbrella',
            'station_borrow',
            'station_return',
        )
        return queryset

    def get_readonly_fields(self, request, obj=None):
        """根据用户权限动态设置只读字段"""
        readonly_fields = super().get_readonly_fields(request, obj)
        if not request.user.is_superuser:
            # 非超级用户不能修改订单号
            readonly_fields = list(readonly_fields)
            if 'order_no' not in readonly_fields:
                readonly_fields.append('order_no')
        return readonly_fields
