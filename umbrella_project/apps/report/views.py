# 报修模块 - 视图
# 含 ReportViewSet、UploadReportImageView
import os
import uuid
import mimetypes
import logging
from datetime import datetime

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from django.utils import timezone

from .models import Report
from .serializers import ReportSerializer, ReportCreateSerializer
from .services import ReportService
from core.authentication import WeChatMiniProgramAuth
from rest_framework.permissions import IsAuthenticated

# 获取日志器
logger = logging.getLogger(__name__)


def validate_image_file(image_file):
    """
    验证上传的图片文件

    Args:
        image_file: Django UploadedFile 对象

    Returns:
        tuple: (is_valid, error_message)

    Raises:
        ValidationError: 验证失败时抛出
    """
    # 允许的文件扩展名
    allowed_extensions = ['jpg', 'jpeg', 'png']

    # 允许的 MIME 类型
    allowed_mime_types = ['image/jpeg', 'image/png']

    # 1. 验证扩展名
    file_ext = os.path.splitext(image_file.name)[1].lower().strip('.')
    if file_ext not in allowed_extensions:
        return (False, '不支持的图片格式，请上传 jpg 或 png 格式')

    # 2. 验证实际 MIME 类型（防止文件伪造）
    mime_type, _ = mimetypes.guess_type(image_file.name)
    if mime_type not in allowed_mime_types:
        return (False, '不支持的图片格式，请上传 jpg 或 png 格式')

    # 3. 验证文件大小（最大 5MB）
    max_size = 5 * 1024 * 1024  # 5MB
    if image_file.size > max_size:
        return (False, '图片大小不能超过 5MB')

    return (True, None)


class ReportViewSet(viewsets.ModelViewSet):
    """报修视图集"""

    authentication_classes = [WeChatMiniProgramAuth]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """获取报修列表（当前用户的报修）"""
        return Report.objects.filter(user=self.request.user)

    def get_serializer_class(self):
        """根据动作返回序列化器"""
        if self.action == 'create':
            return ReportCreateSerializer
        return ReportSerializer

    def create(self, request, *args, **kwargs):
        """创建报修申请"""
        logger.info(f"[Report] 提交数据: {request.data}")

        serializer = self.get_serializer(data=request.data)

        # 打印验证错误
        if not serializer.is_valid():
            logger.error(f"[Report] 验证错误: {serializer.errors}")
            return Response({
                'code': 9001,
                'msg': f'数据验证失败: {serializer.errors}'
            }, status=status.HTTP_400_BAD_REQUEST)

        logger.info(f"[Report] 验证通过，数据: {serializer.validated_data}")

        report = ReportService.create_report(request.user, serializer.validated_data)

        logger.info(
            f"[Report] 创建成功: report_id={report.id}, "
            f"order_id={'NULL' if report.order_id is None else report.order_id}, "
            f"umbrella_id={report.umbrella_id}"
        )

        return Response({
            'code': 200,
            'msg': '提交成功',
            'data': {
                'report_id': report.id,
                'report_no': report.report_no,
                'status': report.status,
                'created_at': timezone.localtime(report.created_at).strftime('%Y-%m-%d %H:%M:%S'),
                'tip': '报修审核通过后，将获得 +10 信用分奖励'
            }
        }, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['get'])
    def orders(self, request):
        """获取可关联的已归还订单列表"""
        from apps.order.models import Order
        from core.constants import OrderStatus

        orders = Order.objects.filter(
            user_id=request.user.id,
            status=OrderStatus.RETURNED.value
        ).select_related('umbrella', 'station_return').order_by('-ended_at')

        data = [{
            'order_id': o.id,
            'order_no': o.order_no,
            'umbrella_code': o.umbrella.code if o.umbrella else None,
            'umbrella_id': o.umbrella.id if o.umbrella else None,  # 关联雨伞ID
            'ended_at': timezone.localtime(o.ended_at).strftime('%Y-%m-%d %H:%M:%S'),
            'station_return_id': o.station_return.id if o.station_return else None,  # 还伞站点ID
            'station_return_name': o.station_return.name if o.station_return else None,
            'rent_duration': str(o.ended_at - o.started_at) if o.ended_at and o.started_at else None  # 租用时长
        } for o in orders]

        return Response({'code': 200, 'data': data})


class UploadReportImageView(APIView):
    """上传报修图片"""

    authentication_classes = [WeChatMiniProgramAuth]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        """处理图片上传"""
        if 'image' not in request.FILES:
            return Response({
                'code': 9001,
                'msg': '请选择要上传的图片'
            }, status=status.HTTP_400_BAD_REQUEST)

        image_file = request.FILES['image']

        # 使用统一验证函数验证图片
        is_valid, error_message = validate_image_file(image_file)
        if not is_valid:
            return Response({
                'code': 9001,
                'msg': error_message
            }, status=status.HTTP_400_BAD_REQUEST)

        # 生成文件路径
        date_str = datetime.now().strftime('%Y/%m')
        from django.conf import settings
        upload_dir = os.path.join(settings.MEDIA_ROOT, 'reports', date_str)
        os.makedirs(upload_dir, exist_ok=True)

        # 生成唯一文件名（修复：安全处理文件名，防止路径遍历攻击）
        file_ext = os.path.splitext(image_file.name)[1].lower()
        # 修复：仅允许白名单中的扩展名
        allowed_extensions = ['.jpg', '.jpeg', '.png']
        if file_ext not in allowed_extensions:
            return Response({
                'code': 9001,
                'msg': '不支持的图片格式'
            }, status=status.HTTP_400_BAD_REQUEST)

        # 修复：使用安全的文件名，不使用原始文件名
        secure_file_name = f'{uuid.uuid4().hex[:16]}{file_ext}'
        file_path = os.path.join(upload_dir, secure_file_name)

        # 保存文件
        with open(file_path, 'wb+') as destination:
            for chunk in image_file.chunks():
                destination.write(chunk)

        # 返回文件 URL（拼接完整 URL 以便序列化器 URLField 验证）
        relative_url = os.path.join(settings.MEDIA_URL, 'reports', date_str, secure_file_name)
        relative_url = relative_url.replace('\\', '/')
        file_url = request.build_absolute_uri(relative_url)

        return Response({
            'code': 200,
            'data': {
                'url': file_url
            }
        })

