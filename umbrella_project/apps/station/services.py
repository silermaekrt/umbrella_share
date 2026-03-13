# 站点模块 - 服务层

# -*- coding: utf-8 -*-
"""
站点模块业务服务
附近站点查询、站点详情、可用雨伞列表
"""

import logging
from math import radians, cos
from typing import Optional, Dict, Any, List, Tuple

from django.db.models import Count, Q, QuerySet
from django.utils.timezone import localtime

from core.exceptions import BusinessException
from core.constants import (
    ErrorCode as EC,
    StationStatus as SC,
    UmbrellaStatus as UC,
    TF,
)

from core.utils import (
    validate_coordinates,
    calculate_distance_meters,
)

from apps.station.models import Station
from apps.umbrella.models import Umbrella

logger = logging.getLogger(__name__)


def get_nearby_stations(
        latitude: float,
        longitude: float,
        radius: int = 2000,
        user_id: Optional[int] = None
) -> List[Tuple[Station, int]]:
    """
    获取附近站点列表（带计算距离）

    业务规则：
    - 仅返回status='NORMAL'的站点
    - 按distance升序排序
    - available_umbrellas统计该站点下Umbrella.status='AVAILABLE'的雨伞数量
    - radius最大20000米（20公里）

    Args:
        latitude: 用户纬度
        longitude: 用户经度
        radius: 搜索半径（米），默认2000，最大10000
        user_id: 用户ID（可选，登录后个性化推荐）

    Returns:
        List[Tuple[Station, int]]: 站点列表（每个元素为 (Station对象, 距离)）

    Raises:
        BusinessException: 经纬度无效或参数错误
    """
    # 标记 user_id 已使用（保留参数以备后续扩展）
    if user_id:
        pass
    # 参数校验
    validate_coordinates(latitude, longitude)

    if radius > 20000:
        radius = 20000
    if radius < 100:
        radius = 100

    # 使用数据库层面的矩形边界过滤
    # 距离计算改到Python层面，避免MySQL RawSQL兼容性问题

    # 计算矩形边界（约1度=111km）
    lat_delta = radius / 111000
    lon_delta = radius / (111000 * cos(radians(latitude)))

    lat_min = latitude - lat_delta
    lat_max = latitude + lat_delta
    lon_min = longitude - lon_delta
    lon_max = longitude + lon_delta

    # 获取矩形范围内的所有站点
    stations_query = Station.objects.filter(
        status=SC.NORMAL.value,
        latitude__gte=lat_min,
        latitude__lte=lat_max,
        longitude__gte=lon_min,
        longitude__lte=lon_max,
    ).annotate(
        # 聚合统计可用雨伞数量
        available_count=Count(
            'umbrellas',
            filter=Q(umbrellas__status=UC.AVAILABLE.value)
        )
    )

    # 获取所有数据后在Python中计算距离并过滤
    all_stations = list(stations_query)

    # 计算每个站点的距离并过滤
    nearby_stations = []
    for station in all_stations:
        distance = calculate_distance_meters(
            latitude, longitude,
            float(station.latitude), float(station.longitude)
        )
        if distance <= radius:
            nearby_stations.append((station, distance))

    # 按距离升序排序
    nearby_stations.sort(key=lambda x: x[1])

    return nearby_stations


def get_station_detail(station_id: int) -> Dict[str, Any]:
    """
    获取站点详情

    业务规则：
    - 仅返回status='NORMAL'的站点详情
    - total/available/borrowed/lost数量需关联Umbrella表统计

    Args:
        station_id: 站点ID

    Returns:
        Dict: 站点详情

    Raises:
        BusinessException: 站点不存在或已禁用
    """
    try:
        station = Station.objects.get(id=station_id, status=SC.NORMAL.value)
    except Station.DoesNotExist as exc:
        raise BusinessException(
            code=EC.STATION_NOT_FOUND,
            message="站点不存在或已禁用"
        ) from exc

    # 统计雨伞数量
    umbrella_stats = Umbrella.objects.filter(
        station_id=station_id
    ).aggregate(
        total=Count('id'),
        available=Count('id', filter=Q(status=UC.AVAILABLE.value)),
        borrowed=Count('id', filter=Q(status=UC.BORROWED.value)),
        lost=Count('id', filter=Q(status=UC.LOST.value)),
    )

    return {
        'station_id': station.id,
        'name': station.name,
        'latitude': float(station.latitude),
        'longitude': float(station.longitude),
        'level': station.level or '',
        'status': station.status,
        'address': station.address or '',
        'contact': station.contact or '',
        'total_umbrellas': umbrella_stats['total'],
        'available_umbrellas': umbrella_stats['available'],
        'borrowed_umbrellas': umbrella_stats['borrowed'],
        'lost_umbrellas': umbrella_stats['lost'],
        'created_at': localtime(station.created_at).strftime(TF.FULL_DATETIME),
    }


def get_station_umbrellas(
        station_id: int,
) -> QuerySet:
    """
    获取站点可用雨伞查询集

    业务规则：
    - 仅返回Umbrella.status='AVAILABLE'的雨伞
    - 按Umbrella.code升序排序

    Args:
        station_id: 站点ID

    Returns:
        QuerySet: 雨伞查询集（未分页）

    Raises:
        BusinessException: 站点不存在
    """
    # 校验站点是否存在
    if not Station.objects.filter(id=station_id, status=SC.NORMAL.value).exists():
        raise BusinessException(
            code=EC.STATION_NOT_FOUND,
            message="站点不存在或已禁用"
        )

    # 查询可用雨伞
    umbrellas = Umbrella.objects.filter(
        station_id=station_id,
        status=UC.AVAILABLE.value
    ).order_by('code')

    return umbrellas


def get_station_by_id(station_id: int) -> Station:
    """
    获取站点对象

    Args:
        station_id: 站点ID

    Returns:
        Station: 站点对象

    Raises:
        BusinessException: 站点不存在或已禁用
    """
    try:
        return Station.objects.get(id=station_id, status=SC.NORMAL.value)
    except Station.DoesNotExist as exc:
        raise BusinessException(
            code=EC.STATION_NOT_FOUND,
            message="站点不存在或已禁用"
        ) from exc