# 信用分模块 - 序列化器
# 含 CreditLog 序列化器
from rest_framework import serializers
from .models import CreditLog


class CreditLogSerializer(serializers.ModelSerializer):
    """信用分变动记录序列化器"""

    change_type_display = serializers.CharField(source='get_change_type_display', read_only=True)
    related_type_display = serializers.CharField(source='get_related_type_display', read_only=True)
    # 关联业务单号
    order_no = serializers.SerializerMethodField()
    report_no = serializers.SerializerMethodField()

    class Meta:
        model = CreditLog
        fields = [
            'id',
            'change_type',
            'change_type_display',
            'change_amount',
            'before_score',
            'after_score',
            'related_type',
            'related_type_display',
            'related_id',
            'order_no',
            'report_no',
            'created_at'
        ]
        read_only_fields = fields

    def get_order_no(self, obj):
        """获取关联订单号"""
        if obj.related_type == 'ORDER' and obj.related_id:
            try:
                from apps.order.models import Order
                return Order.objects.get(id=obj.related_id).order_no
            except Order.DoesNotExist:
                return None
        return None

    def get_report_no(self, obj):
        """获取关联报修单号"""
        if obj.related_type == 'REPORT' and obj.related_id:
            try:
                from apps.report.models import Report
                return Report.objects.get(id=obj.related_id).report_no
            except Report.DoesNotExist:
                return None
        return None

