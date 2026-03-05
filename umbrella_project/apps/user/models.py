# 用户模块 - 数据模型
from django.db import models


class User(models.Model):
    """用户模型"""

    # 信用等级枚举
    CREDIT_LEVEL_CHOICES = [
        ('EXCELLENT', '优秀'),
        ('GOOD', '良好'),
        ('NORMAL', '正常'),
        ('WARNING', '警告'),
        ('FROZEN', '冻结'),
    ]

    openid = models.CharField(max_length=64, unique=True, verbose_name='微信OpenID')
    nickname = models.CharField(max_length=50, blank=True, default='', verbose_name='昵称')
    avatar = models.CharField(max_length=255, blank=True, default='', verbose_name='头像URL')
    credit_score = models.IntegerField(default=80, verbose_name='信用分')
    credit_level = models.CharField(
        max_length=20,
        choices=CREDIT_LEVEL_CHOICES,
        default='NORMAL',
        verbose_name='信用等级'
    )
    total_rentals = models.IntegerField(default=0, verbose_name='累计借伞次数')
    total_returns = models.IntegerField(default=0, verbose_name='累计归还次数')
    consecutive_returns = models.IntegerField(default=0, verbose_name='连续按时归还次数')
    last_order_id = models.BigIntegerField(null=True, blank=True, verbose_name='最后订单ID')
    is_active = models.BooleanField(default=True, verbose_name='账号状态')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='注册时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'user'
        verbose_name = '用户'
        verbose_name_plural = verbose_name
        indexes = [
            models.Index(fields=['credit_score'], name='idx_user_credit_score'),
            models.Index(fields=['credit_level'], name='idx_user_credit_level'),
        ]

    def __str__(self):
        return f'User({self.openid})'
