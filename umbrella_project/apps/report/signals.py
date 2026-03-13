# -*- coding: utf-8 -*-
"""
报修模块 - Django Signals
含 Report 状态变更监听，自动处理加分逻辑
"""
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Report
from .services import CreditService
from core.constants import ReportStatus


@receiver(post_save, sender=Report)
def report_status_changed(sender, instance, created, **kwargs):
    """
    监听 Report 模型保存事件，自动处理加分逻辑

    触发时机：
        - 每次保存 Report 实例后触发（新建或更新）

    处理逻辑：
        1. 忽略新建记录（created=True）
        2. 检查状态是否为"已通过"（APPROVED）
        3. 检查是否已经加分过（防重复）
        4. 调用 CreditService.add_report_reward() 加分
    """
    # 1. 忽略新建记录，只处理更新
    if created:
        return

    # 2. 检查状态是否为"已通过"
    if instance.status != ReportStatus.APPROVED.value:
        return

    # 3. 检查是否已经加分过（防重复）
    _check_and_add_credit_reward(instance)


def _check_and_add_credit_reward(report):
    """
    检查并添加信用分奖励

    Args:
        report: Report 实例
    """
    from apps.credit.models import CreditLog
    from core.constants import CreditChangeType, RelatedType

    # 防重复：检查是否已有该报修单对应的加分记录
    existing_reward = CreditLog.objects.filter(
        related_type=RelatedType.REPORT,
        related_id=report.id,
        change_type=CreditChangeType.REPORT_APPROVED
    ).exists()

    if existing_reward:
        # 已有加分记录，跳过
        return

    # 防重复：检查是否已有审核人（如果已有审核人说明已处理过，不重复加分）
    # 注意：review_report 方法中先设置 reviewer，再调用 add_report_reward
    # 所以如果 reviewer 已设置，说明是 review_report 调用的本次保存，不再重复加分
    if report.reviewer_id:
        # 已有审核人，说明已处理过，跳过
        return

    # 4. 调用服务层加分逻辑
    CreditService.add_report_reward(report.user, report)

