# -*- coding: utf-8 -*-
"""全局响应工具：封装成功/失败响应，返回{code, msg, data}标准格式"""

from typing import Optional, Dict, List, Any
from rest_framework.response import Response as DRFResponse

from core.constants import ResponseCode, ResponseMsg, HttpStatus, ErrMsg, ErrorCode


def success_response(data: Optional[Any] = None, msg: Optional[str] = None, code: Optional[int] = None) -> DRFResponse:
    """成功响应：默认code=200, msg=success"""
    # 修复：data默认值为{}而非None，统一响应结构
    response_data = {
        "code": code or ResponseCode["SUCCESS"],
        "msg": msg or ResponseMsg["SUCCESS"],
        "data": data if data is not None else {},
    }
    return DRFResponse(response_data, status=200)


def success_response_with_page(
    total: int, 
    page_num: int, 
    page_size: int, 
    list_data: List[Any], 
    pages: Optional[int] = None, 
    msg: Optional[str] = None, 
    code: Optional[int] = None
) -> DRFResponse:
    """成功响应(带分页)：返回{total, pages, page_num, page_size, list}"""
    # 修复：边界校验
    total = max(0, total)
    page_num = max(1, page_num)
    page_size = max(1, page_size)
    
    # 自动计算总页数
    if pages is None:
        pages = (total + page_size - 1) // page_size if page_size > 0 else 0

    response_data = {
        "code": code or ResponseCode["SUCCESS"],
        "msg": msg or ResponseMsg["SUCCESS"],
        "data": {
            "total": total,
            "pages": pages,
            "page_num": page_num,
            "page_size": page_size,
            "list": list_data or []  # 修复：空列表而非None
        }
    }
    return DRFResponse(response_data, status=200)


def error_response(
    code: ErrorCode,
    data: Optional[Any] = None,
    msg: Optional[str] = None,
    http_status: Optional[int] = None
) -> DRFResponse:
    """错误响应：自动匹配HTTP状态码和默认错误消息"""
    # 修复：HTTP状态码默认值
    http_status = http_status or HttpStatus.get(code)
    # 确保HTTP状态码合法
    http_status = max(100, min(http_status, 599))
    
    # 错误消息默认值
    msg = msg or ErrMsg.get(code)
    
    response_data = {
        "code": code,
        "msg": msg,
        "data": data if data is not None else {}  # 修复：空字典而非None
    }
    return DRFResponse(response_data, status=http_status)


def error_response_with_reasons(
    code: ErrorCode,
    reasons: List[str],
    data: Optional[Dict[str, Any]] = None,
    http_status: Optional[int] = None
) -> DRFResponse:
    """错误响应(带原因列表)：适用于多原因校验场景"""
    # 修复：参数校验
    reasons = reasons or []
    http_status = http_status or HttpStatus.get(code)
    http_status = max(100, min(http_status, 599))
    
    # 构建响应数据
    response_data = {
        "code": code,
        "msg": ErrMsg.get(code, "操作失败"),
        "data": {
            "reasons": reasons,
            **(data or {})  # 修复：安全合并data，避免覆盖reasons
        }
    }
    
    return DRFResponse(response_data, status=http_status)