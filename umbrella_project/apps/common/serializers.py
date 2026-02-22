# 通用模块 - 序列化器

# -*- coding: utf-8 -*-
"""
通用模块 - 序列化器
严格1:1对齐接口文档8的请求/响应参数
无用户个性化信息，全为系统静态配置/规则查询
"""
from rest_framework import serializers






# ==================== 辅助方法 ====================

def get_credit_level_rules() -> list:
    """
    获取信用等级规则列表

    Returns:
        list: 信用等级规则列表
    """
    return [
        {
            "level": "EXCELLENT",
            "min_score": 120,
            "max_score": 150,
            "description": "信用极好",
            "benefits": ["可借2把", "雨伞优先选择"]
        },
        {
            "level": "GOOD",
            "min_score": 100,
            "max_score": 119,
            "description": "信用良好",
            "benefits": ["正常借伞"]
        },
        {
            "level": "NORMAL",
            "min_score": 80,
            "max_score": 99,
            "description": "信用一般",
            "benefits": ["正常借伞"]
        },
        {
            "level": "WARNING",
            "min_score": 60,
            "max_score": 79,
            "description": "信用警告",
            "benefits": ["限制借伞次数"]
        },
        {
            "level": "FROZEN",
            "min_score": 0,
            "max_score": 59,
            "description": "信用冻结",
            "benefits": ["禁止借伞"]
        }
    ]


def get_business_constants() -> dict:
    """
    获取业务规则常量
    
    Returns:
        dict: 业务规则常量
    """
    return {
        "credit": {
            "initial_score": 80,
            "min_borrow_score": 60,
            "max_score": 150,
            "on_time_return_bonus": 1,
            "milestone_bonus": 3,
            "consecutive_bonus": 5,
            "overdue_24h_deduct": 5,
            "overdue_24h_plus_deduct": 20,
            "not_return_deduct": 50
        },
        "order": {
            "overdue_threshold_hours": 24,
            "force_close_days": 7,
            "check_interval_minutes": 60
        }
    }