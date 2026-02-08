# -*- coding: utf-8 -*-
"""
全局工具函数
Windows兼容的通用工具函数（无Linux专属命令/路径）
- 经纬度校验
- GEO距离计算
- 订单号生成
- 逾期时长计算
- 信用分等级计算
"""

import math
import uuid
import random
import string
from datetime import datetime, timedelta
from typing import Optional, Tuple, Union

from core.constants import (
    Coord,
    TF,
    Order,
    Credit,
    CreditLevel,
)

LATITUDE_MIN = Coord.LATITUDE_MIN
LATITUDE_MAX = Coord.LATITUDE_MAX
LONGITUDE_MIN = Coord.LONGITUDE_MIN
LONGITUDE_MAX = Coord.LONGITUDE_MAX
COORD_PRECISION = Coord.PRECISION
FORMAT_FULL_DATETIME = TF.FULL_DATETIME
ORDER_NO_PREFIX_RENT = Order.NO_PREFIX
ORDER_NO_DATE_FORMAT = TF.SIMPLE_DATE
BORROW_FREE_HOURS = Order.FREE_HOURS
TIMEZONE_DEFAULT = TF.TIMEZONE

LOCAL_TZ = TIMEZONE_DEFAULT


# ==================== 一、经纬度校验工具 ====================

def validate_latitude(latitude: Union[float, str]) -> Tuple[bool, str]:
    """
    校验纬度值是否有效

    符合接口文档1.5节经纬度规范：
    - 类型：DECIMAL(10,6)
    - 范围：(-90, 90)

    Args:
        latitude: 纬度值，支持float或字符串

    Returns:
        Tuple[bool, str]: (是否有效, 错误消息/空字符串)
    """
    try:
        lat = float(latitude)
    except (ValueError, TypeError):
        return False, f"纬度格式错误，无法转换为数值: {latitude}"

    # 修复：6位小数精度校验
    lat_rounded = round(lat, COORD_PRECISION)
    if lat_rounded < LATITUDE_MIN or lat_rounded > LATITUDE_MAX:
        return False, f"纬度超出范围，有效范围: ({LATITUDE_MIN}, {LATITUDE_MAX})"

    return True, ""


def validate_longitude(longitude: Union[float, str]) -> Tuple[bool, str]:
    """
    校验经度值是否有效

    符合接口文档1.5节经纬度规范：
    - 类型：DECIMAL(10,6)
    - 范围：(-180, 180)

    Args:
        longitude: 经度值，支持float或字符串

    Returns:
        Tuple[bool, str]: (是否有效, 错误消息/空字符串)
    """
    try:
        lon = float(longitude)
    except (ValueError, TypeError):
        return False, f"经度格式错误，无法转换为数值: {longitude}"

    # 修复：6位小数精度校验
    lon_rounded = round(lon, COORD_PRECISION)
    if lon_rounded < LONGITUDE_MIN or lon_rounded > LONGITUDE_MAX:
        return False, f"经度超出范围，有效范围: ({LONGITUDE_MIN}, {LONGITUDE_MAX})"

    return True, ""


def validate_coordinates(
    latitude: Union[float, str],
    longitude: Union[float, str],
) -> Tuple[bool, str]:
    """
    同时校验经纬度坐标是否有效

    Args:
        latitude: 纬度值
        longitude: 经度值

    Returns:
        Tuple[bool, str]: (是否有效, 错误消息)
    """
    # 校验纬度
    lat_valid, lat_msg = validate_latitude(latitude)
    if not lat_valid:
        return False, lat_msg

    # 校验经度
    lon_valid, lon_msg = validate_longitude(longitude)
    if not lon_valid:
        return False, lon_msg

    return True, ""


def format_coordinate(value: float, precision: int = COORD_PRECISION) -> str:
    """
    格式化坐标值为指定精度

    Args:
        value: 坐标值(float)
        precision: 小数位数，默认6位

    Returns:
        str: 格式化后的字符串
    """
    try:
        # 修复：先四舍五入再格式化，避免精度溢出
        rounded_value = round(float(value), precision)
        return f"{rounded_value:.{precision}f}"
    except (ValueError, TypeError):
        return "0.000000"


# ==================== 二、GEO距离计算工具 ====================

# 地球平均半径（单位：米）
EARTH_RADIUS_METERS = 6371000.0


def haversine_distance(
    lat1: float,
    lon1: float,
    lat2: float,
    lon2: float,
) -> float:
    """
    使用Haversine公式计算两点之间的球面距离

    适用于地球表面较短距离计算（如附近站点查询）

    Args:
        lat1: 起点纬度（度）
        lon1: 起点经度（度）
        lat2: 终点纬度（度）
        lon2: 终点经度（度）

    Returns:
        float: 两点之间的距离（单位：米）
    """
    # 修复：参数类型校验
    try:
        lat1, lon1, lat2, lon2 = map(float, [lat1, lon1, lat2, lon2])
    except (ValueError, TypeError):
        return 0.0

    # 将角度转换为弧度
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)

    # Haversine公式
    a = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat1_rad)
        * math.cos(lat2_rad)
        * math.sin(delta_lon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    # 计算距离
    distance = EARTH_RADIUS_METERS * c

    return distance


def calculate_distance_km(
    lat1: float,
    lon1: float,
    lat2: float,
    lon2: float,
) -> float:
    """
    计算两点之间的距离（单位：公里）

    Args:
        lat1: 起点纬度
        lon1: 起点经度
        lat2: 终点纬度
        lon2: 终点经度

    Returns:
        float: 距离（公里），保留3位小数
    """
    distance_meters = haversine_distance(lat1, lon1, lat2, lon2)
    return round(distance_meters / 1000, 3)


def calculate_distance_meters(
    lat1: float,
    lon1: float,
    lat2: float,
    lon2: float,
) -> float:
    """
    计算两点之间的距离（单位：米）

    Args:
        lat1: 起点纬度
        lon1: 起点经度
        lat2: 终点纬度
        lon2: 终点经度

    Returns:
        float: 距离（米），保留1位小数
    """
    distance_meters = haversine_distance(lat1, lon1, lat2, lon2)
    return round(distance_meters, 1)


# ==================== 三、订单号生成工具 ====================

def generate_order_no(prefix: str = ORDER_NO_PREFIX_RENT) -> str:
    """
    生成订单号（修复：降低重复概率）

    符合接口文档3.2节订单号生成规则：
    - 格式：RENT{YYYYMMDD}{序号}
    - 示例：RENT202602050001

    Args:
        prefix: 订单前缀，默认RENT

    Returns:
        str: 订单号字符串
    """
    # 生成日期部分
    date_str = datetime.now(LOCAL_TZ).strftime(ORDER_NO_DATE_FORMAT)

    # 修复：增加UUID片段，降低重复概率（生产环境建议用Redis计数器）
    uuid_suffix = str(uuid.uuid4()).replace("-", "")[:8]
    # 组合订单号（日期+UUID片段，避免纯随机数重复）
    order_no = f"{prefix}{date_str}{uuid_suffix}"

    return order_no




def generate_verification_code(length: int = 6) -> str:
    """
    生成数字验证码

    Args:
        length: 验证码长度，默认6位

    Returns:
        str: 数字验证码
    """
    # 修复：长度边界校验
    length = max(1, min(length, 10))  # 限制1-10位
    return "".join(random.choices(string.digits, k=length))


# ==================== 四、时间处理工具 ====================

def get_current_datetime_str(format_str: str = FORMAT_FULL_DATETIME) -> str:
    """
    获取当前时间字符串（修复：时区感知）

    符合接口文档时间格式规范：
    - DATETIME格式：YYYY-MM-DD HH:mm:ss

    Args:
        format_str: 时间格式字符串

    Returns:
        str: 当前时间字符串
    """
    # 修复：使用本地时区（上海），避免Windows时区问题
    now = datetime.now(LOCAL_TZ)
    return now.strftime(format_str)


def parse_datetime_str(
    datetime_str: str,
    format_str: str = FORMAT_FULL_DATETIME,
) -> Optional[datetime]:
    """
    解析时间字符串为datetime对象（修复：时区感知）

    Args:
        datetime_str: 时间字符串
        format_str: 格式字符串

    Returns:
        datetime: 带时区的datetime对象，解析失败返回None
    """
    try:
        # 解析为本地时区时间
        dt = datetime.strptime(datetime_str, format_str)
        return LOCAL_TZ.localize(dt)
    except (ValueError, TypeError):
        return None


def format_datetime(
    dt: Optional[datetime],
    format_str: str = FORMAT_FULL_DATETIME,
) -> str:
    """
    格式化datetime对象为字符串（修复：时区处理）

    Args:
        dt: datetime对象（支持时区感知）
        format_str: 格式字符串

    Returns:
        str: 格式化后的时间字符串
    """
    if dt is None:
        return ""
    # 转换为本地时区再格式化
    if dt.tzinfo is not None:
        dt = dt.astimezone(LOCAL_TZ)
    return dt.strftime(format_str)


def calculate_overdue_hours(
    started_at: datetime,
    returned_at: Optional[datetime] = None,
    free_hours: float = BORROW_FREE_HOURS,
) -> float:
    """
    计算逾期时长（小时）

    符合借伞模块业务规则：
    - 免费时长：24小时
    - 超过免费时长后开始计算逾期

    Args:
        started_at: 借伞时间（支持时区）
        returned_at: 还伞时间，默认为当前时间
        free_hours: 免费时长（小时），默认24

    Returns:
        float: 逾期时长（小时），未逾期返回0或负数
    """
    # 修复：时区统一
    if returned_at is None:
        returned_at = datetime.now(LOCAL_TZ)
    else:
        # 确保returned_at带时区
        if returned_at.tzinfo is None:
            returned_at = LOCAL_TZ.localize(returned_at)
    
    if started_at.tzinfo is None:
        started_at = LOCAL_TZ.localize(started_at)

    # 修复：免费时长边界校验
    free_hours = max(float(0), free_hours)

    # 计算总借用时长
    total_seconds = (returned_at - started_at).total_seconds()
    total_hours = total_seconds / 3600

    # 计算逾期时长（超过免费时长的部分）
    overdue_hours = total_hours - free_hours

    # 未逾期返回0
    return max(0.0, overdue_hours)


def is_overdue(
    started_at: datetime,
    free_hours: float = BORROW_FREE_HOURS,
) -> bool:
    """
    判断是否逾期

    Args:
        started_at: 借伞时间
        free_hours: 免费时长

    Returns:
        bool: 是否已逾期
    """
    overdue_hours = calculate_overdue_hours(started_at, free_hours=free_hours)
    return overdue_hours > 0


def get_due_time(started_at: datetime, free_hours: float = BORROW_FREE_HOURS) -> datetime:
    """
    计算应该归还的时间（修复：时区处理）

    Args:
        started_at: 借伞时间
        free_hours: 免费时长

    Returns:
        datetime: 应还时间（带时区）
    """
    # 确保带时区
    if started_at.tzinfo is None:
        started_at = LOCAL_TZ.localize(started_at)
    free_hours = max(0.0, free_hours)
    return started_at + timedelta(hours=free_hours)



# ==================== 五、信用分计算工具 ====================

def calculate_credit_level(score: int) -> CreditLevel:
    """
    计算信用等级（修复：匹配constants中的枚举）

    符合接口文档业务规则：
    - >=120: EXCELLENT（优秀）
    - 100-119: GOOD（良好）
    - 80-99: NORMAL（一般）
    - 60-79: WARNING（警告）
    - <60: FROZEN（冻结）

    Args:
        score: 信用分数（0-100）

    Returns:
        CreditLevel: 信用等级枚举
    """
    # 修复：分数边界校验
    score = max(0, min(score, 100))

    if score >= Credit.LEVEL_EXCELLENT_MIN:
        return CreditLevel.EXCELLENT
    elif score >= Credit.LEVEL_GOOD_MIN:
        return CreditLevel.GOOD
    elif score >= Credit.LEVEL_NORMAL_MIN:
        return CreditLevel.NORMAL
    elif score >= Credit.LEVEL_WARNING_MIN:
        return CreditLevel.WARNING
    else:
        return CreditLevel.FROZEN


def get_credit_level_display(level: CreditLevel) -> str:
    """
    获取信用等级的中文显示

    Args:
        level: 信用等级枚举

    Returns:
        str: 中文名称
    """
    level_display_map = {
        CreditLevel.EXCELLENT: "优秀",
        CreditLevel.GOOD: "良好",
        CreditLevel.NORMAL: "一般",
        CreditLevel.WARNING: "警告",
        CreditLevel.FROZEN: "冻结",
    }
    return level_display_map.get(level, "未知")





# ==================== 七、文件路径工具（Windows兼容） ====================

def normalize_path_separator(path: str) -> str:
    """
    标准化路径分隔符
    确保跨平台路径兼容性

    Args:
        path: 路径字符串

    Returns:
        str: 标准化后的路径
    """
    # 修复：处理None值
    if path is None:
        return ""
    # 统一使用正斜杠，Windows下也能正常工作
    return str(path).replace("\\", "/")


def safe_join_path(*parts: str) -> str:
    """
    安全拼接路径
    避免Linux专属的os.path.join问题

    Args:
        *parts: 路径部分

    Returns:
        str: 拼接后的路径
    """
    # 修复：处理空值/None
    parts = [
        str(p).replace("\\", "/").strip("/") 
        for p in parts 
        if p is not None and str(p).strip()
    ]
    return "/".join(parts)


# ==================== 八、其他工具 ====================

def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    截断文本（修复：边界处理）

    Args:
        text: 原始文本
        max_length: 最大长度
        suffix: 超出时添加的后缀

    Returns:
        str: 截断后的文本
    """
    if not text:
        return ""
    # 修复：max_length小于suffix长度时的处理
    max_length = max(len(suffix) + 1, max_length)
    if len(text) <= max_length:
        return text
    return text[: max_length - len(suffix)] + suffix


def mask_sensitive_info(value: str, visible_chars: int = 4) -> str:
    """
    脱敏敏感信息（修复：边界处理）

    Args:
        value: 原始值
        visible_chars: 末尾显示的字符数

    Returns:
        str: 脱敏后的字符串
    """
    if not value:
        return ""
    # 修复：visible_chars边界校验
    visible_chars = max(0, min(visible_chars, len(value)))
    if len(value) <= visible_chars:
        return "*" * len(value)
    return "*" * (len(value) - visible_chars) + value[-visible_chars:]


# ==================== 九、分页工具 ====================

from django.db.models import QuerySet


def paginate_queryset(queryset: QuerySet, page_num: int, page_size: int) -> tuple:
    """
    数据库层面分页（轻量级通用分页工具）

    特点：
    - 使用数据库层面的 LIMIT/OFFSET 分页（QuerySet slice）
    - 只查询当前页数据，避免全量加载到内存
    - 分别执行 count 查询和 slice 查询

    Args:
        queryset: Django QuerySet 查询集
        page_num: 页码，从1开始
        page_size: 每页条数

    Returns:
        tuple: (分页后的查询集 QuerySet, 总数 int)
    """
    # 参数边界校验
    page_num = max(1, page_num)
    page_size = max(1, page_size)

    # 轻量 count 查询
    total = queryset.count()

    # 数据库层面分页（QuerySet slice 不触发全量查询）
    start = (page_num - 1) * page_size
    end = start + page_size
    page_data = queryset[start:end]

    return page_data, total


def build_paged_response(page_data: QuerySet, total: int, page_num: int, page_size: int) -> dict:
    """
    构建分页响应数据结构

    Args:
        page_data: 分页后的数据列表
        total: 数据总数
        page_num: 当前页码
        page_size: 每页条数

    Returns:
        dict: 包含分页信息的响应数据
    """
    # 参数边界校验
    page_num = max(1, page_num)
    page_size = max(1, page_size)

    pages = (total + page_size - 1) // page_size if page_size > 0 else 0

    return {
        'total': total,
        'pages': pages,
        'page_num': page_num,
        'page_size': page_size,
        'list': list(page_data) if page_data else []
    }