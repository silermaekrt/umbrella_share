# 站点模块 - 视图层

# -*- coding: utf-8 -*-
"""
站点模块 - 视图层
严格遵循轻量原则：仅做3件事
1. 实例化序列化器校验参数
2. 调用services函数
3. 返回标准成功响应
"""

from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from core.exceptions import BusinessException
from core.constants import ErrorCode, Pg
from core.responses import success_response
from core.utils import paginate_queryset

from apps.station.serializers import (
    NearbyStationsQuerySerializer,

)
from apps.station.services import (
    get_nearby_stations,
    get_station_detail,
    get_station_umbrellas,
)


# ==================== 6.1 附近站点查询 ====================

class NearbyStationsView(APIView):
    """
    附近站点查询
    接口: GET /api/v1/stations/nearby
    权限: 可选（登录后可以个性化推荐）
    """
    permission_classes = [AllowAny]  # 允许未登录访问

    def get(self, request):
        # 1. 实例化序列化器校验参数
        serializer = NearbyStationsQuerySerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)

        # 2. 调用services函数获取站点列表
        latitude = float(serializer.validated_data['latitude'])
        longitude = float(serializer.validated_data['longitude'])
        radius = serializer.validated_data.get('radius', 2000)
        user_id = request.user.id if request.user and request.user.is_authenticated else None

        station_list = get_nearby_stations(
            latitude=latitude,
            longitude=longitude,
            radius=radius,
            user_id=user_id
        )

        # 3. 获取分页参数
        raw_page_num = serializer.validated_data.get('page_num', 1)
        raw_page_size = serializer.validated_data.get('page_size', 10)
        try:
            page_num = 1 if raw_page_num in (None, "") else int(raw_page_num)
            page_size = 10 if raw_page_size in (None, "") else int(raw_page_size)
        except (ValueError, TypeError) as exc:
            raise BusinessException(code=ErrorCode.PARAM_ERROR, message="参数错误：分页参数格式不正确") from exc

        page_num = max(1, page_num)
        page_size = max(1, min(page_size, Pg.MAX_PAGE_SIZE))

        # 4. 数据库层面分页（元组列表 slice）
        total = len(station_list)
        start = (page_num - 1) * page_size
        end = start + page_size
        page_data = station_list[start:end]

        # 5. 构建字典列表
        result_list = []
        for station, distance in page_data:
            result_list.append({
                'station_id': station.id,
                'name': station.name,
                'latitude': station.latitude,
                'longitude': station.longitude,
                'level': station.level or '',
                'status': station.status,
                'address': station.address or '',
                'contact': station.contact or '',
                'distance': distance,
                'available_umbrellas': station.available_count if hasattr(station, 'available_count') else 0,
            })

        # 6. 构建响应
        pages = (total + page_size - 1) // page_size if page_size > 0 else 0
        return success_response(data={
            'total': total,
            'pages': pages,
            'page_num': page_num,
            'page_size': page_size,
            'list': result_list
        })


# ==================== 6.2 站点详情查询 ====================

class StationDetailView(APIView):
    """
    站点详情查询
    接口: GET /api/v1/stations/{station_id}
    权限: 前端可调用
    """
    permission_classes = [AllowAny]  # 允许未登录访问

    def get(self, request, station_id):
        # 路径参数简单类型校验
        try:
            station_id = int(station_id)
        except (ValueError, TypeError):
            raise BusinessException(code=ErrorCode.PARAM_ERROR, message="参数错误：站点ID格式不正确")

        # 1. 无需请求体序列化器

        # 2. 调用services函数
        result = get_station_detail(station_id=station_id)

        # 3. 返回标准成功响应
        return success_response(data=result)


# ==================== 6.3 站点可用雨伞列表 ====================

class StationUmbrellasView(APIView):
    """
    站点可用雨伞列表
    接口: GET /api/v1/stations/{station_id}/umbrellas
    权限: 前端可调用
    """
    permission_classes = [AllowAny]  # 允许未登录访问

    def get(self, request, station_id):
        # 路径参数简单类型校验
        try:
            station_id = int(station_id)
        except (ValueError, TypeError):
            raise BusinessException(code=ErrorCode.PARAM_ERROR, message="参数错误：站点ID格式不正确")

        # 1. 调用services函数获取雨伞查询集
        queryset = get_station_umbrellas(station_id=station_id)

        # 2. 获取分页参数
        raw_page_num = request.query_params.get('page_num', 1)
        raw_page_size = request.query_params.get('page_size', 10)
        try:
            page_num = 1 if raw_page_num in (None, "") else int(raw_page_num)
            page_size = 10 if raw_page_size in (None, "") else int(raw_page_size)
        except (ValueError, TypeError) as exc:
            raise BusinessException(code=ErrorCode.PARAM_ERROR, message="参数错误：分页参数格式不正确") from exc

        # 与 paginate_queryset 的边界处理保持一致，避免返回值与实际分页不一致
        page_num = max(1, page_num)
        page_size = max(1, min(page_size, Pg.MAX_PAGE_SIZE))

        # 3. 数据库层面分页
        page_data, total = paginate_queryset(queryset, page_num, page_size)

        # 4. 构建字典列表
        result_list = []
        for umbrella in page_data:
            result_list.append({
                'umbrella_id': umbrella.id,
                'code': umbrella.code,
                'total_rentals': umbrella.total_rentals,
                'last_rented_at': umbrella.updated_at,
            })

        # 5. 构建响应
        pages = (total + page_size - 1) // page_size if page_size > 0 else 0
        return success_response(data={
            'total': total,
            'pages': pages,
            'page_num': page_num,
            'page_size': page_size,
            'list': result_list
        })