# -*- coding: utf-8 -*-
"""
阿里云 OSS 文件存储工具
用于替代本地存储，处理头像和报修图片上传
"""


import uuid
import logging
from typing import Tuple
from datetime import datetime

try:
    import oss2
    OSS2_AVAILABLE = True
except ImportError:
    oss2 = None
    OSS2_AVAILABLE = False

from django.conf import settings

logger = logging.getLogger(__name__)


class OSSStorage:
    """
    阿里云 OSS 存储工具类
    """

    def __init__(self):
        """初始化 OSS 客户端"""
        # 从设置中读取 OSS 配置
        self.bucket_name = getattr(settings, 'OSS_BUCKET_NAME', '')
        self.endpoint = getattr(settings, 'OSS_ENDPOINT', '')  # 如: oss-cn-hangzhou.aliyuncs.com
        self.access_key_id = getattr(settings, 'OSS_ACCESS_KEY_ID', '')
        self.access_key_secret = getattr(settings, 'OSS_ACCESS_KEY_SECRET', '')
        self.custom_domain = getattr(settings, 'OSS_CUSTOM_DOMAIN', '')  # 自定义域名（可选）

        # 如果没有配置 OSS，返回 None 表示使用本地存储
        # 同时检查 oss2 是否已安装
        if not all([self.bucket_name, self.endpoint, self.access_key_id, self.access_key_secret]) or not OSS2_AVAILABLE:
            if not OSS2_AVAILABLE:
                logger.warning("oss2 模块未安装，将使用本地存储")
            else:
                logger.warning("OSS 配置不完整，将使用本地存储")
            self.enabled = False
            self.bucket = None
            return

        self.enabled = True

        # 创建 OSS 认证对象
        auth = oss2.Auth(self.access_key_id, self.access_key_secret)

        # 创建 Bucket 对象
        self.bucket = oss2.Bucket(auth, self.endpoint, self.bucket_name)

        logger.info("OSS 存储初始化成功: bucket=%s, endpoint=%s", self.bucket_name, self.endpoint)

    def _get_file_url(self, object_key: str) -> str:
        """
        获取文件的访问 URL

        Args:
            object_key: OSS 中的文件路径

        Returns:
            str: 文件的完整访问 URL
        """
        if self.custom_domain:
            # 使用自定义域名
            return f"https://{self.custom_domain}/{object_key}"
        else:
            # 使用 OSS 默认域名
            return f"https://{self.bucket_name}.{self.endpoint}/{object_key}"

    def upload_file(self, file_content: bytes, object_key: str,
                   content_type: str = 'image/jpeg') -> Tuple[bool, str, str]:
        """
        上传文件到 OSS

        Args:
            file_content: 文件二进制内容
            object_key: OSS 中的存储路径（如 avatars/1/avatar.jpg）
            content_type: 文件的 MIME 类型

        Returns:
            Tuple[bool, str, str]: (是否成功, 文件URL, 错误信息)
        """
        if not self.enabled:
            return False, "", "OSS 未启用"

        try:
            # 设置文件类型
            headers = {'Content-Type': content_type}

            # 上传文件
            result = self.bucket.put_object(object_key, file_content, headers)

            if result.status == 200:
                file_url = self._get_file_url(object_key)
                logger.info("OSS 文件上传成功: %s", file_url)
                return True, file_url, ""
            else:
                error_msg = f"OSS 上传失败，状态码: {result.status}"
                logger.error(error_msg)
                return False, "", error_msg

        except Exception as e:
            logger.error("OSS 上传未知错误: %s", e)
            return False, "", str(e)

    def delete_file(self, object_key: str) -> Tuple[bool, str]:
        """
        删除 OSS 中的文件

        Args:
            object_key: OSS 中的存储路径

        Returns:
            Tuple[bool, str]: (是否成功, 错误信息)
        """
        if not self.enabled:
            return False, "OSS 未启用"

        try:
            result = self.bucket.delete_object(object_key)
            if result.status == 204 or result.status == 200:
                logger.info("OSS 文件删除成功: %s", object_key)
                return True, ""
            else:
                error_msg = f"OSS 删除失败，状态码: {result.status}"
                logger.error(error_msg)
                return False, error_msg

        except Exception as e:
            logger.error("OSS 删除未知错误: %s", e)
            return False, str(e)

    def upload_avatar(self, file_content: bytes, user_id: int, file_ext: str) -> Tuple[bool, str, str]:
        """
        上传用户头像

        Args:
            file_content: 头像文件二进制内容
            user_id: 用户 ID
            file_ext: 文件扩展名（如 .jpg, .png）

        Returns:
            Tuple[bool, str, str]: (是否成功, 文件URL, 错误信息)
        """
        # 生成唯一的文件名
        date_str = datetime.now().strftime('%Y%m%d')
        file_name = f'avatar_{user_id}_{date_str}_{uuid.uuid4().hex[:8]}{file_ext}'

        # OSS 存储路径
        object_key = f'avatars/{user_id}/{file_name}'

        # 根据扩展名确定 content_type
        content_type_map = {
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.png': 'image/png',
            '.gif': 'image/gif',
            '.webp': 'image/webp',
        }
        content_type = content_type_map.get(file_ext.lower(), 'image/jpeg')

        return self.upload_file(file_content, object_key, content_type)

    def upload_report_image(self, file_content: bytes, file_ext: str) -> Tuple[bool, str, str]:
        """
        上传报修图片

        Args:
            file_content: 图片文件二进制内容
            file_ext: 文件扩展名（如 .jpg, .png）

        Returns:
            Tuple[bool, str, str]: (是否成功, 文件URL, 错误信息)
        """
        # 生成唯一的文件名
        date_str = datetime.now().strftime('%Y/%m')
        file_name = f'{uuid.uuid4().hex[:16]}{file_ext}'

        # OSS 存储路径
        object_key = f'reports/{date_str}/{file_name}'

        # 根据扩展名确定 content_type
        content_type_map = {
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.png': 'image/png',
        }
        content_type = content_type_map.get(file_ext.lower(), 'image/jpeg')

        return self.upload_file(file_content, object_key, content_type)


# 创建全局 OSS 存储实例
oss_storage = OSSStorage()


def get_oss_storage() -> OSSStorage:
    """获取 OSS 存储实例"""
    return oss_storage
