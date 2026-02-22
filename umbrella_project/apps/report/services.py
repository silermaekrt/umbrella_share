# 报修模块 - 业务逻辑服务
# 含 ReportService 报修服务、CreditService 信用分服务
from django.db import transaction
from django.utils import timezone
from django.conf import settings
from rest_framework.exceptions import ValidationError
from core.constants import CreditChangeType, RelatedType, Credit, ReportStatus, UmbrellaStatus


class CreditService:
    """信用分服务"""

    # 报修奖励分数
    REPORT_REWARD_SCORE = 10

    # 信用分上限
    MAX_CREDIT_SCORE = Credit.MAX

    @classmethod
    def add_report_reward(cls, user, report) -> 'CreditLog':
        """
        报修审核通过，发放信用分奖励

        Args:
            user: 用户对象
            report: 报修单对象

        Returns:
            CreditLog: 信用分变动记录
        """
        from apps.credit.models import CreditLog

        with transaction.atomic():
            # 锁定用户行
            user = type(user).objects.select_for_update().get(pk=user.pk)

            before_score = user.credit_score
            # 信用分封顶校验
            after_score = min(cls.MAX_CREDIT_SCORE, before_score + cls.REPORT_REWARD_SCORE)
            actual_change = after_score - before_score

            # 更新用户信用分
            user.credit_score = after_score
            user.save(update_fields=['credit_score', 'updated_at'])

            # 记录信用分变动
            credit_log = CreditLog.objects.create(
                user=user,
                admin=report.reviewer,
                change_type=CreditChangeType.REPORT_APPROVED,
                change_amount=actual_change,
                before_score=before_score,
                after_score=after_score,
                related_type=RelatedType.REPORT,
                related_id=report.id
            )

            return credit_log


class ReportService:
    """报修服务"""

    @staticmethod
    def create_report(user, data) -> 'Report':
        """
        创建报修申请

        Args:
            user: 当前用户
            data: 报修数据

        Returns:
            Report: 报修单对象
        """
        from apps.umbrella.models import Umbrella
        from apps.order.models import Order
        from .models import Report
        from core.constants import OrderStatus

        order = None
        order_id = data.get('order_id')
        if order_id:
            try:
                # 查询订单时放宽条件，只验证订单存在且属于当前用户
                # 不强制要求状态为 RETURNED（可能有数据一致性问题）
                order = Order.objects.filter(
                    id=order_id,
                    user_id=user.id
                ).first()

                # 如果找到订单但状态不是已归还，记录警告日志
                if order and order.status != OrderStatus.RETURNED:
                    import logging
                    logger = logging.getLogger(__name__)
                    logger.warning(
                        f"[ReportService] 订单 {order_id} 状态为 {order.status}，"
                        f"非 RETURNED，但仍允许关联报修"
                    )

            except Exception as e:
                import logging
                logger = logging.getLogger(__name__)
                logger.warning(f"[ReportService] 获取订单失败: {e}")
                order = None

        umbrella = Umbrella.objects.get(code=data['umbrella_code'])

        report = Report.objects.create(
            user_id=user.id,
            order=order,
            umbrella=umbrella,
            damage_type=data['damage_type'],
            description=data['description'],
            images=data.get('images', [])
        )

        return report

    @classmethod
    def review_report(cls, report_id: int, admin_user, approved: bool, remark: str = '') -> 'Report':
        """
        审核报修申请

        Args:
            report_id: 报修单ID
            admin_user: 管理员用户
            approved: 是否通过
            remark: 审核备注

        Returns:
            Report: 报修单对象
        """
        from .models import Report

        report = Report.objects.select_for_update().get(id=report_id)


        if report.status != ReportStatus.PENDING:
            raise ValidationError('该报修单已审核')

        if approved:
            # 审核通过，发放信用分奖励
            report.reviewer = admin_user
            report.reviewer_remark = remark
            CreditService.add_report_reward(report.user, report)

            # 更新雨伞状态为维修中
            report.umbrella.status = UmbrellaStatus.MAINTENANCE
            report.umbrella.save(update_fields=['status', 'updated_at'])

            # 更新报修状态
            report.status = ReportStatus.APPROVED
            report.approved_at = timezone.now()
            report.save()
        else:
            # 审核拒绝
            report.status = ReportStatus.REJECTED
            report.reviewer = admin_user
            report.reviewer_remark = remark
            report.save()

        return report

