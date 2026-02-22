# 信用分模块 - 数据模型
# 含 CreditLog 信用分变动记录表
from django.db import models
from django.conf import settings

from apps.user.models import User  # 使用与 Order、Report 相同的自定义 User 模型


class CreditLog(models.Model):
    """信用分变动记录表"""

    # 关联业务类型
    RELATED_TYPE_CHOICES = [
        ('ORDER', '订单'),
        ('REPORT', '报修单'),
    ]

    user = models.ForeignKey(
        User,  # 直接使用 apps.user.models.User
        on_delete=models.CASCADE,
        related_name='credit_logs',
        verbose_name='用户'
    )
    admin = models.ForeignKey(
        User,  # 直接使用 apps.user.models.User
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='admin_credit_logs',
        verbose_name='管理员'
    )
    change_type = models.CharField(max_length=30, verbose_name='变动类型')
    change_amount = models.IntegerField(verbose_name='变动分数')
    before_score = models.IntegerField(verbose_name='变动前分数')
    after_score = models.IntegerField(verbose_name='变动后分数')
    related_type = models.CharField(
        max_length=20,
        choices=RELATED_TYPE_CHOICES,
        null=True,
        blank=True,
        verbose_name='关联业务类型'
    )
    related_id = models.BigIntegerField(null=True, blank=True, verbose_name='关联业务ID')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'credit_log'
        verbose_name = '信用分变动记录'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'created_at'], name='idx_credit_log_user_created'),
            models.Index(fields=['change_type'], name='idx_credit_log_change_type'),
            models.Index(fields=['related_type', 'related_id'], name='idx_credit_log_related'),
        ]

    def __str__(self):
        return f'{self.user.nickname if self.user else "Unknown"} - {self.change_type} - {self.change_amount:+d}'

