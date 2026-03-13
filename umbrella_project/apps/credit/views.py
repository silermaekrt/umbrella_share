# 信用分模块 - 视图
# 含 UserCreditView、CreditLogsView
from rest_framework.views import APIView
from .models import CreditLog
from .serializers import CreditLogSerializer
from core.authentication import WeChatMiniProgramAuth
from core.exceptions import BusinessException
from core.constants import ErrorCode, Pg
from core.responses import success_response
from rest_framework.permissions import IsAuthenticated


class UserCreditView(APIView):
    """用户信用分视图"""

    authentication_classes = [WeChatMiniProgramAuth]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """获取当前用户的信用分和等级"""
        from apps.user.models import User

        try:
            user = User.objects.get(id=request.user.id)
        except User.DoesNotExist:
            from core.exceptions import BusinessException
            from core.constants import ErrorCode
            raise BusinessException(
                code=ErrorCode.USER_NOT_FOUND,
                message="用户不存在"
            )

        return success_response(data={
            'credit_score': user.credit_score,
            'credit_level': user.credit_level
        })


class CreditLogsView(APIView):
    """信用分变动记录视图"""

    authentication_classes = [WeChatMiniProgramAuth]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """获取信用分变动记录（分页）"""
        # query_params 可能来自小程序/前端拼接，存在 ''/'null'/非法字符 等情况
        # 这里做兜底，避免 int(...) 直接抛 ValueError 导致 500
        raw_page = request.query_params.get('page_num', 1)
        raw_page_size = request.query_params.get('page_size', 20)
        try:
            page = 1 if raw_page in (None, "") else int(raw_page)
            page_size = 20 if raw_page_size in (None, "") else int(raw_page_size)
        except (ValueError, TypeError) as exc:
            raise BusinessException(code=ErrorCode.PARAM_ERROR, message="参数错误：分页参数格式不正确") from exc

        page = max(1, page)
        page_size = max(1, min(page_size, Pg.MAX_PAGE_SIZE))
        change_type = request.query_params.get('change_type')

        queryset = CreditLog.objects.filter(user_id=request.user.id)

        if change_type:
            queryset = queryset.filter(change_type=change_type)

        # 预先获取所有需要的数据，避免 N+1 查询
        # 1. 获取当前页的所有日志
        start = (page - 1) * page_size
        end = start + page_size
        logs = list(queryset[start:end])

        # 2. 收集所有 related_id
        order_ids = [log.related_id for log in logs if log.related_type == 'ORDER' and log.related_id]
        report_ids = [log.related_id for log in logs if log.related_type == 'REPORT' and log.related_id]

        # 3. 批量查询订单和报修单
        orders_map = {}
        reports_map = {}
        if order_ids:
            from apps.order.models import Order
            orders = Order.objects.filter(id__in=order_ids).only('id', 'order_no')
            orders_map = {o.id: o.order_no for o in orders}
        if report_ids:
            from apps.report.models import Report
            reports = Report.objects.filter(id__in=report_ids).only('id', 'report_no')
            reports_map = {r.id: r.report_no for r in reports}

        # 4. 将查询结果注入日志对象（通过上下文传递给序列化器）
        context = {
            'orders_map': orders_map,
            'reports_map': reports_map,
        }

        total = queryset.count()

        return success_response(data={
            'total': total,
            'page': page,
            'page_size': page_size,
            'logs': CreditLogSerializer(logs, many=True, context=context).data
        })

