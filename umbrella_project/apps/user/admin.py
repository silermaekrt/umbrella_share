# 用户模块 - 后台管理
# 含 User 表的管理配置
from django.contrib import admin
from django.contrib import messages
from django.db import transaction
from django.urls import path
import math
import random
import string
from datetime import datetime, timedelta

from .models import User


# ==================== Demo 数据管理 Admin Site ====================

class DemoDataAdminSite(admin.AdminSite):
    """Demo 数据管理后台"""
    site_header = 'Demo 数据管理'
    site_title = 'Demo 数据管理'
    index_title = '生成/删除测试数据'
    
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('', self.admin_view(self.index_view), name='index'),
            path('generate_user/', self.admin_view(self.generate_user_view), name='generate_user'),
            path('generate_stations/', self.admin_view(self.generate_stations_view), name='generate_stations'),
            path('generate_umbrellas/', self.admin_view(self.generate_umbrellas_view), name='generate_umbrellas'),
            path('generate_order/', self.admin_view(self.generate_order_view), name='generate_order'),
            path('cleanup_all/', self.admin_view(self.cleanup_all_view), name='cleanup_all'),
        ]
        return custom_urls
    
    def index_view(self, request, extra_context=None):
        """自定义管理首页"""
        from apps.station.models import Station
        from apps.umbrella.models import Umbrella
        from apps.order.models import Order
        
        context = {
            'title': 'Demo 数据管理',
            '站点数量': Station.objects.count(),
            '雨伞数量': Umbrella.objects.count(),
            '订单数量': Order.objects.count(),
            '用户数量': User.objects.count(),
            **(extra_context or {}),
        }
        return self._index(request, template_name='admin/demo_data_index.html', context=context)
    
    def generate_user_view(self, request):
        """生成测试用户"""
        from apps.user.models import User
        
        FIXED_OPENID = 'oGCxW6dG5LoqZ8L0-W4PNWhhZqT8'
        
        user, created = User.objects.update_or_create(
            openid=FIXED_OPENID,
            defaults={
                'nickname': '测试用户',
                'avatar': 'https://example.com/avatar/test.jpg',
                'credit_score': 80,
                'credit_level': 'GOOD',
                'total_rentals': 0,
                'total_returns': 0,
                'consecutive_returns': 0,
                'is_active': True,
            }
        )
        
        if created:
            messages.success(request, f'✓ 用户创建成功: {user.nickname}')
        else:
            messages.success(request, f'✓ 用户已更新: {user.nickname}')
        
        return self._index(request)
    
    def generate_stations_view(self, request):
        """生成站点"""
        from apps.station.models import Station
        
        # 获取参数
        center_lat = float(request.POST.get('lat', 39.9926))
        center_lng = float(request.POST.get('lng', 116.3242))
        count = int(request.POST.get('count', 10))
        
        station_name_templates = [
            '中央广场', '火车站', '地铁口', '大学城', '商业中心',
            '体育中心', '公园', '医院', '学校', '社区',
            '写字楼', '商场', '影院', '餐厅', '咖啡厅',
            '图书馆', '博物馆', '展览馆', '体育馆', '游泳池',
        ]
        
        existing_names = set(Station.objects.values_list('name', flat=True))
        
        stations = []
        created_count = 0
        skipped_count = 0
        
        for i in range(count):
            name = f'{station_name_templates[i % len(station_name_templates)]}{i+1:02d}号站'
            
            if name in existing_names:
                skipped_count += 1
                continue
            
            lat_range = 5 / 111.0
            lng_range = 5 / (111.0 * abs(math.cos(math.radians(center_lat))))
            
            latitude = round(center_lat + random.uniform(-lat_range, lat_range), 6)
            longitude = round(center_lng + random.uniform(-lng_range, lng_range), 6)
            
            stations.append(Station(
                name=name,
                latitude=latitude,
                longitude=longitude,
                level=random.choices(['A', 'B', 'C'], weights=[0.2, 0.5, 0.3])[0],
                status='NORMAL',
                address=f'{name}详细地址',
                contact=f'1380000{random.randint(10000, 99999)}',
            ))
            created_count += 1
        
        if stations:
            Station.objects.bulk_create(stations, ignore_conflicts=True)
        
        messages.success(
            request,
            f'✓ 站点处理完成: 新建 {created_count} 个, 跳过 {skipped_count} 个'
        )
        
        return self._index(request)
    
    def generate_umbrellas_view(self, request):
        """生成雨伞"""
        from apps.umbrella.models import Umbrella
        from apps.station.models import Station
        
        stations = list(Station.objects.all())
        if not stations:
            messages.error(request, '请先创建站点数据')
            return self._index(request)
        
        count = int(request.POST.get('count', 50))
        existing_codes = set(Umbrella.objects.values_list('code', flat=True))
        
        umbrellas = []
        created_count = 0
        skipped_count = 0
        
        for i in range(count):
            code = f'{i+1:08d}'
            
            if code in existing_codes:
                skipped_count += 1
                continue
            
            umbrellas.append(Umbrella(
                code=code,
                station=random.choice(stations),
                status=random.choices(['AVAILABLE', 'BORROWED', 'LOST'], weights=[0.6, 0.3, 0.1])[0],
                total_rentals=random.randint(0, 50),
            ))
            created_count += 1
        
        if umbrellas:
            Umbrella.objects.bulk_create(umbrellas, ignore_conflicts=True)
        
        messages.success(
            request,
            f'✓ 雨伞处理完成: 新建 {created_count} 把, 跳过 {skipped_count} 把'
        )
        
        return self._index(request)
    
    def generate_order_view(self, request):
        """生成借出订单"""
        from apps.umbrella.models import Umbrella
        from apps.station.models import Station
        from apps.order.models import Order
        
        FIXED_OPENID = 'oGCxW6dG5LoqZ8L0-W4PNWhhZqT8'
        
        user = User.objects.filter(openid=FIXED_OPENID).first()
        if not user:
            messages.error(request, '请先创建测试用户')
            return self._index(request)
        
        # 检查是否已有借出中的订单
        existing = Order.objects.filter(user=user, status='RENTING').first()
        if existing:
            messages.warning(request, f'⏭ 用户已有借出中的订单: {existing.order_no}')
            return self._index(request)
        
        available_umbrellas = list(Umbrella.objects.filter(status='AVAILABLE'))
        if not available_umbrellas:
            messages.error(request, '没有可用的雨伞')
            return self._index(request)
        
        stations = list(Station.objects.all())
        if not stations:
            messages.error(request, '没有可用站点')
            return self._index(request)
        
        # 生成订单
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        random_suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=14))
        order_no = f'UMB{timestamp}{random_suffix}'
        
        umbrella = available_umbrellas[Order.objects.filter(user=user, status='RETURNED').count() % len(available_umbrellas)]
        station = random.choice(stations)
        started_at = datetime.now() - timedelta(days=random.randint(0, 7), hours=random.randint(0, 23))
        
        order = Order.objects.create(
            order_no=order_no,
            user=user,
            umbrella=umbrella,
            station_borrow=station,
            station_return=None,
            status='RENTING',
            started_at=started_at,
        )
        
        # 更新雨伞状态
        umbrella.status = 'BORROWED'
        umbrella.save(update_fields=['status'])
        
        messages.success(
            request,
            f'✓ 订单创建成功: {order.order_no} (雨伞: {umbrella.code})'
        )
        
        return self._index(request)
    
    def cleanup_all_view(self, request):
        """清理所有数据"""
        from apps.station.models import Station
        from apps.umbrella.models import Umbrella
        from apps.order.models import Order
        
        deleted_orders = Order.objects.all().delete()[0]
        deleted_umbrellas = Umbrella.objects.all().delete()[0]
        deleted_stations = Station.objects.all().delete()[0]
        
        messages.success(
            request,
            f'✓ 已删除: 订单 {deleted_orders} 条, 雨伞 {deleted_umbrellas} 把, 站点 {deleted_stations} 个'
        )
        
        return self._index(request)


demo_data_site = DemoDataAdminSite(name='demo_data_admin')


# ==================== 用户管理 ====================

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    """用户模型的后台管理配置"""

    # 列表页显示的字段
    list_display = [
        'openid',
        'nickname',
        'credit_score',
        'credit_level',
        'total_rentals',
        'total_returns',
        'consecutive_returns',
        'is_active',
        'created_at',
    ]

    # 列表页可点击的字段
    list_display_links = ['openid']

    # 列表页筛选器
    list_filter = [
        'credit_level',
        'is_active',
        'created_at',
    ]

    # 列表页搜索字段
    search_fields = [
        'openid',
        'nickname',
    ]

    # 每页显示数量
    list_per_page = 20

    # 日期层次结构（方便按日期筛选）
    date_hierarchy = 'created_at'

    # 排序方式（按信用分和时间）
    ordering = ['-credit_score', '-created_at']

    # 只读字段（不允许修改）
    readonly_fields = [
        'openid',
        'total_rentals',
        'total_returns',
        'consecutive_returns',
        'created_at',
        'updated_at',
    ]

    # 字段分组（用于表单布局）
    fieldsets = (
        ('基本信息', {
            'fields': ('openid', 'nickname', 'avatar', 'is_active')
        }),
        ('信用信息', {
            'fields': ('credit_score', 'credit_level'),
            'description': '用户的信用评分和等级，信用分范围0-150'
        }),
        ('借还统计', {
            'fields': ('total_rentals', 'total_returns', 'consecutive_returns'),
            'description': '用户的借还伞统计数据'
        }),
        ('关联信息', {
            'fields': ('last_order_id',),
            'classes': ('collapse',)
        }),
        ('时间信息', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    # 在列表页显示数量统计
    show_full_result_count = True

    # 自定义模板
    save_on_top = True

    # Admin Actions
    actions = ['generate_demo_user', 'cleanup_all_data']

    def get_readonly_fields(self, request, obj=None):
        """根据用户权限动态设置只读字段"""
        readonly_fields = super().get_readonly_fields(request, obj)
        if not request.user.is_superuser:
            readonly_fields = list(readonly_fields)
            if 'openid' not in readonly_fields:
                readonly_fields.append('openid')
        return readonly_fields

    def get_queryset(self, request):
        """优化查询性能"""
        return super().get_queryset(request)

    def has_delete_permission(self, request, obj=None):
        """限制删除用户权限"""
        if not request.user.is_superuser:
            return False
        return super().has_delete_permission(request, obj)

    # ==================== Actions ====================

    def generate_demo_user(self, request, queryset):
        """生成/更新测试用户"""
        FIXED_OPENID = 'oGCxW6dG5LoqZ8L0-W4PNWhhZqT8'
        
        user, created = User.objects.update_or_create(
            openid=FIXED_OPENID,
            defaults={
                'nickname': '测试用户',
                'avatar': 'https://example.com/avatar/test.jpg',
                'credit_score': 80,
                'credit_level': 'GOOD',
                'total_rentals': 0,
                'total_returns': 0,
                'consecutive_returns': 0,
                'is_active': True,
            }
        )
        
        if created:
            messages.success(request, f'✓ 用户创建成功: {user.nickname}')
        else:
            messages.success(request, f'✓ 用户已更新: {user.nickname}')
    
    generate_demo_user.short_description = '生成/更新测试用户'
    generate_demo_user.description = '生成或更新固定 OpenID 的测试用户'

    def cleanup_all_data(self, request, queryset):
        """清理所有测试数据"""
        from apps.station.models import Station
        from apps.umbrella.models import Umbrella
        from apps.order.models import Order
        
        deleted_orders = Order.objects.all().delete()[0]
        deleted_umbrellas = Umbrella.objects.all().delete()[0]
        deleted_stations = Station.objects.all().delete()[0]
        
        messages.success(
            request, 
            f'✓ 已删除: 订单 {deleted_orders} 条, 雨伞 {deleted_umbrellas} 把, 站点 {deleted_stations} 个'
        )
    
    cleanup_all_data.short_description = '清理所有测试数据'
    cleanup_all_data.description = '删除所有站点、雨伞和订单数据，保留用户'
