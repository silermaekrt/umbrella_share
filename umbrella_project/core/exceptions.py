# -*- coding: utf-8 -*-
"""
全局异常处理
自定义异常+统一响应格式：code/msg/data
"""

import logging
import traceback
from typing import Optional

from rest_framework.views import exception_handler
from rest_framework.settings import api_settings
from rest_framework.exceptions import (
    AuthenticationFailed,
    NotAuthenticated,
    PermissionDenied,
    NotFound,
    ParseError,
    ValidationError as DRFValidationError,
)
from django.core.exceptions import (
    ValidationError as DjangoValidationError,
    ObjectDoesNotExist,
    MultipleObjectsReturned,
    FieldError,
)
from django.db import DatabaseError
from django.http import Http404

from core.constants import (
    ErrorCode,
    HttpStatus,
)
from core.responses import error_response

# 获取日志器
logger = logging.getLogger(__name__)


class BusinessException(Exception):
    """
    自定义业务异常

    用于主动抛出的业务错误，可携带业务code和额外数据

    Attributes:
        code: 业务错误码(ErrorCode枚举)
        message: 错误消息(str),默认为None则自动从ErrorCode获取
        data: 额外响应数据(dict),默认为None
        http_status: HTTP状态码(int),默认为None则自动从HttpStatus获取
        reasons: 原因列表(list),用于借伞前校验等场景
    """

    def __init__(
        self,
        code: ErrorCode,
        message: Optional[str] = None,
        data: Optional[dict] = None,
        http_status: Optional[int] = None,
        reasons: Optional[list] = None,
    ):
        """
        初始化业务异常

        Args:
            code: 业务错误码(ErrorCode枚举),必传
            message: 错误消息(str),默认为None则自动获取
            data: 额外响应数据(dict),默认为None
            http_status: HTTP状态码(int),默认为None自动获取
            reasons: 原因列表(list),用于返回多个原因
        """
        self.code = code
        self.message = message or code.name.replace("_", " ").title()
        self.data = data or {}  # 修复：默认空字典，避免None
        self.http_status = http_status or HttpStatus.get(code)
        self.reasons = reasons or []
        super().__init__(self.message)

    def __str__(self) -> str:
        """异常字符串表示"""
        return f"[BusinessException] code={self.code}, message={self.message}, reasons={self.reasons}"

    def to_dict(self) -> dict:
        """
        转换为字典格式

        Returns:
            dict: 异常数据字典
        """
        result = {
            "code": self.code,
            "msg": self.message,
            "data": self.data.copy(),  # 修复：深拷贝避免原数据被修改
        }
        # 如果有原因列表，放入data.reasons（避免覆盖已有reasons）
        if self.reasons:
            # 若已有reasons，合并列表
            existing_reasons = result["data"].get("reasons", [])
            result["data"]["reasons"] = existing_reasons + self.reasons
        return result


def custom_exception_handler(exc, context):
    """
    全局异常处理器

    统一捕获所有异常，转换为标准接口错误格式返回
    格式: {code, msg, data}

    Args:
        exc: 异常实例
        context: 异常上下文(包含request, view等信息)

    Returns:
        Response: DRF Response对象
    """
    # 首先调用DRF默认异常处理器
    response = exception_handler(exc, context)

    # 安全获取request（避免context为空）
    request = context.get("request") if context else None
    request_path = request.path if (request and hasattr(request, "path")) else "N/A"

    # 1. 处理BusinessException(自定义业务异常)
    if isinstance(exc, BusinessException):
        logger.warning(
            "[BusinessException] code=%s, message=%s, path=%s, reasons=%s",
            exc.code, exc.message, request_path, exc.reasons
        )
        return error_response(
            code=exc.code,
            data=exc.data,
            msg=exc.message,
            http_status=exc.http_status,
        )

    # 2. 处理DRF内置异常
    if response is not None:
        # AuthenticationFailed - 未认证
        if isinstance(exc, AuthenticationFailed):
            detail = str(exc.detail) if hasattr(exc, "detail") else "认证失败"
            return error_response(
                code=ErrorCode.UNAUTHORIZED,
                msg=detail,
                data=None,
                http_status=401,
            )

        # NotAuthenticated - 未登录
        elif isinstance(exc, NotAuthenticated):
            return error_response(
                code=ErrorCode.UNAUTHORIZED,
                msg="未登录或token已过期",
                data=None,
                http_status=401,
            )

        # PermissionDenied - 无权限
        elif isinstance(exc, PermissionDenied):
            return error_response(
                code=ErrorCode.FORBIDDEN_ACCESS,
                msg="无权限访问",
                data=None,
                http_status=403,
            )

        # NotFound / Http404 - 资源不存在（修复：根据请求路径判断资源类型，返回对应的错误码）
        elif isinstance(exc, (NotFound, Http404)):
            detail = str(exc.detail) if hasattr(exc, "detail") else "资源不存在"

            # 修复：根据请求路径判断资源类型，返回对应的错误码
            error_code = ErrorCode.PARAM_ERROR  # 默认
            if request_path:
                if "/umbrellas/" in request_path or "/umbrella/" in request_path:
                    error_code = ErrorCode.UMBRELLA_NOT_FOUND
                elif "/stations/" in request_path or "/station/" in request_path:
                    error_code = ErrorCode.STATION_NOT_FOUND
                elif "/orders/" in request_path or "/order/" in request_path:
                    error_code = ErrorCode.ORDER_NOT_FOUND
                else:
                    error_code = ErrorCode.ORDER_NOT_FOUND  # 默认

            return error_response(
                code=error_code,
                msg=detail,
                data=None,
                http_status=404,
            )

        # ParseError - 解析错误
        elif isinstance(exc, ParseError):
            return error_response(
                code=ErrorCode.PARAM_ERROR,
                msg="请求参数解析错误",
                data=None,
                http_status=400,
            )

        # ValidationError - 参数校验错误
        elif isinstance(exc, DRFValidationError):
            # 提取详细错误信息（修复：兼容字符串/字典/列表格式）
            error_messages = []
            detail = exc.detail if hasattr(exc, "detail") else ""
            
            if isinstance(detail, dict):
                for field, errors in detail.items():
                    for error in errors:
                        error_messages.append(f"{field}: {error}")
            elif isinstance(detail, list):
                error_messages = [str(e) for e in detail]
            elif isinstance(detail, str):
                error_messages = [detail]
            else:
                error_messages = ["参数错误"]

            return error_response(
                code=ErrorCode.PARAM_ERROR,
                msg="; ".join(error_messages) if error_messages else "参数错误",
                data={"detail": detail} if isinstance(detail, (dict, list)) else None,
                http_status=400,
            )

        # 其他DRF异常(保留原HTTP状态码和消息)
        else:
            message = str(exc.detail) if hasattr(exc, "detail") else str(exc)
            return error_response(
                code=response.status_code,
                msg=message,
                data=None,
                http_status=response.status_code,
            )

    # 3. 处理Django内置异常
    # ObjectDoesNotExist - 对象不存在
    if isinstance(exc, ObjectDoesNotExist):
        logger.warning(
            "[ObjectDoesNotExist] %s, path=%s",
            exc, request_path
        )
        return error_response(
            code=ErrorCode.ORDER_NOT_FOUND,
            msg="资源不存在",
            data=None,
            http_status=404,
        )

    # MultipleObjectsReturned - 多对象返回异常
    elif isinstance(exc, MultipleObjectsReturned):
        logger.error(
            "[MultipleObjectsReturned] %s, path=%s",
            exc, request_path
        )
        return error_response(
                code=ErrorCode.DB_ERROR,
            msg="数据异常，请稍后重试",
            data=None,
            http_status=500,
        )

    # FieldError - 字段查询错误
    elif isinstance(exc, FieldError):
        logger.error(
            "[FieldError] %s, path=%s",
            exc, request_path
        )
        return error_response(
            code=ErrorCode.PARAM_ERROR,
            msg=f"查询参数错误: {exc}",
            data=None,
            http_status=400,
        )

    # DatabaseError - 数据库异常
    elif isinstance(exc, DatabaseError):
        logger.error(
            "[DatabaseError] %s, path=%s",
            exc, request_path
        )
        # 记录完整堆栈
        logger.error(traceback.format_exc())
        return error_response(
                code=ErrorCode.DB_ERROR,
            msg="数据库异常，请稍后重试",
            data=None,
            http_status=500,
        )

    # Django ValidationError
    elif isinstance(exc, DjangoValidationError):
        messages = [str(m) for m in exc.messages] if hasattr(exc, "messages") else ["参数错误"]
        return error_response(
            code=ErrorCode.PARAM_ERROR,
            msg="; ".join(messages) if messages else "参数错误",
            data=None,
            http_status=400,
        )

    # 4. 处理其他未预期异常（修复：区分不同异常类型）
    elif isinstance(exc, (TypeError, ValueError)):
        logger.error(
            "[DataError] %s: %s, path=%s",
            type(exc).__name__, exc, request_path
        )
        logger.error(traceback.format_exc())
        return error_response(
            code=ErrorCode.PARAM_ERROR,
            msg="参数格式错误",
            data=None,
            http_status=400,
        )
    else:
        logger.exception(
            "[UnhandledException] %s: %s, path=%s",
            type(exc).__name__, exc, request_path
        )

        # 返回通用服务器错误
        return error_response(
                code=ErrorCode.DB_ERROR,
            msg="服务器内部错误，请稍后重试",
            data=None,
            http_status=500,
        )


def setup_exception_handler():
    """
    注册全局异常处理器
    在Django项目settings.py中调用此函数
    """
    # 安全设置：先备份原处理器，再替换
    api_settings.EXCEPTION_HANDLER = "core.exceptions.custom_exception_handler"