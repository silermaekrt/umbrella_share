# 信用分模块 - 视图
# 含 UserCreditView、CreditLogsView
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Q

from .models import CreditLog
from .serializers import CreditLogSerializer
from core.authentication import WeChatMiniProgramAuth
from rest_framework.permissions import IsAuthenticated


class UserCreditView(APIView):
    """用户信用分视图"""

    authentication_classes = [WeChatMiniProgramAuth]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """获取当前用户的信用分和等级"""
        user = request.user

        return Response({
            'code': 200,
            'data': {
                'credit_score': user.credit_score,
                'credit_level': user.credit_level
            }
        })


class CreditLogsView(APIView):
    """信用分变动记录视图"""

    authentication_classes = [WeChatMiniProgramAuth]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """获取信用分变动记录（分页）"""
        page = int(request.query_params.get('page_num', 1))
        page_size = int(request.query_params.get('page_size', 20))
        change_type = request.query_params.get('change_type')

        queryset = CreditLog.objects.filter(user_id=request.user.id)

        if change_type:
            queryset = queryset.filter(change_type=change_type)

        # 分页
        start = (page - 1) * page_size
        end = start + page_size
        logs = queryset[start:end]

        total = queryset.count()

        return Response({
            'code': 200,
            'data': {
                'total': total,
                'page': page,
                'page_size': page_size,
                'logs': CreditLogSerializer(logs, many=True).data
            }
        })

