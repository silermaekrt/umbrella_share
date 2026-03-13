# 雨伞模块 - 数据模型
# 含 Umbrella 表
from django.db import models
from apps.station.models import Station

class Umbrella(models.Model):
    """雨伞模型"""

    # 雨伞状态枚举（修复：添加 MAINTENANCE 状态，与 constants.py 中的 UmbrellaStatus 枚举保持一致）
    STATUS_CHOICES = [
        ('AVAILABLE', '可用'),
        ('BORROWED', '已借出'),
        ('MAINTENANCE', '维修中'),
        ('LOST', '丢失'),
    ]

    code = models.CharField(max_length=50, unique=True, verbose_name='雨伞编码')
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='AVAILABLE',
        verbose_name='雨伞状态'
    )
    station = models.ForeignKey(
        Station,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='umbrellas',
        verbose_name='所属站点'
    )
    total_rentals = models.IntegerField(default=0, verbose_name='累计借出次数')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='入库时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'umbrella'
        verbose_name = '雨伞'
        verbose_name_plural = verbose_name
        indexes = [
            models.Index(fields=['status'], name='idx_umbrella_status'),
            models.Index(fields=['station', 'status'], name='idx_umbrella_station_status'),
        ]

    def __str__(self):
        return f'Umbrella({self.code})'
