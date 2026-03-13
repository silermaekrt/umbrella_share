# 订单模块 - 数据模型
# 含 Order 核心表
from django.db import models
from apps.user.models import User  # 显式导入 User 模型
from apps.station.models import Station  # 显式导入 Station 模型
from apps.umbrella.models import Umbrella  # 显式导入 Umbrella 模型

class Order(models.Model):
    """订单模型"""

    # 订单状态枚举
    STATUS_CHOICES = [
        ('RENTING', '借伞中'),
        ('RETURNED', '已归还'),
    ]

    order_no = models.CharField(max_length=32, unique=True, verbose_name='订单号')

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')

    umbrella = models.ForeignKey(
        'umbrella.Umbrella',
        on_delete=models.CASCADE,
        related_name='orders',
        verbose_name='雨伞'
    )
    station_borrow = models.ForeignKey(
        Station,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='borrow_orders',
        verbose_name='借伞站点'
    )
    station_return = models.ForeignKey(
        Station,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='return_orders',
        verbose_name='还伞站点'
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='RENTING',
        verbose_name='订单状态'
    )
    started_at = models.DateTimeField(verbose_name='借伞时间')
    ended_at = models.DateTimeField(null=True, blank=True, verbose_name='还伞时间')
    is_overdue = models.BooleanField(default=False, verbose_name='是否逾期')
    overdue_hours = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True, verbose_name='逾期时长（小时）')
    credit_deducted = models.BooleanField(default=False, verbose_name='信用分是否已扣除')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'order'
        verbose_name = '订单'
        verbose_name_plural = verbose_name
        indexes = [
            models.Index(fields=['user', 'status', 'created_at'], name='idx_order_user_status'),
            models.Index(fields=['order_no'], name='idx_order_no'),
            models.Index(fields=['umbrella', 'status'], name='idx_order_umbrella_status'),
            models.Index(fields=['started_at'], name='idx_order_started_at'),
        ]

    def __str__(self):
        return f'Order({self.order_no})'
