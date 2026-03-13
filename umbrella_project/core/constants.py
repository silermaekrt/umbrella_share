# -*- coding: utf-8 -*-
"""全局常量：错误码/分页/枚举/业务规则等，适配共享雨伞V5.0纯信用分方案"""

from enum import Enum, IntEnum
from django.db import models
# 【优化】导入DjangoDecimal类型提示，适配Django模型字段定义
from django.db.models import DecimalField


# ==================== 错误码 ====================
class ErrorCode(IntEnum):
    """错误码定义 - 模块段号规则：
    1xxx: 用户模块 | 2xxx: 借伞模块 | 3xxx: 订单/还伞模块 | 4xxx: 站点/雨伞模块 | 6xxx: 文件上传模块 | 9xxx: 系统通用
    """
    # 用户模块 (1xxx)
    USER_OPENID_EMPTY = 1001  # openid为空
    USER_NOT_FOUND = 1002  # 用户不存在
    CREDIT_FROZEN = 1003  # 信用分冻结

    # 借伞模块 (2xxx)
    BORROW_CREDIT_LOW = 2001  # 信用分低于60分，禁止借伞
    BORROW_ACTIVE_ORDER = 2002  # 存在进行中的借伞订单
    BORROW_NO_ACTIVE_ORDER = 2003  # 无进行中订单【新增-V5.0】

    # 订单/还伞模块 (3xxx) 【修复】严格遵循3xxx段号，解决与借伞模块的编号冲突
    ORDER_EXISTS = 3001  # 存在进行中的订单
    ORDER_NOT_FOUND = 3002  # 订单不存在
    ORDER_INVALID_STATUS = 3003  # 订单状态无效
    RETURN_NOT_RENTING = 3004  # 订单非借出中状态，无法还伞
    RETURN_ORDER_NOT_FOUND = 3005  # 还伞对应的订单不存在

    # 站点/雨伞模块 (4xxx)
    UMBRELLA_NOT_FOUND = 4001  # 雨伞不存在
    UMBRELLA_BORROWED = 4002  # 雨伞已被借出
    STATION_NOT_FOUND = 4003  # 站点不存在/已禁用
    UMBRELLA_LOST = 4004  # 雨伞已丢失

    # 文件上传模块 (6xxx)
    FILE_NO_FILE = 6001  # 请选择要上传的文件
    FILE_SIZE_EXCEEDED = 6002  # 文件大小超出限制
    FILE_TYPE_NOT_SUPPORTED = 6003  # 不支持的文件格式
    FILE_UPLOAD_FAILED = 6004  # 文件上传失败
    FILE_PROCESSING_FAILED = 6005  # 图片处理失败

    # 系统通用错误 (9xxx)
    PARAM_ERROR = 9001  # 参数错误
    DB_ERROR = 9002  # 数据库异常
    UNAUTHORIZED = 9003  # 未登录/token过期
    FORBIDDEN_ACCESS = 9004  # 无权限访问
    FORBIDDEN_ORDER = 9005  # 无权查看该订单
    WX_API_ERROR = 9006  # 微信API调用失败


class HttpStatus:
    """HTTP状态码映射 - 错误码对应标准HTTP返回码"""
    _MAP = {
        ErrorCode.USER_OPENID_EMPTY: 400,
        ErrorCode.USER_NOT_FOUND: 404,
        ErrorCode.CREDIT_FROZEN: 400,
        ErrorCode.BORROW_CREDIT_LOW: 400,
        ErrorCode.BORROW_ACTIVE_ORDER: 400,
        ErrorCode.BORROW_NO_ACTIVE_ORDER: 400,
        ErrorCode.ORDER_EXISTS: 400,
        ErrorCode.ORDER_NOT_FOUND: 404,
        ErrorCode.ORDER_INVALID_STATUS: 400,
        ErrorCode.RETURN_NOT_RENTING: 400,
        ErrorCode.RETURN_ORDER_NOT_FOUND: 404,
        ErrorCode.UMBRELLA_NOT_FOUND: 404,
        ErrorCode.UMBRELLA_BORROWED: 400,
        ErrorCode.STATION_NOT_FOUND: 404,
        ErrorCode.UMBRELLA_LOST: 400,
        ErrorCode.FILE_NO_FILE: 400,
        ErrorCode.FILE_SIZE_EXCEEDED: 400,
        ErrorCode.FILE_TYPE_NOT_SUPPORTED: 400,
        ErrorCode.FILE_UPLOAD_FAILED: 500,
        ErrorCode.FILE_PROCESSING_FAILED: 500,
        ErrorCode.PARAM_ERROR: 400,
        ErrorCode.DB_ERROR: 500,
        ErrorCode.UNAUTHORIZED: 401,
        ErrorCode.FORBIDDEN_ACCESS: 403,
        ErrorCode.FORBIDDEN_ORDER: 403,
        ErrorCode.WX_API_ERROR: 400,
    }

    @classmethod
    def get(cls, code: ErrorCode) -> int:
        return cls._MAP.get(code, 400)


# ==================== 状态枚举 ====================
class OrderStatus(Enum):
    """订单状态 - 仅 RENTING/RETURNED（LOST 不是订单状态）【V5.0】"""
    RENTING = "RENTING"
    RETURNED = "RETURNED"

    @property
    def label(self) -> str:
        """【修复】用枚举匹配替代字典硬取值，避免KeyError"""
        if self == self.RENTING:
            return "借出中"
        elif self == self.RETURNED:
            return "已归还"
        return "未知状态"

    @classmethod
    def choices(cls):
        """Django模型choices适配格式"""
        return tuple((s.value, s.label) for s in cls)


class UmbrellaStatus(Enum):
    """雨伞状态【V5.0 + 报修模块】"""
    AVAILABLE = "AVAILABLE"
    BORROWED = "BORROWED"
    LOST = "LOST"
    MAINTENANCE = "MAINTENANCE"  # 维修中

    @property
    def label(self) -> str:
        """【修复】用枚举匹配替代字典硬取值，避免KeyError"""
        if self == self.AVAILABLE:
            return "可借"
        elif self == self.BORROWED:
            return "已借出"
        elif self == self.LOST:
            return "丢失"
        elif self == self.MAINTENANCE:
            return "维修中"
        return "未知状态"

    @classmethod
    def choices(cls):
        return tuple((s.value, s.label) for s in cls)


class CreditLevel(Enum):
    """信用等级 - 使用 WARNING 而非 POOR【V5.0】"""
    EXCELLENT = "EXCELLENT"
    GOOD = "GOOD"
    NORMAL = "NORMAL"
    WARNING = "WARNING"
    FROZEN = "FROZEN"

    @property
    def label(self) -> str:
        """【修复】用枚举匹配替代字典硬取值，避免KeyError"""
        if self == self.EXCELLENT:
            return "优秀"
        elif self == self.GOOD:
            return "良好"
        elif self == self.NORMAL:
            return "一般"
        elif self == self.WARNING:
            return "警告"
        elif self == self.FROZEN:
            return "冻结"
        return "未知等级"

    @classmethod
    def choices(cls):
        return tuple((s.value, s.label) for s in cls)


class StationStatus(Enum):
    """站点状态 - 使用 NORMAL 而非 ACTIVE【V5.0】"""
    NORMAL = "NORMAL"
    DISABLED = "DISABLED"

    @property
    def label(self) -> str:
        return "正常" if self == self.NORMAL else "已禁用"

    @classmethod
    def choices(cls):
        return tuple((s.value, s.label) for s in cls)


class StationLevel(Enum):
    """站点等级【新增-V5.0】"""
    LEVEL_A = "A"
    LEVEL_B = "B"
    LEVEL_C = "C"

    @property
    def label(self) -> str:
        """【修复】用枚举匹配替代字典硬取值，避免KeyError"""
        if self == self.LEVEL_A:
            return "A级"
        elif self == self.LEVEL_B:
            return "B级"
        elif self == self.LEVEL_C:
            return "C级"
        return "未知等级"

    @classmethod
    def choices(cls):
        return tuple((s.value, s.label) for s in cls)


# ==================== 配置类 ====================
class Pagination:
    """分页配置 - 全局通用分页规则【V5.0】"""
    DEFAULT_PAGE_NUM = 1  # 默认页码
    DEFAULT_PAGE_SIZE = 10  # 默认每页条数
    MAX_PAGE_SIZE = 100  # 最大每页条数（防止分页查询性能问题）
    PAGE_NUM_KEY = "page_num"  # 前端传参键名
    PAGE_SIZE_KEY = "page_size"  # 前端传参键名


class Coordinate:
    """经纬度配置 - 适配Django模型和地理校验【V5.0】"""
    # 【优化】Django模型DecimalField参数，直接解包使用：models.DecimalField(**Coord.FIELD_PARAMS_LAT)
    FIELD_PARAMS_LAT = {"max_digits": 10, "decimal_places": 6}
    FIELD_PARAMS_LNG = {"max_digits": 10, "decimal_places": 6}
    LATITUDE_MIN = -90.0  # 纬度最小值
    LATITUDE_MAX = 90.0  # 纬度最大值
    LONGITUDE_MIN = -180.0  # 经度最小值
    LONGITUDE_MAX = 180.0  # 经度最大值
    PRECISION = 6  # 经纬度保留小数位数


class TimeFormat:
    """时间格式 - 全局统一时间格式化规则【V5.0】"""
    FULL_DATETIME = "%Y-%m-%d %H:%M:%S"  # 完整时间（含时分秒）
    FULL_DATE = "%Y-%m-%d"  # 完整日期（仅年月日）
    SIMPLE_DATE = "%Y%m%d"  # 简洁日期（无分隔符）【新增-V5.0】
    TIMEZONE_STR = "Asia/Shanghai"  # 时区字符串
    # 使用 zoneinfo（Python 3.9+ 标准库，Linux 兼容）
    from zoneinfo import ZoneInfo
    TIMEZONE = ZoneInfo(TIMEZONE_STR)


class Auth:
    """认证配置 - 接口登录/鉴权规则【V5.0】"""
    HEADER = "Authorization"  # 鉴权请求头
    TOKEN_PREFIX = "Bearer"  # Token前缀（空格分隔）
    OPENID_KEY = "openid"  # OpenID在Token/参数中的键名


class Credit:
    """信用分配置 - 纯信用分借伞核心规则【V5.0】"""
    INITIAL = 80  # 新用户初始信用分
    MAX = 150  # 信用分上限
    MIN = 0  # 信用分下限
    BORROW_THRESHOLD = 60  # 借伞信用分阈值（低于此值禁止借伞）

    # 等级阈值 - 左闭右闭区间
    LEVEL_EXCELLENT_MIN = 120  # 优秀等级最小值
    LEVEL_EXCELLENT_MAX = 150  # 优秀等级最大值
    LEVEL_GOOD_MIN = 100  # 良好等级最小值
    LEVEL_GOOD_MAX = 119  # 良好等级最大值
    LEVEL_NORMAL_MIN = 80  # 一般等级最小值
    LEVEL_NORMAL_MAX = 99  # 一般等级最大值
    LEVEL_WARNING_MIN = 60  # 警告等级最小值
    LEVEL_WARNING_MAX = 79  # 警告等级最大值
    LEVEL_FROZEN_MIN = 0  # 冻结等级最小值
    LEVEL_FROZEN_MAX = 59  # 冻结等级最大值

    # 奖惩规则 - 单位：【信用分】【新增-V5.0】
    BONUS_ON_TIME_RETURN = 1  # 按时归还（≤24h）每次加1分
    BONUS_MILESTONE = 3  # 归还里程碑（第3/6/9次）每次加3分
    BONUS_CONSECUTIVE = 5  # 连续按时归还10次，一次性加5分
    DEDUCT_OVERDUE_24H = 5  # 逾期≤24h归还，每次扣5分
    DEDUCT_OVERDUE_24H_PLUS = 20  # 逾期>24h归还，每次扣20分
    DEDUCT_NOT_RETURN = 50  # 超7天未还（强制买断），一次性扣50分


class Order:
    """订单配置 - 借还伞订单核心规则【V5.0】"""
    FREE_HOURS = 24.0  # 免费借用时长（单位：小时）
    NO_PREFIX = "RENT"  # 订单编号前缀

    # 业务规则【新增-V5.0】
    OVERDUE_THRESHOLD_HOURS = 24  # 逾期判定时长（单位：小时，超此时长算逾期）
    FORCE_CLOSE_DAYS = 7  # 强制买断天数（单位：自然天，超此时长订单强制关闭并计丢失）
    CHECK_INTERVAL_MINUTES = 60  # 逾期定时检测间隔（单位：分钟）


class ErrorMessage:
    """错误消息映射 - 错误码对应前端展示的提示语"""
    _MAP = {
        ErrorCode.USER_OPENID_EMPTY: "openid为空",
        ErrorCode.USER_NOT_FOUND: "用户不存在",
        ErrorCode.CREDIT_FROZEN: "信用分已被冻结",
        ErrorCode.BORROW_CREDIT_LOW: "信用分低于60分，禁止借伞",
        ErrorCode.BORROW_ACTIVE_ORDER: "存在进行中的借伞订单，请先归还后再借",
        ErrorCode.BORROW_NO_ACTIVE_ORDER: "无进行中的借伞订单",
        ErrorCode.ORDER_EXISTS: "存在进行中的订单，无法重复创建",
        ErrorCode.ORDER_NOT_FOUND: "订单不存在",
        ErrorCode.ORDER_INVALID_STATUS: "订单状态无效，无法执行当前操作",
        ErrorCode.RETURN_NOT_RENTING: "订单非借出中状态，无法执行还伞操作",
        ErrorCode.RETURN_ORDER_NOT_FOUND: "还伞对应的订单不存在，请检查订单号",
        ErrorCode.UMBRELLA_NOT_FOUND: "雨伞不存在，请检查雨伞编号",
        ErrorCode.UMBRELLA_BORROWED: "该雨伞已被借出，无法重复借伞",
        ErrorCode.STATION_NOT_FOUND: "站点不存在或已禁用，请选择其他站点",
        ErrorCode.UMBRELLA_LOST: "该雨伞已标记丢失，无法借伞",
        ErrorCode.FILE_NO_FILE: "请选择要上传的文件",
        ErrorCode.FILE_SIZE_EXCEEDED: "文件大小超出限制",
        ErrorCode.FILE_TYPE_NOT_SUPPORTED: "不支持的文件格式",
        ErrorCode.FILE_UPLOAD_FAILED: "文件上传失败",
        ErrorCode.FILE_PROCESSING_FAILED: "图片处理失败，请重试",
        ErrorCode.PARAM_ERROR: "请求参数错误，请检查后重试",
        ErrorCode.DB_ERROR: "服务器数据库异常，请稍后再试",
        ErrorCode.UNAUTHORIZED: "未登录或登录状态已过期，请重新登录",
        ErrorCode.FORBIDDEN_ACCESS: "无权限执行当前操作",
        ErrorCode.FORBIDDEN_ORDER: "无权查看该订单，仅可查看自己的订单",
        ErrorCode.WX_API_ERROR: "微信登录失败，请稍后重试",
    }

    @classmethod
    def get(cls, code: ErrorCode, default: str = "未知错误") -> str:
        """【优化】简化default逻辑，直接设置默认值"""
        return cls._MAP.get(code, default)


# Response 保持 dict 格式（向后兼容V4.x）
ResponseCode = {"SUCCESS": 200}
ResponseMsg = {"SUCCESS": "success"}

# ==================== 快捷别名 ====================
EC = ErrorCode  # 错误码别名
OC = OrderStatus  # 订单状态别名
UC = UmbrellaStatus  # 雨伞状态别名
CC = CreditLevel  # 信用等级别名
SC = StationStatus  # 站点状态别名
SL = StationLevel  # 站点等级别名【新增-V5.0】
Pg = Pagination  # 分页配置别名
Coord = Coordinate  # 经纬度配置别名
TF = TimeFormat  # 时间格式别名
ErrMsg = ErrorMessage  # 错误消息别名

__all__ = [
    # 错误码
    'ErrorCode', 'HttpStatus',
    # 状态枚举
    'OrderStatus', 'UmbrellaStatus', 'CreditLevel', 'StationStatus', 'StationLevel',
    # 报修模块枚举【新增-V5.0+报修模块】
    'CreditChangeType', 'DamageType', 'ReportStatus', 'RelatedType',
    # 配置类
    'Pagination', 'Coordinate', 'TimeFormat', 'Auth', 'Credit', 'Order',
    'ErrorMessage', 'ResponseCode', 'ResponseMsg',
    # 快捷别名
    'EC', 'OC', 'UC', 'CC', 'SC', 'SL', 'Pg', 'Coord', 'TF', 'ErrMsg',
]


# ==================== 报修模块枚举【新增-V5.0+报修模块】 ====================
class CreditChangeType(models.TextChoices):
    """信用分变动类型"""
    # 借还相关
    RETURN_ON_TIME = 'RETURN_ON_TIME', '按时归还'
    RETURN_MILESTONE_3 = 'RETURN_MILESTONE_3', '第3次连续归还'
    RETURN_MILESTONE_6 = 'RETURN_MILESTONE_6', '第6次连续归还'
    RETURN_MILESTONE_9 = 'RETURN_MILESTONE_9', '第9次连续归还'
    RETURN_10_CONSECUTIVE = 'RETURN_10_CONSECUTIVE', '连续10次归还'
    OVERDUE_NORMAL = 'OVERDUE_NORMAL', '普通逾期'
    OVERDUE_MALICIOUS = 'OVERDUE_MALICIOUS', '恶意逾期'
    AUTO_CLOSE_7D = 'AUTO_CLOSE_7D', '超7天未还'
    # 报修相关
    REPORT_APPROVED = 'REPORT_APPROVED', '报修奖励'


class DamageType(models.TextChoices):
    """损坏类型"""
    UMBRELLA_SURFACE = 'UMBRELLA_SURFACE', '伞面破损'
    UMBRELLA_BONE = 'UMBRELLA_BONE', '伞骨断裂'
    UMBRELLA_HANDLE = 'UMBRELLA_HANDLE', '伞柄损坏'
    OTHER = 'OTHER', '其他'


class ReportStatus(models.TextChoices):
    """报修状态"""
    PENDING = 'PENDING', '待审核'
    REVIEWING = 'REVIEWING', '审核中'
    APPROVED = 'APPROVED', '已通过'
    REJECTED = 'REJECTED', '已拒绝'


class RelatedType(models.TextChoices):
    """关联业务类型"""
    ORDER = 'ORDER', '订单'
    REPORT = 'REPORT', '报修单'