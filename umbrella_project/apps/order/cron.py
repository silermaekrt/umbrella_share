# 订单模块 - 定时任务
# 自动关闭超期未还订单

from django_cron import CronJobBase, Schedule
from django.db import transaction
from django.utils import timezone
from datetime import timedelta
import logging

from apps.order.models import Order
from apps.umbrella.models import Umbrella
from apps.user.models import User
from apps.credit.models import CreditLog

from core.constants import (
    OrderStatus as OC,
    UmbrellaStatus as UC,
    Credit as CreditConfig,
    Order as OrderConfig,
    CreditChangeType,
    RelatedType,
)
from core.utils import calculate_credit_level

logger = logging.getLogger(__name__)


class AutoCloseExpiredOrdersCron(CronJobBase):
    """
    定时任务：自动关闭超期未还的订单

    触发频率：每1小时执行1次
    处理逻辑：
    1. 扫描超7天未还的订单（status='RENTING' AND started_at < NOW() - 7天）
    2. 对每个订单执行：
       - 关闭订单：status='RETURNED', is_overdue=True, credit_deducted=True
       - 标记雨伞丢失：status='LOST'
       - 扣除信用分：-50分
       - 冻结用户账号：credit_level='FROZEN'
    """

    # 每1小时运行一次
    schedule = Schedule(run_every_mins=60)
    code = 'apps.order.AutoCloseExpiredOrdersCron'

    def do(self):
        logger.info("=" * 50)
        logger.info("开始执行自动关闭超期订单任务")
        logger.info("=" * 50)

        # 计算7天前的时间
        seven_days_ago = timezone.now() - timedelta(days=OrderConfig.FORCE_CLOSE_DAYS)

        # 查找超7天未还的订单
        expired_orders = Order.objects.filter(
            status=OC.RENTING.value,
            started_at__lt=seven_days_ago,
            credit_deducted=False  # 只处理未扣除信用分的订单
        ).select_related('user', 'umbrella')

        if not expired_orders.exists():
            logger.info("没有发现超期未还的订单，任务结束")
            return "没有超期订单需要处理"  # 返回消息字符串给 django-cron 记录日志

        logger.info(f"发现 {expired_orders.count()} 个超期未还订单，开始处理...")

        processed_count = 0
        failed_count = 0

        for order in expired_orders:
            try:
                # 使用事务包裹单个订单的处理
                with transaction.atomic():
                    # 获取关联对象
                    user = order.user
                    umbrella = order.umbrella

                    # 记录处理前的信用分
                    credit_before = user.credit_score

                    # 1. 关闭订单
                    order.status = OC.RETURNED.value
                    order.is_overdue = True
                    order.ended_at = timezone.now()
                    order.overdue_hours = (timezone.now() - order.started_at).total_seconds() / 3600
                    order.credit_deducted = True
                    order.save(update_fields=[
                        'status', 'is_overdue', 'ended_at', 'overdue_hours',
                        'credit_deducted', 'updated_at'
                    ])

                    # 2. 标记雨伞为丢失
                    umbrella.status = UC.LOST.value
                    umbrella.save(update_fields=['status', 'updated_at'])

                    # 3. 扣除信用分（-50分）
                    new_score = max(0, user.credit_score - CreditConfig.DEDUCT_NOT_RETURN)
                    user.credit_score = new_score

                    # 4. 更新信用等级
                    user.credit_level = calculate_credit_level(new_score).value
                    user.save(update_fields=['credit_score', 'credit_level', 'updated_at'])

                    # 5. 记录信用分变动日志
                    CreditLog.objects.create(
                        user=user,
                        admin=None,
                        change_type=CreditChangeType.AUTO_CLOSE_7D.value,
                        change_amount=-CreditConfig.DEDUCT_NOT_RETURN,
                        before_score=credit_before,
                        after_score=new_score,
                        related_type=RelatedType.ORDER.value,
                        related_id=order.id
                    )

                logger.info(
                    f"订单 {order.order_no} 已自动关闭 | "
                    f"用户 {user.id} 信用分: {credit_before} -> {new_score} | "
                    f"雨伞 {umbrella.code} 已标记为丢失"
                )

                processed_count += 1

            except Exception as e:
                failed_count += 1
                logger.error(f"处理订单 {order.order_no} 失败: {str(e)}", exc_info=True)
                continue

        logger.info("=" * 50)
        logger.info(f"自动关闭超期订单任务完成 | 处理: {processed_count} 个 | 失败: {failed_count} 个")
        logger.info("=" * 50)

        # 返回消息字符串给 django-cron 记录日志
        return f"处理完成: {processed_count} 个订单，失败: {failed_count} 个"
