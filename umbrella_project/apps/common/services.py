# 通用模块 - 服务层

# -*- coding: utf-8 -*-
"""
通用模块业务服务层
跨模块共享的工具函数
"""

import logging

from core.constants import (
    Credit,
    CreditLevel,
)

logger = logging.getLogger(__name__)


def get_credit_level_rules():
    """
    获取信用分等级计算规则

    Returns:
        list: 等级规则列表
    """
    return [
        {
            'level': CreditLevel.EXCELLENT.value,
            'min_score': Credit.LEVEL_EXCELLENT_MIN,
            'max_score': Credit.LEVEL_EXCELLENT_MAX,
            'description': '信用极好',
            'benefits': ['可借2把', '雨伞优先选择']
        },
        {
            'level': CreditLevel.GOOD.value,
            'min_score': Credit.LEVEL_GOOD_MIN,
            'max_score': Credit.LEVEL_GOOD_MAX,
            'description': '信用良好',
            'benefits': ['正常借伞']
        },
        {
            'level': CreditLevel.NORMAL.value,
            'min_score': Credit.LEVEL_NORMAL_MIN,
            'max_score': Credit.LEVEL_NORMAL_MAX,
            'description': '信用一般',
            'benefits': ['正常借伞']
        },
        {
            'level': CreditLevel.WARNING.value,
            'min_score': Credit.LEVEL_WARNING_MIN,
            'max_score': Credit.LEVEL_WARNING_MAX,
            'description': '信用警告',
            'benefits': ['限制借伞次数']
        },
        {
            'level': CreditLevel.FROZEN.value,
            'min_score': Credit.LEVEL_FROZEN_MIN,
            'max_score': Credit.LEVEL_FROZEN_MAX,
            'description': '信用冻结',
            'benefits': ['禁止借伞']
        }
    ]


def get_business_constants():
    """
    获取业务规则常量

    Returns:
        dict: 业务常量配置
    """
    from core.constants import (
        Credit,
        Order,
    )

    return {
        'credit': {
            'initial_score': Credit.INITIAL,
            'max_score': Credit.MAX,
            'min_borrow_score': Credit.BORROW_THRESHOLD,
            'on_time_return_bonus': Credit.BONUS_ON_TIME_RETURN,
            'milestone_bonus': Credit.BONUS_MILESTONE,
            'consecutive_bonus': Credit.BONUS_CONSECUTIVE,
            'overdue_24h_deduct': Credit.DEDUCT_OVERDUE_24H,
            'overdue_24h_plus_deduct': Credit.DEDUCT_OVERDUE_24H_PLUS,
            'not_return_deduct': Credit.DEDUCT_NOT_RETURN,
        },
        'order': {
            'overdue_threshold_hours': Order.OVERDUE_THRESHOLD_HOURS,
            'force_close_days': Order.FORCE_CLOSE_DAYS,
            'check_interval_minutes': Order.CHECK_INTERVAL_MINUTES,
        }
    }