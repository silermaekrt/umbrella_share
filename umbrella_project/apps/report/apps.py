# -*- coding: utf-8 -*-
"""
报修模块 - 应用配置
"""
from django.apps import AppConfig


class ReportConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.report'
    verbose_name = '报修模块'

    def ready(self):
        """
        应用准备就绪时加载信号处理器
        """
        # 导入 signals.py 注册信号处理器
        from . import signals  # noqa: F401

