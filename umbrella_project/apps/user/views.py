# -*- coding: utf-8 -*-
"""
用户模块 - 视图层
严格遵循轻量原则：仅做3件事
1. 实例化序列化器校验参数
2. 调用services函数
3. 返回标准成功响应
"""

import logging
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from core.exceptions import BusinessException
from core.constants import ErrorCode
from core.responses import success_response
from core.authentication import WeChatMiniProgramAuth

from apps.user.serializers import WxLoginSerializer, UpdateAvatarSerializer, UpdateUserInfoSerializer
from apps.user.services import wx_login, get_user_profile, get_user_credit_info, save_avatar_file

logger = logging.getLogger(__name__)


# ==================== 2.1 微信登录/注册 ====================

class WxLoginView(APIView):
    """
    微信登录/注册
    接口: POST /api/v1/user/wx_login
    权限: 前端可调用（无需登录）

    支持两种登录方式：
    1. 仅传入 js_code 和 nickname（无头像）：快速登录
    2. 传入 js_code、nickname 和 avatar 文件：登录并上传头像
    """
    permission_classes = [AllowAny]  # 允许未登录访问

    def post(self, request):
        # 1. 实例化序列化器校验参数
        serializer = WxLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # 2. 直接将 avatar 传给 service，由 wx_login 内部统一处理文件上传或URL
        avatar_value = serializer.validated_data.get('avatar')

        try:
            result = wx_login(
                js_code=serializer.validated_data['js_code'],
                nickname=serializer.validated_data.get('nickname'),
                avatar=avatar_value
            )
        except BusinessException as e:
            # 如果是文件上传相关错误，返回错误信息
            if e.code == ErrorCode.FILE_TYPE_NOT_SUPPORTED:
                return Response({
                    'code': e.code,
                    'msg': e.message
                }, status=status.HTTP_400_BAD_REQUEST)
            raise

        # 3. 返回标准成功响应
        return success_response(data=result)


# ==================== 2.2 用户基础信息查询 ====================

class UserProfileView(APIView):
    """
    用户基础信息查询
    接口: GET /api/v1/user/profile
    权限: 需携带Token
    """

    def get(self, request):
        # 登录态校验
        if not request.user or not request.user.is_authenticated:
            raise BusinessException(
                code=ErrorCode.UNAUTHORIZED,
                message="未登录或token已过期"
            )

        # 1. 无需序列化器校验参数（无需额外参数）

        # 2. 调用services函数
        result = get_user_profile(user_id=request.user.id)

        # 3. 返回标准成功响应
        return success_response(data=result)


# ==================== 2.3 用户信用分/等级查询 ====================

class UserCreditView(APIView):
    """
    用户信用分/等级查询
    接口: GET /api/v1/user/credit
    权限: 需携带Token
    """

    def get(self, request):
        # 登录态校验
        if not request.user or not request.user.is_authenticated:
            raise BusinessException(
                code=ErrorCode.UNAUTHORIZED,
                message="未登录或token已过期"
            )

        # 1. 无需序列化器校验参数（无需额外参数）

        # 2. 调用services函数
        result = get_user_credit_info(user_id=request.user.id)

        # 3. 返回标准成功响应
        return success_response(data=result)


# ==================== 2.4 更换用户头像 ====================

class UpdateAvatarView(APIView):
    """
    更换用户头像
    接口: PUT/POST /api/v1/user/avatar
    权限: 需携带Token

    支持 PUT（文档规范）和 POST（前端upload函数默认方法）两种请求方式
    """

    def _update_avatar(self, request):
        """统一的头像更新逻辑"""
        logger.info("="*50)
        logger.info("开始处理头像上传")
        logger.info("user: %s, is_authenticated: %s", request.user, request.user.is_authenticated if request.user else None)
        
        # 登录态校验
        if not request.user or not request.user.is_authenticated:
            logger.error("用户未登录或token已过期")
            raise BusinessException(
                code=ErrorCode.UNAUTHORIZED,
                message="未登录或token已过期"
            )

        # 1. 实例化序列化器校验参数
        logger.info("开始校验上传数据...")
        logger.info("request.data keys: %s", list(request.data.keys()))
        logger.info("avatar in request.data: %s", 'avatar' in request.data)

        serializer = UpdateAvatarSerializer(data=request.data)
        try:
            serializer.is_valid(raise_exception=True)
        except Exception as e:
            logger.error("序列化器验证失败: %s", str(e))
            logger.error("序列化器错误详情: %s", serializer.errors)
            raise

        avatar_file = serializer.validated_data['avatar']
        user_id = request.user.id

        logger.info("文件信息: name=%s, size=%s, content_type=%s",
                   avatar_file.name, avatar_file.size, getattr(avatar_file, 'content_type', 'N/A'))

        # 2. 保存头像文件并获取URL
        logger.info("开始保存头像文件...")
        avatar_url = save_avatar_file(avatar_file, user_id)
        logger.info("头像文件保存成功: url=%s", avatar_url)

        # 3. 更新用户头像
        from apps.user.models import User
        try:
            user = User.objects.get(id=user_id)
            user.avatar = avatar_url
            user.save(update_fields=['avatar', 'updated_at'])
        except User.DoesNotExist:
            raise BusinessException(
                code=ErrorCode.USER_NOT_FOUND,
                message="用户不存在"
            )

        logger.info("用户头像更新成功: user_id=%s", user_id)

        # 4. 返回成功响应
        return success_response(data={
            'avatar': avatar_url
        })

    def put(self, request):
        """PUT 方法（文档规范）"""
        return self._update_avatar(request)

    def post(self, request):
        """POST 方法（兼容前端upload函数）"""
        return self._update_avatar(request)


# ==================== 2.5.1 Base64 格式上传头像 ====================

class UploadAvatarBase64View(APIView):
    """
    使用 Base64 格式上传用户头像
    接口: POST /api/v1/user/avatar_base64
    权限: 需携带Token

    兼容微信小程序临时文件失效的情况
    """

    def post(self, request):
        logger.info("="*50)
        logger.info("开始处理 Base64 头像上传")

        # 登录态校验
        if not request.user or not request.user.is_authenticated:
            logger.error("用户未登录")
            raise BusinessException(
                code=ErrorCode.UNAUTHORIZED,
                message="未登录或token已过期"
            )

        user_id = request.user.id
        logger.info("用户ID: %s", user_id)

        # 获取 Base64 数据
        image_base64 = request.data.get('image')
        filename = request.data.get('filename', 'avatar.jpg')

        if not image_base64:
            logger.error("未收到图片数据")
            raise BusinessException(
                code=ErrorCode.FILE_UPLOAD_FAILED,
                message="缺少图片数据"
            )

        logger.info("文件名: %s, 数据长度: %d", filename, len(image_base64))

        try:
            # 调用服务函数处理 Base64 图片
            from apps.user.services import save_avatar_base64
            avatar_url = save_avatar_base64(image_base64, user_id, filename)
            logger.info("头像保存成功: url=%s", avatar_url)

            # 更新用户头像
            from apps.user.models import User
            user = User.objects.get(id=user_id)
            user.avatar = avatar_url
            user.save(update_fields=['avatar', 'updated_at'])
            logger.info("用户头像已更新: user_id=%s", user_id)

            return success_response(data={
                'avatar': avatar_url
            })

        except Exception as e:
            logger.error("头像处理失败: %s", str(e))
            raise BusinessException(
                code=ErrorCode.FILE_UPLOAD_FAILED,
                message=f"头像上传失败: {str(e)}"
            )


# ==================== 2.5 更新用户信息（完善资料） ====================

class UpdateUserInfoView(APIView):
    """
    更新用户信息（完善资料）
    接口: POST /api/v1/user/update_info
    权限: 需携带Token

    用于用户首次登录后完善昵称和头像信息，不创建新用户
    """
    authentication_classes = [WeChatMiniProgramAuth]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        # 1. 添加调试日志
        logger.info("="*50)
        logger.info("update_info 请求数据: %s", request.data)

        # 1. 实例化序列化器校验参数
        serializer = UpdateUserInfoSerializer(data=request.data)

        # 添加详细验证日志
        if not serializer.is_valid():
            logger.error("序列化器验证失败: %s", serializer.errors)
            serializer.is_valid(raise_exception=True)

        logger.info("序列化器验证通过")

        # 2. 验证请求用户ID与Token中的用户ID一致
        token_user_id = request.user.id
        request_user_id = serializer.validated_data['user_id']

        if token_user_id != request_user_id:
            raise BusinessException(
                code=ErrorCode.FORBIDDEN_ACCESS,
                message="无权修改其他用户的信息"
            )

        # 3. 更新用户信息
        from apps.user.models import User
        try:
            user = User.objects.get(id=request_user_id, is_active=True)
        except User.DoesNotExist:
            raise BusinessException(
                code=ErrorCode.USER_NOT_FOUND,
                message="用户不存在"
            )

        # 只更新有值的字段
        update_fields = []
        nickname = serializer.validated_data.get('nickname')
        avatar = serializer.validated_data.get('avatar')

        logger.info("update_info 收到的 avatar: %s", avatar)

        if nickname is not None and nickname != '':
            user.nickname = nickname
            update_fields.append('nickname')

        if avatar is not None and avatar != '':
            user.avatar = avatar
            update_fields.append('avatar')
            logger.info("更新用户头像为: %s", avatar)

        if update_fields:
            user.save(update_fields=update_fields + ['updated_at'])
            logger.info("用户信息更新成功: user_id=%s, fields=%s", request_user_id, update_fields)
        else:
            logger.info("用户信息无更新: user_id=%s", request_user_id)

        # 4. 返回更新后的用户信息
        logger.info("返回的 avatar: %s", user.avatar)
        return success_response(data={
            'user_id': user.id,
            'nickname': user.nickname,
            'avatar': user.avatar,
            'credit_score': user.credit_score,
            'credit_level': user.credit_level
        })
