# 订单模块 - 服务层

# -*- coding: utf-8 -*-
"""
订单模块业务服务层
用户订单查询、强制买断
"""

import logging
from datetime import timedelta
from typing import Optional, Dict, Any, List

from django.db import transaction
from django.db.models import QuerySet
from django.utils import timezone
from django.utils.timezone import localtime

from core.exceptions import BusinessException
from core.constants import (
    ErrorCode as EC,
    OrderStatus as OC,
    UmbrellaStatus as UC,
    Credit as CreditConfig,
    TF,
)

from apps.order.models import Order


from apps.user.services import update_credit_score


logger = logging.getLogger(__name__)


def get_user_orders(
        user_id: int,
        status: Optional[str] = None
) -> QuerySet:
    """
    获取用户订单查询集

    Args:
        user_id: 用户ID
        status: 订单状态筛选（可选）

    Returns:
        QuerySet: 订单查询集（未分页）
    """
    # 构建查询条件，使用select_related预加载关联，避免N+1查询
    queryset = Order.objects.select_related(
        'umbrella',
        'station_borrow',
        'station_return'
    ).filter(user_id=user_id)

    if status:
        if status not in [OC.RENTING.value, OC.RETURNED.value]:
            raise BusinessException(
                code=EC.PARAM_ERROR,
                message="无效的订单状态"
            )
        queryset = queryset.filter(status=status)
        
        # 根据状态添加对应排序
        if status == OC.RENTING.value:
            # 借出中：按借出时间倒序（最近借出的排最前）
            queryset = queryset.order_by('-started_at')
        else:
            # 已归还：按归还时间倒序（最近归还的排最前）
            queryset = queryset.order_by('-ended_at')
    else:
        # 全部订单：借出中的在最前面，已归还的按归还时间倒序
        # 使用 annotate + Case 实现复杂排序
        from django.db.models import Case, When, IntegerField
        # 借出中订单排最前面（sort_time=0），已归还订单排后面（sort_time=1）
        # 已归还订单按 ended_at 倒序（最近归还的在前面）
        queryset = queryset.annotate(
            sort_time=Case(
                When(status=OC.RENTING.value, then=0),  # 借出中排最前面
                When(status=OC.RETURNED.value, then=1),  # 已归还按时间排序
                default=2,
                output_field=IntegerField()
            )
        ).order_by('sort_time', '-ended_at', '-started_at')

    return queryset


def get_order_detail(order_id: int, user_id: int) -> Dict[str, Any]:
    """
    获取订单详情

    Args:
        order_id: 订单ID
        user_id: 用户ID（用于权限校验）

    Returns:
        Dict: 订单详情

    Raises:
        BusinessException: 订单不存在或无权访问
    """
    try:
        order = Order.objects.select_related(
            'umbrella', 'station_borrow', 'station_return'
        ).get(id=order_id, user_id=user_id)
    except Order.DoesNotExist:
        raise BusinessException(
            code=EC.ORDER_NOT_FOUND,
            message="订单不存在"
        )

    # 计算借伞时长（仅对已还订单）
    duration_hours = None
    if order.ended_at and order.started_at:
        delta = order.ended_at - order.started_at
        duration_hours = round(delta.total_seconds() / 3600, 1)

    # 构建雨伞信息对象
    umbrella_info = None
    if order.umbrella:
        umbrella_info = {
            'code': order.umbrella.code,
            'total_rentals': order.umbrella.total_rentals
        }

    # 构建借伞站点信息对象
    borrow_station_info = None
    if order.station_borrow:
        borrow_station_info = {
            'station_id': order.station_borrow.id,
            'name': order.station_borrow.name,
            'address': order.station_borrow.address or ''
        }

    # 构建还伞站点信息对象
    return_station_info = None
    if order.station_return:
        return_station_info = {
            'station_id': order.station_return.id,
            'name': order.station_return.name,
            'address': order.station_return.address or ''
        }

    return {
        'order_id': order.id,
        'order_no': order.order_no,
        'user_id': order.user_id,
        'umbrella': umbrella_info,
        'borrow_station': borrow_station_info,
        'return_station': return_station_info,
        'status': order.status,
        'started_at': localtime(order.started_at).strftime(TF.FULL_DATETIME),
        'ended_at': localtime(order.ended_at).strftime(TF.FULL_DATETIME) if order.ended_at else None,
        'duration_hours': duration_hours,
        'is_overdue': order.is_overdue,
        'overdue_hours': float(order.overdue_hours) if order.overdue_hours else 0,
        'credit_deducted': order.credit_deducted,
        'created_at': localtime(order.created_at).strftime(TF.FULL_DATETIME),
        'updated_at': localtime(order.updated_at).strftime(TF.FULL_DATETIME),
    }


@transaction.atomic
def force_close_overdue_orders(dry_run: bool = False) -> Dict[str, Any]:
    """
    强制买断逾期订单（核心函数）

    业务规则：
    - 触发条件：订单超7天未还伞
    - 信用分：-50分
    - 雨伞：Umbrella.status = LOST
    - 用户：credit_level = FROZEN

    Args:
        dry_run: 试运行模式（True=仅查询不执行，False=执行实际处理）

    Returns:
        Dict: 处理结果统计
    """
    # 计算7天前的时间点
    seven_days_ago = timezone.now() - timedelta(days=7)

    # 查找逾期订单（超过7天未还）
    overdue_orders = Order.objects.filter(
        status=OC.RENTING.value,
        started_at__lt=seven_days_ago
    ).select_related('user', 'umbrella')

    stats = {
        'total_found': overdue_orders.count(),
        'dry_run': dry_run,
        'processed': [],
        'errors': [],
    }

    logger.info(
        f"强制买断扫描: 找到{stats['total_found']}笔逾期订单, "
        f"dry_run={dry_run}"
    )

    if dry_run:
        # 试运行模式，只返回统计信息
        for order in overdue_orders:
            stats['processed'].append({
                'order_id': order.id,
                'order_no': order.order_no,
                'user_id': order.user.id,
                'umbrella_id': order.umbrella_id,
                'started_at': order.started_at.isoformat(),
                'days_overdue': (timezone.now() - order.started_at).days,
            })
        return stats

    # 实际执行处理
    for order in overdue_orders:
        try:
            with transaction.atomic():
                # 1. 检查订单是否已被处理
                if order.status == OC.RETURNED.value:
                    continue

                # 2. 标记订单为已归还
                order.status = OC.RETURNED.value
                order.ended_at = timezone.now()
                order.is_overdue = True
                order.overdue_hours = max(168.0, order.overdue_hours or 0)  # 至少7天
                order.credit_deducted = True
                order.save(update_fields=[
                    'status', 'ended_at', 'is_overdue', 'overdue_hours',
                    'credit_deducted', 'updated_at'
                ])

                # 3. 更新雨伞状态为丢失
                if order.umbrella:
                    order.umbrella.status = UC.LOST.value
                    order.umbrella.save(update_fields=['status', 'updated_at'])

                # 4. 用户信用分-50分
                user = order.user
                score_change = -CreditConfig.DEDUCT_NOT_RETURN
                new_score = update_credit_score(user.id, score_change)

                # 5. 用户信用等级自动更新（update_credit_score中已处理）

                logger.info(
                    f"强制买断处理成功: order_id={order.id}, "
                    f"user_id={user.id}, score_change={score_change}"
                )

                stats['processed'].append({
                    'order_id': order.id,
                    'order_no': order.order_no,
                    'user_id': user.id,
                    'umbrella_id': order.umbrella_id,
                    'new_score': new_score,
                    'score_change': score_change,
                })

        except Exception as e:
            logger.error(f"强制买断处理失败: order_id={order.id}, error={e}")
            stats['errors'].append({
                'order_id': order.id,
                'error': str(e),
            })

    stats['success_count'] = len(stats['processed'])
    stats['error_count'] = len(stats['errors'])

    logger.info(
        f"强制买断完成: 共处理{stats['success_count']}笔, "
        f"失败{stats['error_count']}笔"
    )

    return stats


def get_overdue_orders(days: int = 7) -> List[Order]:
    """
    获取逾期订单列表

    Args:
        days: 逾期天数，默认7天

    Returns:
        List[Order]: 逾期订单列表
    """
    cutoff_date = timezone.now() - timedelta(days=days)

    # 查询并转换为 list 返回
    return list(Order.objects.filter(
        status=OC.RENTING.value,
        started_at__lt=cutoff_date
    ).select_related('user', 'umbrella').order_by('started_at'))