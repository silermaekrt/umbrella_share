# 还伞模块 - 服务层

# -*- coding: utf-8 -*-
"""
还伞模块业务服务层
还伞操作、逾期判定、信用分扣减/恢复
"""

import logging

from typing import Optional, Dict, Any

from django.db import transaction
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
from apps.umbrella.models import Umbrella
from apps.user.models import User
from apps.credit.models import CreditLog

from apps.user.services import (
    update_credit_score,
    increment_return_count,
    reset_consecutive_returns,

)
from apps.station.services import get_station_by_id
from core.utils import calculate_overdue_hours
from core.constants import CreditChangeType, RelatedType

logger = logging.getLogger(__name__)


@transaction.atomic
def process_return(
        user_id: int,
        order_id: int,
        station_return_id: int
) -> Dict[str, Any]:
    """
    还伞操作（事务）

    业务规则：
    1. 计算逾期时长（ended_at - started_at）
       - 按时归还：≤ 24小时
       - 逾期（≤24h）：> 24小时
       - 恶意逾期（>24h）：> 24小时
    2. 更新 Order(status='RETURNED', ended_at, is_overdue, overdue_hours, station_return_id)
    3. 更新 Umbrella(status='AVAILABLE', station_id=还伞站点ID)
    4. 触发信用分计算

    Args:
        user_id: 用户ID
        order_id: 订单ID
        station_return_id: 还伞站点ID

    Returns:
        Dict: 还伞结果

    Raises:
        BusinessException: 还伞失败
    """
    # 1. 获取订单（加锁）
    try:
        order = Order.objects.select_for_update().get(
            id=order_id,
            user_id=user_id
        )
    except Order.DoesNotExist:
        raise BusinessException(
            code=EC.RETURN_ORDER_NOT_FOUND,
            message="订单不存在"
        )

    # 2. 校验订单状态
    if order.status != OC.RENTING.value:
        raise BusinessException(
            code=EC.RETURN_NOT_RENTING,
            message="订单非RENTING状态，无法还伞"
        )

    # 3. 校验还伞站点（直接使用get_station_by_id的异常）
    station = get_station_by_id(station_return_id)

    # 4. 获取雨伞（加锁）
    try:
        umbrella = Umbrella.objects.select_for_update().get(id=order.umbrella_id)
    except Umbrella.DoesNotExist:
        raise BusinessException(
            code=EC.UMBRELLA_NOT_FOUND,
            message="雨伞不存在"
        )

    # 5. 计算逾期
    now = timezone.now()
    overdue_hours = calculate_overdue_hours(order.started_at)
    is_overdue_flag = overdue_hours > 0
    is_malicious = overdue_hours >= 24  # 超过24小时（含24小时）视为恶意逾期

    # 6. 更新订单
    order.status = OC.RETURNED.value
    order.ended_at = now
    order.is_overdue = is_overdue_flag
    order.overdue_hours = overdue_hours
    order.station_return_id = station_return_id
    order.save(update_fields=[
        'status', 'ended_at', 'is_overdue', 'overdue_hours',
        'station_return_id', 'updated_at'
    ])

    # 7. 更新雨伞
    umbrella.status = UC.AVAILABLE.value
    umbrella.station_id = station_return_id
    umbrella.save(update_fields=['status', 'station_id', 'updated_at'])

    # 8. 触发信用分计算
    credit_result = calculate_and_apply_credit(
        user_id=user_id,
        order=order,
        is_overdue=is_overdue_flag,
        is_malicious=is_malicious,
        overdue_hours=overdue_hours
    )

    logger.info(
        f"还伞成功: order_id={order.id}, user_id={user_id}, "
        f"is_overdue={is_overdue_flag}, overdue_hours={overdue_hours}"
    )

    return {
        'order_id': order.id,
        'order_no': order.order_no,
        'status': order.status,
        'started_at': localtime(order.started_at).strftime(TF.FULL_DATETIME),
        'ended_at': localtime(order.ended_at).strftime(TF.FULL_DATETIME),
        'is_overdue': is_overdue_flag,
        'overdue_hours': overdue_hours,
        'station_return_id': station_return_id,
        'credit_result': credit_result,
        'umbrella_code': umbrella.code if umbrella else None,
    }


def calculate_and_apply_credit(
        user_id: int,
        order: Order,
        is_overdue: bool,
        is_malicious: bool,
        overdue_hours: float
) -> Dict[str, Any]:
    """
    计算并应用信用分变更

    业务规则：
    - 按时归还：+1分
    - 归还里程碑：第3、6次连续归还 +3分/次
    - 连续归还10次：+5分/次
    - 逾期（≤24h）：-5分
    - 恶意逾期（>24h）：-20分

    Args:
        user_id: 用户ID
        order: 订单对象
        is_overdue: 是否逾期
        is_malicious: 是否恶意逾期
        overdue_hours: 逾期时长

    Returns:
        Dict: 信用分变更结果
    """
    # 获取还伞前的信用信息
    try:
        user = User.objects.select_for_update().get(id=user_id)
        credit_before = user.credit_score
        level_before = user.credit_level
        # 修复：连续归还次数使用实时的值，避免对象过期导致逻辑错误
        consecutive = user.consecutive_returns
    except User.DoesNotExist:
        credit_before = 0
        level_before = 'NORMAL'
        consecutive = 0
        user = None

    if is_overdue:
        # 逾期扣分
        if is_malicious:
            # 恶意逾期 > 24小时
            score_change = -CreditConfig.DEDUCT_OVERDUE_24H_PLUS
            reason = f"恶意逾期（{overdue_hours:.1f}小时），扣{CreditConfig.DEDUCT_OVERDUE_24H_PLUS}分"
            change_type = CreditChangeType.OVERDUE_MALICIOUS.value
        else:
            # 普通逾期 ≤ 24小时
            score_change = -CreditConfig.DEDUCT_OVERDUE_24H
            reason = f"逾期归还（{overdue_hours:.1f}小时），扣{CreditConfig.DEDUCT_OVERDUE_24H}分"
            change_type = CreditChangeType.OVERDUE_NORMAL.value

        # 更新信用分
        new_score = update_credit_score(user_id, score_change)

        # 重置连续归还计数
        reset_consecutive_returns(user_id)

        # 记录信用分变动日志
        if user:
            CreditLog.objects.create(
                user=user,
                admin=None,
                change_type=change_type,
                change_amount=score_change,
                before_score=credit_before,
                after_score=new_score,
                related_type=RelatedType.ORDER.value,
                related_id=order.id
            )

        # 计算还后等级（转换为字符串以保持与level_before类型一致）
        from core.utils import calculate_credit_level
        level_after = calculate_credit_level(new_score).value

        return {
            'score_change': score_change,
            'new_score': new_score,
            'reason': reason,
            'credit_before': credit_before,
            'level_before': level_before,
            'level_after': level_after,
        }
    else:
        # 按时归还加分
        # 基础加分
        score_change = CreditConfig.BONUS_ON_TIME_RETURN

        # 归还里程碑检查（第3、6、9次连续归还）
        milestone_bonus = 0
        milestone_info = ""
        milestone_change_type = None
        if consecutive + 1 == 3:
            milestone_bonus = CreditConfig.BONUS_MILESTONE
            milestone_info = "第3次连续归还"
            milestone_change_type = CreditChangeType.RETURN_MILESTONE_3.value
        elif consecutive + 1 == 6:
            milestone_bonus = CreditConfig.BONUS_MILESTONE
            milestone_info = "第6次连续归还"
            milestone_change_type = CreditChangeType.RETURN_MILESTONE_6.value
        elif consecutive + 1 == 9:
            milestone_bonus = CreditConfig.BONUS_MILESTONE
            milestone_info = "第9次连续归还"
            milestone_change_type = CreditChangeType.RETURN_MILESTONE_9.value

        # 连续归还10次额外加分
        streak_bonus = 0
        streak_info = ""
        streak_change_type = None
        should_reset_consecutive = False  # 是否需要重置连续计数
        if consecutive + 1 >= 10:
            streak_bonus = CreditConfig.BONUS_CONSECUTIVE
            streak_info = "连续10次以上归还"
            streak_change_type = CreditChangeType.RETURN_10_CONSECUTIVE.value
            should_reset_consecutive = True  # 触发连续10次加分后重置计数

        total_bonus = score_change + milestone_bonus + streak_bonus

        if total_bonus > 0:
            new_score = update_credit_score(user_id, total_bonus)

            reason_parts = ["按时归还"]
            if milestone_info:
                reason_parts.append(milestone_info)
            if streak_info:
                reason_parts.append(streak_info)
            reason = "，".join(reason_parts)

            # 注意：increment_return_count 和 reset_consecutive_returns 的调用逻辑需要整合
            # 由于 update_credit_score 内部已经使用了 select_for_update 锁定用户行
            # 我们在这里直接修改用户记录，避免竞态条件
            if user:
                # 增加归还次数
                user.total_returns += 1
                # 连续10次加分后重置计数，否则增加
                if should_reset_consecutive:
                    user.consecutive_returns = 0
                else:
                    user.consecutive_returns += 1
                user.save(update_fields=['total_returns', 'consecutive_returns', 'updated_at'])

            # 记录信用分变动日志（基础分）
            if user:
                CreditLog.objects.create(
                    user=user,
                    admin=None,
                    change_type=CreditChangeType.RETURN_ON_TIME.value,
                    change_amount=score_change,
                    before_score=credit_before,
                    after_score=new_score,
                    related_type=RelatedType.ORDER.value,
                    related_id=order.id
                )

            # 记录里程碑加分日志
            if milestone_bonus > 0 and user:
                CreditLog.objects.create(
                    user=user,
                    admin=None,
                    change_type=milestone_change_type,
                    change_amount=milestone_bonus,
                    before_score=credit_before + score_change,
                    after_score=new_score,
                    related_type=RelatedType.ORDER.value,
                    related_id=order.id
                )

            # 记录连续归还加分日志
            if streak_bonus > 0 and user:
                CreditLog.objects.create(
                    user=user,
                    admin=None,
                    change_type=streak_change_type,
                    change_amount=streak_bonus,
                    before_score=credit_before + score_change + milestone_bonus,
                    after_score=new_score,
                    related_type=RelatedType.ORDER.value,
                    related_id=order.id
                )
        else:
            new_score = user.credit_score if user else credit_before
            reason = "按时归还"

        # 计算还后等级（转换为字符串以保持与level_before类型一致）
        from core.utils import calculate_credit_level
        level_after = calculate_credit_level(new_score).value

        return {
            'score_change': total_bonus,
            'new_score': new_score,
            'reason': reason,
            'credit_before': credit_before,
            'level_before': level_before,
            'level_after': level_after,
        }

