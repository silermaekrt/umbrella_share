# -*- coding: utf-8 -*-
"""
雨伞模块业务服务层
雨伞扫码查询、扫码验证（借伞前校验）
"""

import logging
from typing import Optional, Dict, Any

from django.utils.timezone import localtime

from core.exceptions import BusinessException
from core.constants import (
    ErrorCode as EC,
    UmbrellaStatus as UC,
    StationStatus as SC,
    TF,
)

from apps.umbrella.models import Umbrella
from apps.station.models import Station

logger = logging.getLogger(__name__)


def get_unavailable_reason(status: str) -> Optional[str]:
    """
    获取雨伞不可借原因

    Args:
        status: 雨伞状态

    Returns:
        str: 不可借原因（可借时返回None）
    """
    if status == UC.BORROWED.value:
        return "该雨伞已被借出"
    elif status == UC.LOST.value:
        return "该雨伞已丢失，请联系管理员"
    return None


def scan_umbrella(code: str) -> Dict[str, Any]:
    """
    雨伞扫码查询

    业务规则：
    - can_borrow判断：status='AVAILABLE'时为true，否则为false
    - unavailable_reason生成规则

    Args:
        code: 雨伞编码

    Returns:
        Dict: 雨伞信息

    Raises:
        BusinessException: 雨伞不存在
    """
    try:
        umbrella = Umbrella.objects.select_related('station').get(code=code)
    except Umbrella.DoesNotExist as exc:
        raise BusinessException(
            code=EC.UMBRELLA_NOT_FOUND,
            message="雨伞不存在"
        ) from exc

    # 获取站点信息
    station_info = None
    if umbrella.station:
        station_info = {
            'station_id': umbrella.station.id,
            'name': umbrella.station.name,
            'address': umbrella.station.address or '',
        }

    # 判断是否可借
    can_borrow = umbrella.status == UC.AVAILABLE.value
    unavailable_reason = get_unavailable_reason(umbrella.status)

    return {
        'umbrella_id': umbrella.id,
        'code': umbrella.code,
        'status': umbrella.status,
        'station': station_info,
        'total_rentals': umbrella.total_rentals,
        'can_borrow': can_borrow,
        'unavailable_reason': unavailable_reason,
    }


def validate_umbrella_for_borrow(umbrella_code: str, station_id: int) -> Dict[str, Any]:
    """
    扫码验证（借伞前校验）

    业务规则：
    - 验证条件：Umbrella.code={umbrella_code} AND Umbrella.status='AVAILABLE'
    - can_borrow = (status='AVAILABLE')
    - station_id参数用于确认用户当前所在站点

    Args:
        umbrella_code: 雨伞编码
        station_id: 当前所在站点ID

    Returns:
        Dict: 验证结果

    Raises:
        BusinessException: 验证失败
    """
    # 校验站点状态（需为NORMAL状态）
    try:
        station = Station.objects.get(id=station_id, status=SC.NORMAL.value)
    except Station.DoesNotExist as exc:
        raise BusinessException(
            code=EC.STATION_NOT_FOUND,
            message="站点不存在或已禁用"
        ) from exc

    # 查询雨伞
    try:
        umbrella = Umbrella.objects.select_related('station').get(code=umbrella_code)
    except Umbrella.DoesNotExist as exc:
        raise BusinessException(
            code=EC.UMBRELLA_NOT_FOUND,
            message="雨伞不存在"
        ) from exc

    # 判断状态
    if umbrella.status == UC.BORROWED.value:
        raise BusinessException(
            code=EC.UMBRELLA_BORROWED,
            message="该雨伞已被借出，无法借伞"
        )

    if umbrella.status == UC.LOST.value:
        raise BusinessException(
            code=EC.UMBRELLA_LOST,
            message="该雨伞已丢失，请联系管理员"
        )

    # 状态为AVAILABLE才能借伞，其他状态理论上不会到这里
    # 构建响应
    return {
        'umbrella_id': umbrella.id,
        'umbrella_code': umbrella.code,
        'status': umbrella.status,
        'can_borrow': True,
        'unavailable_reason': None,
        'station': {
            'station_id': station.id,
            'name': station.name,
            'address': station.address or '',
        }
    }


def get_umbrella_by_id(umbrella_id: int) -> Umbrella:
    """
    获取雨伞对象

    Args:
        umbrella_id: 雨伞ID

    Returns:
        Umbrella: 雨伞对象

    Raises:
        BusinessException: 雨伞不存在
    """
    try:
        return Umbrella.objects.get(id=umbrella_id)
    except Umbrella.DoesNotExist as exc:
        raise BusinessException(
            code=EC.UMBRELLA_NOT_FOUND,
            message="雨伞不存在"
        ) from exc


def get_umbrella_detail(umbrella_id: int) -> Dict[str, Any]:
    """
    获取雨伞详情

    Args:
        umbrella_id: 雨伞ID

    Returns:
        Dict: 雨伞详情

    Raises:
        BusinessException: 雨伞不存在
    """
    try:
        umbrella = Umbrella.objects.get(id=umbrella_id)
    except Umbrella.DoesNotExist as exc:
        raise BusinessException(
            code=EC.UMBRELLA_NOT_FOUND,
            message="雨伞不存在"
        ) from exc

    return {
        'umbrella_id': umbrella.id,
        'code': umbrella.code,
        'status': umbrella.status,
        'station_id': umbrella.station_id,
        'total_rentals': umbrella.total_rentals,
        'created_at': localtime(umbrella.created_at).strftime(TF.FULL_DATETIME),
        'updated_at': localtime(umbrella.updated_at).strftime(TF.FULL_DATETIME),
    }