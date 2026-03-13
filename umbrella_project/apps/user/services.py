# -*- coding: utf-8 -*-
"""
用户模块业务服务层
微信登录/自动注册、信用分查询/计算、文件上传
"""

import logging
import os
import uuid
import mimetypes
from typing import Optional, Tuple, Dict, Any
from core.authentication import WeChatMiniProgramAuth
from core.oss_storage import get_oss_storage
from django.db import transaction
from django.utils import timezone
from django.utils.timezone import localtime
from django.conf import settings
import requests

from core.exceptions import BusinessException
from core.constants import (
    ErrorCode,
    Credit,
    CreditLevel,
    TF,
)
from core.utils import calculate_credit_level

from apps.user.models import User


logger = logging.getLogger(__name__)


# ==================== 文件上传配置 ====================

AVATAR_ALLOWED_EXTENSIONS = ['jpg', 'jpeg', 'png', 'gif', 'webp']
AVATAR_ALLOWED_MIME_TYPES = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
AVATAR_MAX_SIZE = 2 * 1024 * 1024  # 2MB


def validate_avatar_file(image_file) -> Tuple[bool, str]:
    """
    验证上传的头像文件

    Args:
        image_file: Django UploadedFile 对象

    Returns:
        tuple: (is_valid, error_message)
    """
    if not image_file:
        return False, "请选择要上传的头像"

    # 1. 验证扩展名
    file_ext = os.path.splitext(image_file.name)[1].lower().strip('.')
    if file_ext not in AVATAR_ALLOWED_EXTENSIONS:
        return False, f"不支持的图片格式，请上传 {', '.join(AVATAR_ALLOWED_EXTENSIONS)} 格式"

    # 2. 验证实际 MIME 类型（防止文件伪造）
    # 注意：微信小程序上传的文件可能没有正确的 MIME 类型，
    # 所以我们同时检查扩展名和可选的 content_type
    mime_type, _ = mimetypes.guess_type(image_file.name)

    # 获取文件的实际 content_type（如果存在）
    actual_content_type = getattr(image_file, 'content_type', None)

    # 优先使用实际 content_type，其次使用 guessed mime_type
    # 如果两者都不可用，只依赖扩展名验证
    if actual_content_type:
        if actual_content_type not in AVATAR_ALLOWED_MIME_TYPES:
            return False, f"不支持的图片格式，请上传 {', '.join(AVATAR_ALLOWED_EXTENSIONS)} 格式"
    elif mime_type:
        if mime_type not in AVATAR_ALLOWED_MIME_TYPES:
            return False, f"不支持的图片格式，请上传 {', '.join(AVATAR_ALLOWED_EXTENSIONS)} 格式"
    # 如果两者都没有，至少扩展名已经验证过了，继续后续检查

    # 3. 验证文件大小
    if image_file.size > AVATAR_MAX_SIZE:
        size_mb = AVATAR_MAX_SIZE / (1024 * 1024)
        return False, f"头像大小不能超过 {size_mb:.0f}MB"

    return True, ""


def save_avatar_file(image_file, user_id: int) -> str:
    """
    保存用户头像文件，返回静态资源URL

    支持两种存储方式：
    1. 阿里云 OSS（如果配置了 OSS）
    2. 本地存储（备用）

    Args:
        image_file: Django UploadedFile 对象
        user_id: 用户ID

    Returns:
        str: 头像静态资源URL

    Raises:
        BusinessException: 文件验证失败或保存失败
    """
    # 1. 验证文件
    is_valid, error_message = validate_avatar_file(image_file)
    if not is_valid:
        raise BusinessException(
            code=ErrorCode.FILE_TYPE_NOT_SUPPORTED,
            message=error_message
        )

    # 获取 OSS 存储实例
    oss_storage = get_oss_storage()

    try:
        # 读取文件内容
        file_content = b''
        for chunk in image_file.chunks():
            file_content += chunk

        # 获取文件扩展名
        file_ext = os.path.splitext(image_file.name)[1].lower()
        if not file_ext:
            file_ext = '.jpg'

        # 尝试使用 OSS 上传
        if oss_storage.enabled:
            logger.info("使用 OSS 上传头像: user_id=%s", user_id)
            success, file_url, error_msg = oss_storage.upload_avatar(
                file_content, user_id, file_ext
            )
            if success:
                logger.info("OSS 头像上传成功: user_id=%s, url=%s", user_id, file_url)
                return file_url
            else:
                logger.warning("OSS 上传失败，回退到本地存储: %s", error_msg)

        # OSS 未启用或上传失败，使用本地存储
        logger.info("使用本地存储保存头像: user_id=%s", user_id)
        date_str = timezone.now().strftime('%Y%m%d')
        upload_dir = os.path.join(settings.MEDIA_ROOT, 'avatars', str(user_id))

        # 确保目录存在
        os.makedirs(upload_dir, exist_ok=True)
        logger.info("头像保存目录: %s", upload_dir)

        # 生成唯一文件名（保留原始扩展名）
        file_name = f'avatar_{user_id}_{date_str}_{uuid.uuid4().hex[:8]}{file_ext}'
        file_path = os.path.join(upload_dir, file_name)
        logger.info("头像文件路径: %s", file_path)

        # 保存文件
        with open(file_path, 'wb+') as destination:
            destination.write(file_content)

        logger.info("头像文件写入成功")

        # 返回静态资源URL
        relative_url = os.path.join(settings.MEDIA_URL, 'avatars', str(user_id), file_name)
        relative_url = relative_url.replace('\\', '/')
        file_url = settings.BASE_URL.rstrip('/') + relative_url

        logger.info("头像保存成功: user_id=%s, url=%s", user_id, file_url)
        return file_url

    except IOError as e:
        logger.error("头像文件保存失败: user_id=%s, error=%s", user_id, e)
        raise BusinessException(
            code=ErrorCode.FILE_UPLOAD_FAILED,
            message="头像上传失败，请重试"
        )
    except Exception as e:
        logger.error("头像保存未知错误: user_id=%s, error=%s", user_id, e)
        raise BusinessException(
            code=ErrorCode.FILE_UPLOAD_FAILED,
            message="头像上传失败，请重试"
        )


def save_avatar_base64(image_base64: str, user_id: int, filename: str = 'avatar.jpg') -> str:
    """
    保存 Base64 格式的用户头像文件，返回静态资源URL

    支持两种存储方式：
    1. 阿里云 OSS（如果配置了 OSS）
    2. 本地存储（备用）

    Args:
        image_base64: Base64 编码的图片数据（不含 data:image/xxx;base64, 前缀）
        user_id: 用户ID
        filename: 原始文件名（用于确定文件类型）

    Returns:
        str: 头像静态资源URL

    Raises:
        BusinessException: 文件验证失败或保存失败
    """
    import base64
    from PIL import Image
    from io import BytesIO

    logger.info("="*50)
    logger.info("开始处理 Base64 头像")
    logger.info("user_id: %s, filename: %s", user_id, filename)

    try:
        # 1. 解码 Base64 数据
        # 检查是否包含 data URI 前缀
        if ',' in image_base64:
            # 包含 data URI 前缀，去掉前缀
            image_base64 = image_base64.split(',')[1]

        # 验证 Base64 格式
        try:
            image_data = base64.b64decode(image_base64)
            logger.info("Base64 解码成功，数据长度: %d", len(image_data))
        except Exception as e:
            logger.error("Base64 解码失败: %s", e)
            raise BusinessException(
                code=ErrorCode.FILE_TYPE_NOT_SUPPORTED,
                message="图片数据格式不正确"
            )

        # 2. 验证图片格式
        try:
            image = Image.open(BytesIO(image_data))
            image_format = image.format.lower()
            logger.info("图片格式: %s, 尺寸: %sx%s", image_format, image.width, image.height)

            if image_format not in ['jpeg', 'jpg', 'png', 'gif', 'webp']:
                raise BusinessException(
                    code=ErrorCode.FILE_TYPE_NOT_SUPPORTED,
                    message=f"不支持的图片格式，请上传 JPG/PNG/GIF/WEBP 格式"
                )
        except Exception as e:
            if isinstance(e, BusinessException):
                raise
            logger.error("图片验证失败: %s", e)
            raise BusinessException(
                code=ErrorCode.FILE_TYPE_NOT_SUPPORTED,
                message="图片格式验证失败"
            )

        # 3. 验证文件大小（限制 2MB）
        max_size = 2 * 1024 * 1024  # 2MB
        if len(image_data) > max_size:
            raise BusinessException(
                code=ErrorCode.FILE_SIZE_EXCEEDED,
                message="头像大小不能超过 2MB"
            )

        # 获取 OSS 存储实例
        oss_storage = get_oss_storage()

        # 根据图片实际格式确定扩展名
        ext_map = {
            'jpeg': '.jpg',
            'jpg': '.jpg',
            'png': '.png',
            'gif': '.gif',
            'webp': '.webp'
        }
        file_ext = ext_map.get(image_format, '.jpg')

        # 尝试使用 OSS 上传
        if oss_storage.enabled:
            logger.info("使用 OSS 上传 Base64 头像: user_id=%s", user_id)
            success, file_url, error_msg = oss_storage.upload_avatar(
                image_data, user_id, file_ext
            )
            if success:
                logger.info("OSS Base64 头像上传成功: user_id=%s, url=%s", user_id, file_url)
                return file_url
            else:
                logger.warning("OSS 上传失败，回退到本地存储: %s", error_msg)

        # OSS 未启用或上传失败，使用本地存储
        logger.info("使用本地存储保存 Base64 头像: user_id=%s", user_id)
        date_str = timezone.now().strftime('%Y%m%d')
        upload_dir = os.path.join(settings.MEDIA_ROOT, 'avatars', str(user_id))

        # 确保目录存在
        os.makedirs(upload_dir, exist_ok=True)
        logger.info("头像保存目录: %s", upload_dir)

        # 生成唯一文件名
        file_name = f'avatar_{user_id}_{date_str}_{uuid.uuid4().hex[:8]}{file_ext}'
        file_path = os.path.join(upload_dir, file_name)
        logger.info("头像文件路径: %s", file_path)

        # 保存文件
        with open(file_path, 'wb') as f:
            f.write(image_data)

        logger.info("头像文件写入成功")

        # 返回静态资源URL
        relative_url = os.path.join(settings.MEDIA_URL, 'avatars', str(user_id), file_name)
        relative_url = relative_url.replace('\\', '/')
        file_url = settings.BASE_URL.rstrip('/') + relative_url

        logger.info("头像保存成功: user_id=%s, url=%s", user_id, file_url)
        return file_url

    except BusinessException:
        raise
    except IOError as e:
        logger.error("头像文件保存失败: user_id=%s, error=%s", user_id, e)
        raise BusinessException(
            code=ErrorCode.FILE_UPLOAD_FAILED,
            message="头像上传失败，请重试"
        )
    except Exception as e:
        logger.error("头像保存未知错误: user_id=%s, error=%s", user_id, e)
        raise BusinessException(
            code=ErrorCode.FILE_UPLOAD_FAILED,
            message="头像上传失败，请重试"
        )


def wx_login(js_code: str, nickname: Optional[str] = None,
             avatar: Optional[Any] = None) -> Dict[str, Any]:
    """
    微信登录/自动注册

    业务规则：
    - 用户首次使用微信登录时，系统自动创建新用户账户
    - 新用户默认信用分=80、信用等级=NORMAL
    - 登录成功后返回Bearer Token

    Args:
        js_code: 微信登录凭证code
        nickname: 用户昵称（仅新用户注册时有效）
        avatar: 用户头像URL字符串 或 上传的文件对象（UploadedFile）

    Returns:
        Dict: {
            'token': str, 登录令牌
            'is_new_user': bool, 是否新用户
            'user_id': int, 用户ID
            'credit_score': int, 信用分
            'credit_level': str, 信用等级
        }

    Raises:
        BusinessException: 参数错误或微信接口调用失败
    """
    # 参数校验
    if not js_code or not js_code.strip():
        raise BusinessException(
            code=ErrorCode.PARAM_ERROR,
            message="参数错误：js_code不能为空"
        )

    js_code = js_code.strip()

    # 调用微信接口获取openid
    try:

        # 使用 Session 确保连接复用（Linux 环境下更稳定）
        session = requests.Session()
        # Linux 服务器显式设置证书验证
        session.verify = True

        response = session.get(
            "https://api.weixin.qq.com/sns/jscode2session",
            params={
                'appid': settings.WX_APPID,
                'secret': settings.WX_SECRET,
                'js_code': js_code,
                'grant_type': 'authorization_code'
            },
            timeout=5  # 添加超时限制
        )
        wx_data = response.json()
        
        if 'errcode' in wx_data and wx_data['errcode'] != 0:
            logger.error("微信API错误: %s", wx_data)
            raise BusinessException(
                code=ErrorCode.WX_API_ERROR,
                message=f"微信登录失败：{wx_data.get('errmsg', '未知错误')}"
            )
        
        openid = wx_data.get('openid')

        # 校验 openid 是否获取成功
        if not openid:
            logger.error("微信API返回成功但未获取到openid: %s", wx_data)
            raise BusinessException(
                code=ErrorCode.WX_API_ERROR,
                message="微信登录失败：未获取到用户标识"
            )
    except BusinessException:
        raise
    except requests.RequestException as e:
        logger.error("微信API调用失败: %s", e)
        raise BusinessException(
            code=ErrorCode.WX_API_ERROR,
            message="微信登录失败，请检查网络连接"
        )
    except Exception as e:
        logger.error("微信API调用异常: %s", e)
        raise BusinessException(
            code=ErrorCode.WX_API_ERROR,
            message="微信登录失败，请稍后重试"
        )

    # 处理头像：如果是文件类型，先上传获取URL
    avatar_url = None
    if avatar:
        from django.core.files.uploadedfile import UploadedFile
        if isinstance(avatar, UploadedFile):
            # 文件类型，先不传，登录成功后再更新
            avatar_url = None
        else:
            # 字符串类型，直接使用
            avatar_url = avatar

    # 查找或创建用户
    # 事务边界：保证用户查找/创建/更新的原子性
    # 1. 获取用户记录（行级锁，防止并发注册同一用户）
    # 2. 如果是新用户，创建记录
    # 3. 如果是老用户，更新昵称和头像
    with transaction.atomic():
        user, is_new = User.objects.select_for_update().get_or_create(
            openid=openid,
            defaults={
                'nickname': nickname or f"用户{openid[-8:]}",
                'avatar': avatar_url or "",
                'credit_score': Credit.INITIAL,
                'credit_level': CreditLevel.NORMAL.value,
                'total_rentals': 0,
                'total_returns': 0,
                'consecutive_returns': 0,
                'is_active': True,
            }
        )

        # 如果是文件类型的头像，上传文件并更新
        from django.core.files.uploadedfile import UploadedFile
        if avatar and isinstance(avatar, UploadedFile):
            try:
                avatar_url = save_avatar_file(avatar, user.id)
                user.avatar = avatar_url
                user.save(update_fields=['avatar', 'updated_at'])
                logger.info("新用户头像上传成功: user_id=%s", user.id)
            except BusinessException:
                # 头像上传失败，不阻断登录流程
                logger.warning("新用户头像上传失败: user_id=%s", user.id)
                avatar_url = None

        # 如果用户已存在，更新昵称和头像（可选）
        if not is_new and (nickname or avatar_url):
            update_fields = []
            if nickname:
                user.nickname = nickname
                update_fields.append('nickname')
            if avatar_url:
                user.avatar = avatar_url
                update_fields.append('avatar')
            if update_fields:
                user.save(update_fields=update_fields)

    # 生成登录Token
    token = WeChatMiniProgramAuth.generate_token(user.id, user.openid)

    # TODO: 将Token存储到Redis或数据库，设置过期时间
    # 实际项目中：
    # redis_client.setex(f"token:{token}", 86400, user.id)

    logger.info("用户登录成功: user_id=%s, is_new_user=%s", user.id, is_new)

    # 判断是否需要完善信息（没有昵称或头像）
    needs_info = not user.nickname or not user.avatar or user.nickname.startswith('用户')

    return {
        'token': token,
        'is_new_user': is_new,
        'user_id': user.id,
        'nickname': user.nickname,
        'avatar': user.avatar,
        'credit_score': user.credit_score,
        'credit_level': user.credit_level,
        'needs_info': needs_info,  # 是否需要完善信息
    }


def get_user_profile(user_id: int) -> Dict[str, Any]:
    """
    获取用户基础信息

    Args:
        user_id: 用户ID

    Returns:
        Dict: 用户详细信息

    Raises:
        BusinessException: 用户不存在
    """
    try:
        user = User.objects.get(id=user_id, is_active=True)
    except User.DoesNotExist:
        raise BusinessException(
            code=ErrorCode.USER_NOT_FOUND,  # 改为使用枚举
            message="用户不存在"
        )

    return {
        'user_id': user.id,
        'nickname': user.nickname,
        'avatar': user.avatar,
        'credit_score': user.credit_score,
        'credit_level': user.credit_level,
        'total_rentals': user.total_rentals,
        'total_returns': user.total_returns,
        'consecutive_returns': user.consecutive_returns,
        'is_active': user.is_active,
        'created_at': localtime(user.created_at).strftime(TF.FULL_DATETIME),
    }


def get_user_credit_info(user_id: int) -> Dict[str, Any]:
    """
    获取用户信用分/等级信息

    业务规则：
    - can_borrow = (credit_score >= 60 AND credit_level != 'FROZEN')
    - 信用等级计算：
      - EXCELLENT: credit_score >= 120
      - GOOD: 100 <= credit_score < 120
      - NORMAL: 80 <= credit_score < 100
      - WARNING: 60 <= credit_score < 80
      - FROZEN: credit_score < 60

    Args:
        user_id: 用户ID

    Returns:
        Dict: 信用信息

    Raises:
        BusinessException: 用户不存在
    """
    try:
        user = User.objects.get(id=user_id, is_active=True)
    except User.DoesNotExist:
        raise BusinessException(
            code=ErrorCode.USER_NOT_FOUND,  # 改为使用枚举
            message="用户不存在"
        )

    credit_score = user.credit_score
    credit_level = user.credit_level

    # 计算是否可借伞
    can_borrow = (credit_score >= Credit.BORROW_THRESHOLD and
                  credit_level != CreditLevel.FROZEN.value)  # 改为使用枚举

    # 计算下一等级信息
    next_level_info = _get_next_level_info(credit_score, credit_level)

    # 构建等级规则说明
    level_rules = _build_level_rules()

    return {
        'credit_score': credit_score,
        'credit_level': credit_level,
        'can_borrow': can_borrow,
        'total_rentals': user.total_rentals,
        'total_returns': user.total_returns,
        'next_level': next_level_info,
        'level_rules': level_rules,
    }


def _get_next_level_info(credit_score: int, current_level: str) -> Dict[str, Any]:
    """
    获取下一等级信息

    Args:
        credit_score: 当前信用分
        current_level: 当前信用等级

    Returns:
        Dict: 下一等级信息
    """
    # 使用配置类中的阈值常量
    level_thresholds = {
        'FROZEN': Credit.LEVEL_WARNING_MIN,
        'WARNING': Credit.LEVEL_NORMAL_MIN,
        'NORMAL': Credit.LEVEL_GOOD_MIN,
        'GOOD': Credit.LEVEL_EXCELLENT_MIN,
        'EXCELLENT': None,  # 最高等级
    }

    level_order = ['FROZEN', 'WARNING', 'NORMAL', 'GOOD', 'EXCELLENT']

    try:
        current_index = level_order.index(current_level)
        if current_index >= len(level_order) - 1:
            # 已经是最高等级
            return {'name': None, 'score_needed': 0}

        next_level = level_order[current_index + 1]
        min_score = level_thresholds[next_level]
        score_needed = max(0, min_score - credit_score)

        return {
            'name': next_level,
            'score_needed': score_needed
        }
    except (ValueError, KeyError):
        return {'name': None, 'score_needed': 0}


def _build_level_rules() -> list:
    """
    构建等级规则说明列表

    Returns:
        list: 等级规则列表
    """
    return [
        {
            'level': CreditLevel.EXCELLENT.value,
            'min_score': Credit.LEVEL_EXCELLENT_MIN,
            'max_score': Credit.LEVEL_EXCELLENT_MAX,
            'description': '信用极好',
            'benefits': ['可借2把', '雨伞优先选择']
        },
        {
            'level': CreditLevel.GOOD.value,
            'min_score': Credit.LEVEL_GOOD_MIN,
            'max_score': Credit.LEVEL_GOOD_MAX,
            'description': '信用良好',
            'benefits': ['正常借伞']
        },
        {
            'level': CreditLevel.NORMAL.value,
            'min_score': Credit.LEVEL_NORMAL_MIN,
            'max_score': Credit.LEVEL_NORMAL_MAX,
            'description': '信用一般',
            'benefits': ['正常借伞']
        },
        {
            'level': CreditLevel.WARNING.value,
            'min_score': Credit.LEVEL_WARNING_MIN,
            'max_score': Credit.LEVEL_WARNING_MAX,
            'description': '信用警告',
            'benefits': ['限制借伞次数']
        },
        {
            'level': CreditLevel.FROZEN.value,
            'min_score': Credit.LEVEL_FROZEN_MIN,
            'max_score': Credit.LEVEL_FROZEN_MAX,
            'description': '信用冻结',
            'benefits': ['禁止借伞']
        }
    ]


def update_credit_score(user_id: int, score_change: int) -> int:
    """
    更新用户信用分

    业务规则：
    - 信用分最高150封顶
    - 实时更新信用等级

    Args:
        user_id: 用户ID
        score_change: 分数变化（正数为加分，负数为扣分）

    Returns:
        int: 更新后的信用分
    """
    # 事务边界：保证信用分更新和等级计算的原子性
    # 1. 获取用户记录（行级锁）
    # 2. 计算新分数并应用封顶/底线规则
    # 3. 重新计算信用等级
    # 4. 保存更新
    with transaction.atomic():
        try:
            user = User.objects.select_for_update().get(id=user_id)
        except User.DoesNotExist:
            raise BusinessException(
                code=ErrorCode.USER_NOT_FOUND,  # 改为使用枚举
                message="用户不存在"
            )

        # 计算新分数
        new_score = user.credit_score + score_change

        # 封顶处理
        if new_score > Credit.MAX:  # 改为使用配置类
            new_score = Credit.MAX

        # 底线处理（不限制，可为负数）
        if new_score < 0:
            new_score = 0

        # 更新信用分
        user.credit_score = new_score

        # 重新计算信用等级
        user.credit_level = calculate_credit_level(new_score).value

        user.save(update_fields=['credit_score', 'credit_level', 'updated_at'])

        logger.info(
            "信用分更新: user_id=%s, change=%s, "
            "new_score=%s, new_level=%s",
            user_id, score_change,
            new_score, user.credit_level
        )

        return new_score


def validate_borrow_permission(user_id: int) -> Tuple[bool, str]:
    """
    校验用户借伞权限

    业务规则：
    - 信用分 >= 60 分才能借伞
    - 信用等级为 FROZEN 禁止借伞

    Args:
        user_id: 用户ID

    Returns:
        Tuple[bool, str]: (是否可借, 不可借原因)
    """
    try:
        user = User.objects.get(id=user_id, is_active=True)
    except User.DoesNotExist:
        return False, "用户不存在"

    if user.credit_score < Credit.BORROW_THRESHOLD:  # 改为使用配置类
        return False, f"信用分不足，当前信用分={user.credit_score}，最低借伞信用分为{Credit.BORROW_THRESHOLD}"

    if user.credit_level == CreditLevel.FROZEN.value:  # 改为使用枚举
        return False, "您的信用等级已被冻结，禁止借伞"

    return True, ""


def get_user_by_id(user_id: int) -> User:
    """
    获取用户对象

    Args:
        user_id: 用户ID

    Returns:
        User: 用户对象

    Raises:
        BusinessException: 用户不存在
    """
    try:
        return User.objects.get(id=user_id, is_active=True)
    except User.DoesNotExist:
        raise BusinessException(
            code=ErrorCode.USER_NOT_FOUND,  # 改为使用枚举
            message="用户不存在"
        )



def increment_return_count(user_id: int) -> None:
    """
    增加用户归还次数

    Args:
        user_id: 用户ID
    """
    # 事务边界：保证归还次数和连续归还次数的原子性更新
    with transaction.atomic():
        user = User.objects.select_for_update().get(id=user_id)
        user.total_returns += 1
        user.consecutive_returns += 1
        user.save(update_fields=['total_returns', 'consecutive_returns', 'updated_at'])


def reset_consecutive_returns(user_id: int) -> None:
    """
    重置用户连续归还次数

    Args:
        user_id: 用户ID
    """
    # 事务边界：保证连续归还次数重置的原子性
    with transaction.atomic():
        user = User.objects.select_for_update().get(id=user_id)
        user.consecutive_returns = 0
        user.save(update_fields=['consecutive_returns', 'updated_at'])