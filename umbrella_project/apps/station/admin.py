# 站点模块 - 后台管理
# 含 Station 表的管理配置
from django.contrib import admin
from .models import Station


@admin.register(Station)
class StationAdmin(admin.ModelAdmin):
    """站点模型的后台管理配置"""

    # 列表页显示的字段
    list_display = [
        'name',
        'level',
        'status',
        'latitude',
        'longitude',
        'contact',
        'created_at',
    ]

    # 列表页可点击的字段
    list_display_links = ['name']

    # 列表页筛选器
    list_filter = [
        'status',
        'level',
        'created_at',
    ]

    # 列表页搜索字段
    search_fields = [
        'name',
        'address',
        'contact',
    ]

    # 每页显示数量
    list_per_page = 20

    # 日期层次结构（方便按日期筛选）
    date_hierarchy = 'created_at'

    # 排序方式（按名称和状态）
    ordering = ['name', 'status']

    # 只读字段（不允许修改）
    readonly_fields = [
        'created_at',
        'updated_at',
    ]

    # 字段分组（用于表单布局）
    fieldsets = (
        ('基本信息', {
            'fields': ('name', 'level', 'status')
        }),
        ('位置信息', {
            'fields': ('latitude', 'longitude', 'address'),
            'description': '填写精确的经纬度信息，便于地图定位'
        }),
        ('联系方式', {
            'fields': ('contact',)
        }),
        ('时间信息', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)  # 可折叠
        }),
    )

    # 在列表页显示数量统计
    show_full_result_count = True

    # 自定义模板
    save_on_top = True  # 在表单顶部也显示保存按钮
