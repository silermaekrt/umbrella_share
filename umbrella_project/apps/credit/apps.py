# -*- coding: utf-8 -*-
"""
信用分模块 - 应用配置
"""
from django.apps import AppConfig


class CreditConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.credit'
    verbose_name = '信用分模块'

