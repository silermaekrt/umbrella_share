# 报修模块 - 数据模型
# 含 Report 报修申请表
from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.user.models import User  # 使用与 Order 相同的自定义 User 模型


class Report(models.Model):
    """报修申请表"""

    # 损坏类型枚举
    DAMAGE_TYPE_CHOICES = [
        ('UMBRELLA_SURFACE', '伞面破损'),
        ('UMBRELLA_BONE', '伞骨断裂'),
        ('UMBRELLA_HANDLE', '伞柄损坏'),
        ('OTHER', '其他'),
    ]

    # 报修状态枚举
    STATUS_CHOICES = [
        ('PENDING', '待审核'),
        ('REVIEWING', '审核中'),
        ('APPROVED', '已通过'),
        ('REJECTED', '已拒绝'),
    ]

    report_no = models.CharField(max_length=32, unique=True, verbose_name='报修单号')
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='reports',
        verbose_name='报修人'
    )
    order = models.ForeignKey(
        'order.Order',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reports',
        verbose_name='关联订单'
    )
    umbrella = models.ForeignKey(
        'umbrella.Umbrella',
        on_delete=models.CASCADE,
        related_name='reports',
        verbose_name='被报修雨伞'
    )
    damage_type = models.CharField(
        max_length=20,
        choices=DAMAGE_TYPE_CHOICES,
        verbose_name='损坏类型'
    )
    description = models.TextField(verbose_name='损坏描述')
    images = models.JSONField(default=list, verbose_name='现场照片URL数组')
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING',
        verbose_name='报修状态'
    )
    reviewer = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_reports',
        verbose_name='审核管理员'
    )
    reviewer_remark = models.TextField(blank=True, default='', verbose_name='审核备注')
    approved_at = models.DateTimeField(null=True, blank=True, verbose_name='审核时间')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'report'
        verbose_name = '报修申请'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'status'], name='idx_report_user_status'),
            models.Index(fields=['umbrella'], name='idx_report_umbrella'),
            models.Index(fields=['order'], name='idx_report_order'),
            models.Index(fields=['created_at'], name='idx_report_created'),
        ]

    def __str__(self):
        return f'{self.report_no} - {self.get_status_display()}'

    def save(self, *args, **kwargs):
        if not self.report_no:
            # 生成报修单号：RPT{YYYYMMDD}{序号}
            date_str = timezone.now().strftime('%Y%m%d')
            # 获取当天最大序号，保证序号连续
            last_report = Report.objects.filter(
                report_no__startswith=f'RPT{date_str}'
            ).order_by('-report_no').first()

            if last_report:
                last_seq = int(last_report.report_no[-4:])
                seq = last_seq + 1
            else:
                seq = 1

            self.report_no = f'RPT{date_str}{seq:04d}'
        super().save(*args, **kwargs)

