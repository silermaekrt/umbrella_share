# -*- coding: utf-8 -*-
"""
用户模块业务服务层
微信登录/自动注册、信用分查询/计算
"""

import logging
from typing import Optional, Tuple, Dict, Any
from core.authentication import WeChatMiniProgramAuth  # 添加这一行
from django.db import transaction
from django.utils import timezone
from django.utils.timezone import localtime

from core.exceptions import BusinessException
from core.constants import (
    ErrorCode,    # 改为导入 ErrorCode 类
    Credit,       # 改为导入 Credit 配置类
    CreditLevel,  # 改为导入 CreditLevel 枚举
    TF,
)
from core.utils import calculate_credit_level

from apps.user.models import User


logger = logging.getLogger(__name__)


def wx_login(js_code: str, nickname: Optional[str] = None,
             avatar: Optional[str] = None) -> Dict[str, Any]:
    """
    微信登录/自动注册

    业务规则：
    - 用户首次使用微信登录时，系统自动创建新用户账户
    - 新用户默认信用分=80、信用等级=NORMAL
    - 登录成功后返回Bearer Token

    Args:
        js_code: 微信登录凭证code
        nickname: 用户昵称（仅新用户注册时有效）
        avatar: 用户头像URL（仅新用户注册时有效）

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
        import requests
        from django.conf import settings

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
            logger.error(f"微信API错误: {wx_data}")
            raise BusinessException(
                code=ErrorCode.WX_API_ERROR,
                message=f"微信登录失败：{wx_data.get('errmsg', '未知错误')}"
            )
        
        openid = wx_data.get('openid')
        
    except BusinessException:
        raise
    except requests.RequestException as e:
        logger.error(f"微信API调用失败: {e}")
        raise BusinessException(
            code=ErrorCode.WX_API_ERROR,
            message="微信登录失败，请检查网络连接"
        )
    except Exception as e:
        logger.error(f"微信API调用异常: {e}")
        raise BusinessException(
            code=ErrorCode.WX_API_ERROR,
            message="微信登录失败，请稍后重试"
        )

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
                'avatar': avatar or "",
                'credit_score': Credit.INITIAL,  # 改为使用配置类
                'credit_level': CreditLevel.NORMAL.value,  # 改为使用枚举
                'total_rentals': 0,
                'total_returns': 0,
                'consecutive_returns': 0,
                'is_active': True,
            }
        )

        # 如果用户已存在，更新昵称和头像（可选）
        if not is_new and (nickname or avatar):
            update_fields = []
            if nickname:
                user.nickname = nickname
                update_fields.append('nickname')
            if avatar:
                user.avatar = avatar
                update_fields.append('avatar')
            if update_fields:
                user.save(update_fields=update_fields)

    # 生成登录Token
    token = WeChatMiniProgramAuth.generate_token(user.id, user.openid)

    # TODO: 将Token存储到Redis或数据库，设置过期时间
    # 实际项目中：
    # redis_client.setex(f"token:{token}", 86400, user.id)

    logger.info(f"用户登录成功: user_id={user.id}, is_new_user={is_new}")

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
        user.credit_level = calculate_credit_level(new_score)

        user.save(update_fields=['credit_score', 'credit_level', 'updated_at'])

        logger.info(
            f"信用分更新: user_id={user_id}, change={score_change}, "
            f"new_score={new_score}, new_level={user.credit_level}"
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


def increment_rental_count(user_id: int) -> None:
    """
    增加用户借伞次数

    Args:
        user_id: 用户ID
    """
    # 事务边界：保证借伞次数原子性更新
    with transaction.atomic():
        user = User.objects.select_for_update().get(id=user_id)
        user.total_rentals += 1
        user.save(update_fields=['total_rentals', 'updated_at'])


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