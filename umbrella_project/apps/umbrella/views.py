# 雨伞模块 - 视图层

# -*- coding: utf-8 -*-
"""
雨伞模块 - 视图层
严格遵循轻量原则：仅做3件事
1. 实例化序列化器校验参数
2. 调用services函数
3. 返回标准成功响应
"""

from django.http import HttpResponse
from rest_framework.views import APIView
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import BasePermission
from core.exceptions import BusinessException


# 自定义权限类：允许匿名访问（兼容旧版本 DRF）
class AllowAnonymous(BasePermission):
    """允许所有请求（包括未认证用户）"""
    def has_permission(self, request, view):
        return True


from core.constants import EC
from core.responses import success_response
from core.qrcode import generate_qrcode_bytes

from apps.umbrella.serializers import (
    UmbrellaScanQuerySerializer,
    UmbrellaScanValidateSerializer,
)
from apps.umbrella.services import (
    scan_umbrella,
    validate_umbrella_for_borrow,
    get_umbrella_detail,
)


# ==================== 7.1/7.3 雨伞扫码查询与验证 ====================

class UmbrellaScanView(APIView):
    """
    雨伞扫码查询与验证
    - GET: 7.1 雨伞扫码查询
    - POST: 7.3 扫码验证（借伞前校验）
    接口: GET/POST /api/v1/umbrellas/scan
    权限: 需携带Token
    """

    def get(self, request):
        # 登录态校验
        if not request.user or not request.user.is_authenticated:
            raise BusinessException(
                code=EC.UNAUTHORIZED,
                message="未登录或token已过期"
            )

        # 1. 实例化序列化器校验查询参数
        serializer = UmbrellaScanQuerySerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)

        # 2. 调用services函数
        result = scan_umbrella(code=serializer.validated_data['code'])

        # 3. 返回标准成功响应
        return success_response(data=result)

    def post(self, request):
        # 登录态校验
        if not request.user or not request.user.is_authenticated:
            raise BusinessException(
                code=EC.UNAUTHORIZED,
                message="未登录或token已过期"
            )

        # 1. 实例化序列化器校验请求体参数
        serializer = UmbrellaScanValidateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # 2. 调用services函数
        result = validate_umbrella_for_borrow(
            umbrella_code=serializer.validated_data['umbrella_code'],
            station_id=serializer.validated_data['station_id']
        )

        # 3. 返回标准成功响应
        return success_response(data=result)


# ==================== 7.2 雨伞状态查询 ====================

class UmbrellaDetailView(APIView):
    """
    雨伞状态查询
    接口: GET /api/v1/umbrellas/{umbrella_id}
    权限: 前端可调用
    """

    def get(self, request, umbrella_id):
        # 路径参数简单类型校验
        try:
            umbrella_id = int(umbrella_id)
        except (ValueError, TypeError):
            raise BusinessException(code=EC.PARAM_ERROR, message="参数错误：雨伞ID格式不正确")

        # 1. 无需请求体序列化器

        # 2. 调用services函数
        result = get_umbrella_detail(umbrella_id=umbrella_id)

        # 3. 返回标准成功响应
        return success_response(data=result)


# ==================== 7.4 获取雨伞二维码图片 ====================

@api_view(['GET'])
@permission_classes([AllowAnonymous])  # 允许匿名访问（公开接口）
def umbrella_qrcode_view(request, umbrella_code):
    """
    获取雨伞二维码图片
    接口: GET /api/v1/umbrellas/qrcode/<umbrella_code>
    权限: 公开（管理员可调用）
    """
    # 验证编号格式
    if not umbrella_code or len(umbrella_code) > 50:
        raise BusinessException(code=EC.PARAM_ERROR, message="参数错误：雨伞编号格式不正确")

    try:
        # 生成二维码图片
        qr_bytes = generate_qrcode_bytes(umbrella_code)

        # 返回 PNG 图片
        response = HttpResponse(qr_bytes, content_type='image/png')
        response['Content-Disposition'] = f'inline; filename="{umbrella_code}.png"'
        return response

    except Exception as e:
        raise BusinessException(code=EC.WX_API_ERROR, message=f"二维码生成失败: {str(e)}")
