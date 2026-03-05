# 借伞模块 - 服务层
# 包含借伞校验/创建订单的核心逻辑（含事务处理）

# -*- coding: utf-8 -*-
"""
借伞模块业务服务层
借伞前置校验、创建借伞订单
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
    TF,
)

from apps.order.models import Order
from apps.umbrella.models import Umbrella
from apps.user.models import User

from apps.user.services import (
    validate_borrow_permission,
)
from apps.station.services import get_station_by_id
from core.utils import generate_order_no

logger = logging.getLogger(__name__)


def pre_borrow_check(user_id: int, umbrella_code: str, station_id: int) -> Dict[str, Any]:
    """
    借伞前置校验

    业务规则：
    1. 检查用户信用分 >= 60 分
    2. 检查无进行中订单
    3. 验证雨伞编码 status='AVAILABLE'

    Args:
        user_id: 用户ID
        umbrella_code: 雨伞编码
        station_id: 当前站点ID

    Returns:
        Dict: 校验结果

    Raises:
        BusinessException: 校验失败
    """
    # 1. 校验用户借伞权限
    can_borrow, reason = validate_borrow_permission(user_id)
    if not can_borrow:
        raise BusinessException(
            code=EC.CREDIT_FROZEN,
            message=reason
        )

    # 2. 检查是否有进行中订单（使用exists()提高性能）
    if Order.objects.filter(
        user_id=user_id,
        status=OC.RENTING.value
    ).exists():
        raise BusinessException(
            code=EC.ORDER_EXISTS,
            message="您有尚未归还的雨伞，请先归还后再借"
        )

    # 3. 验证雨伞
    try:
        umbrella = Umbrella.objects.get(code=umbrella_code)
    except Umbrella.DoesNotExist as exc:
        raise BusinessException(
            code=EC.UMBRELLA_NOT_FOUND,
            message="雨伞不存在"
        ) from exc

    if umbrella.status != UC.AVAILABLE.value:
        if umbrella.status == UC.BORROWED.value:
            raise BusinessException(
                code=EC.UMBRELLA_BORROWED,
                message="该雨伞已被借出"
            )
        else:
            raise BusinessException(
                code=EC.UMBRELLA_LOST,
                message="该雨伞当前不可借"
            )

    # 4. 校验雨伞是否属于当前站点
    if umbrella.station_id is None:
        raise BusinessException(
            code=EC.UMBRELLA_NOT_FOUND,
            message="该雨伞当前不在任何站点"
        )

    if umbrella.station_id != station_id:
        raise BusinessException(
            code=EC.UMBRELLA_NOT_FOUND,
            message="该雨伞不在当前站点，请确认站点"
        )

    # 5. 校验站点
    try:
        station = get_station_by_id(station_id)
    except BusinessException as exc:
        raise BusinessException(
            code=EC.STATION_NOT_FOUND,
            message="站点不存在"
        ) from exc

    return {
        'can_proceed': True,
        'umbrella_id': umbrella.id,
        'umbrella_code': umbrella.code,
        'station_id': station.id,
        'station_name': station.name,
    }


@transaction.atomic
def create_borrow_order(
        user_id: int,
        umbrella_id: int,
        station_borrow_id: int
) -> Dict[str, Any]:
    """
    创建借伞订单（事务）

    业务规则：
    1. 使用数据库行级锁防止并发问题（User -> Order -> Umbrella 顺序加锁）
    2. 创建 Order(status='RENTING', umbrella_id, station_borrow_id, started_at=NOW())
    3. 更新 Umbrella(status='BORROWED', station_id=NULL)
    4. 更新 User(last_order_id=新订单ID, total_rentals += 1)

    Args:
        user_id: 用户ID
        umbrella_id: 雨伞ID
        station_borrow_id: 借伞站点ID

    Returns:
        Dict: 创建的订单信息

    Raises:
        BusinessException: 创建失败
    """
    # 获取用户（加锁）
    try:
        user = User.objects.select_for_update().get(id=user_id)
    except User.DoesNotExist as exc:
        raise BusinessException(
            code=EC.USER_NOT_FOUND,
            message="用户不存在"
        ) from exc

    # 锁定用户进行中订单（防止并发借伞）
    renting_orders = list(Order.objects.select_for_update().filter(
        user_id=user_id,
        status=OC.RENTING.value
    ))

    if renting_orders:
        raise BusinessException(
            code=EC.ORDER_EXISTS,
            message="您有尚未归还的雨伞，请先归还后再借"
        )

    # 获取雨伞（加锁）
    try:
        umbrella = Umbrella.objects.select_for_update().get(id=umbrella_id)
    except Umbrella.DoesNotExist as exc:
        raise BusinessException(
            code=EC.UMBRELLA_NOT_FOUND,
            message="雨伞不存在"
        ) from exc

    # 校验雨伞状态
    if umbrella.status != UC.AVAILABLE.value:
        if umbrella.status == UC.BORROWED.value:
            raise BusinessException(
                code=EC.UMBRELLA_BORROWED,
                message="该雨伞已被借出"
            )
        else:
            raise BusinessException(
                code=EC.UMBRELLA_LOST,
                message="该雨伞当前不可借"
            )

    # 生成订单号
    order_no = generate_order_no()

    now = timezone.now()

    # 1. 创建订单
    order = Order.objects.create(
        order_no=order_no,
        user_id=user_id,
        umbrella_id=umbrella_id,
        station_borrow_id=station_borrow_id,
        status=OC.RENTING.value,
        started_at=now,
    )

    # 2. 更新雨伞状态
    umbrella.status = UC.BORROWED.value
    umbrella.station_id = None  # 雨伞不再属于任何站点
    umbrella.total_rentals += 1  # 增加雨伞累计借出次数
    umbrella.save(update_fields=['status', 'station_id', 'total_rentals', 'updated_at'])

    # 3. 更新用户
    user.last_order_id = order.id
    user.total_rentals += 1
    user.save(update_fields=['last_order_id', 'total_rentals', 'updated_at'])

    logger.info(
        "借伞订单创建成功: order_id=%s, order_no=%s, user_id=%s, umbrella_id=%s",
        order.id, order_no, user_id, umbrella_id
    )

    return {
        'order_id': order.id,
        'order_no': order.order_no,
        'umbrella_code': umbrella.code,
        'station_borrow_id': station_borrow_id,
        'status': order.status,
        'started_at': localtime(order.started_at).strftime(TF.FULL_DATETIME),
    }


def get_user_renting_order(user_id: int) -> Optional[Order]:
    """
    获取用户进行中的借伞订单

    Args:
        user_id: 用户ID

    Returns:
        Order: 进行中的订单（未找到返回None）
    """
    try:
        return Order.objects.select_related('umbrella', 'station_borrow').get(
            user_id=user_id,
            status=OC.RENTING.value
        )
    except Order.DoesNotExist:
        return None
    except Order.MultipleObjectsReturned:
        # 理论上不应该出现多笔进行中订单，取最早的一笔
        return Order.objects.select_related('umbrella', 'station_borrow').filter(
            user_id=user_id,
            status=OC.RENTING.value
        ).order_by('started_at').first()