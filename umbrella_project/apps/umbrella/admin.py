# 雨伞模块 - 后台管理
# 含 Umbrella 表的管理配置
from django.contrib import admin
from django.utils.html import format_html
from django.utils.timesince import timesince
from django.utils.timezone import localtime
from core.constants import TF
from .models import Umbrella


@admin.register(Umbrella)
class UmbrellaAdmin(admin.ModelAdmin):
    """雨伞模型的后台管理配置"""

    # 列表页显示的字段
    list_display = [
        'code',
        'status_colored',
        'station_link',
        'total_rentals',
        'created_at_timesince',
    ]

    # 列表页可点击的字段
    list_display_links = ['code']

    # 列表页筛选器
    list_filter = [
        'status',
        'station',
        'created_at',
    ]

    # 列表页搜索字段
    search_fields = [
        'code',
        'station__name',
    ]

    # 每页显示数量
    list_per_page = 20

    # 日期层次结构（方便按日期筛选）
    date_hierarchy = 'created_at'

    # 关联对象的外键查找（使用弹出窗口）
    raw_id_fields = ['station']

    # 排序方式（按状态创建和时间）
    ordering = ['status', '-created_at']

    # 只读字段（不允许修改）
    readonly_fields = [
        'total_rentals',
        'created_at',
        'updated_at',
    ]

    # 字段分组（用于表单布局）
    fieldsets = (
        ('基本信息', {
            'fields': ('code', 'status', 'station')
        }),
        ('统计数据', {
            'fields': ('total_rentals',)
        }),
        ('时间信息', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)  # 可折叠
        }),
    )

    # 在列表页显示数量统计
    show_full_result_count = True

    # 自定义模板
    save_on_top = True

    # ========== 自定义方法 ==========

    def status_colored(self, obj):
        """在列表中显示带颜色的状态"""
        colors = {
            'AVAILABLE': 'green',
            'BORROWED': 'orange',
            'LOST': 'red',
        }
        color = colors.get(obj.status, 'black')
        status_map = {
            'AVAILABLE': '可用',
            'BORROWED': '已借出',
            'LOST': '丢失',
        }
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            status_map.get(obj.status, obj.status)
        )
    status_colored.short_description = '状态'
    status_colored.admin_order_field = 'status'

    def station_link(self, obj):
        """显示站点的可点击链接"""
        if obj.station:
            return format_html(
                '<a href="/admin/station/station/{}/change/">{}</a>',
                obj.station.id,
                obj.station.name
            )
        return '-'
    station_link.short_description = '所属站点'
    station_link.admin_order_field = 'station__name'

    def created_at_timesince(self, obj):
        """显示相对时间"""
        if obj.created_at:
            return format_html(
                '<span title="{}">{}</span>',
                localtime(obj.created_at).strftime(TF.FULL_DATETIME),
                timesince(obj.created_at) + '前'
            )
        return '-'
    created_at_timesince.short_description = '入库时间'
    created_at_timesince.admin_order_field = 'created_at'

    # ========== 自定义动作 ==========

    actions = [
        'mark_available',
        'mark_borrowed',
        'mark_lost',
    ]

    def mark_available(self, request, queryset):
        """批量标记为可用"""
        updated = queryset.update(status='AVAILABLE')
        self.message_user(request, f'成功将 {updated} 把雨伞标记为可用')
    mark_available.short_description = '批量标记为可用'

    def mark_borrowed(self, request, queryset):
        """批量标记为已借出"""
        updated = queryset.update(status='BORROWED')
        self.message_user(request, f'成功将 {updated} 把雨伞标记为已借出')
    mark_borrowed.short_description = '批量标记为已借出'

    def mark_lost(self, request, queryset):
        """批量标记为丢失"""
        updated = queryset.update(status='LOST')
        self.message_user(request, f'成功将 {updated} 把雨伞标记为丢失')
    mark_lost.short_description = '批量标记为丢失'

    def get_queryset(self, request):
        """优化查询性能，预取关联对象"""
        queryset = super().get_queryset(request)
        queryset = queryset.select_related('station')
        return queryset

    def get_readonly_fields(self, request, obj=None):
        """根据权限动态设置只读字段"""
        readonly_fields = super().get_readonly_fields(request, obj)
        if not request.user.is_superuser:
            # 非超级用户不能修改雨伞编码
            readonly_fields = list(readonly_fields)
            if 'code' not in readonly_fields:
                readonly_fields.append('code')
        return readonly_fields

    def has_delete_permission(self, request, obj=None):
        """限制删除权限"""
        if not request.user.is_superuser:
            return False
        return super().has_delete_permission(request, obj)
