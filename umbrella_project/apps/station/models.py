# 站点模块 - 数据模型
# 含 Station 表
from django.db import models


class Station(models.Model):
    """站点模型"""

    # 站点状态枚举
    STATUS_CHOICES = [
        ('NORMAL', '正常'),
        ('DISABLED', '禁用'),
    ]

    name = models.CharField(max_length=100, verbose_name='站点名称')
    latitude = models.DecimalField(max_digits=10, decimal_places=6, verbose_name='纬度')
    longitude = models.DecimalField(max_digits=10, decimal_places=6, verbose_name='经度')
    level = models.CharField(max_length=10, blank=True, default='', verbose_name='站点等级')
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='NORMAL',
        verbose_name='站点状态'
    )
    address = models.CharField(max_length=255, blank=True, default='', verbose_name='详细地址')
    contact = models.CharField(max_length=50, blank=True, default='', verbose_name='联系电话')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'station'
        verbose_name = '站点'
        verbose_name_plural = verbose_name
        indexes = [
            models.Index(fields=['status', 'level'], name='idx_station_status_level'),
            models.Index(fields=['latitude', 'longitude'], name='idx_station_location'),
        ]

    def __str__(self):
        return f'Station({self.name})'
