# 报修模块 - 序列化器
# 含 Report、CreditLog 序列化器
from rest_framework import serializers
from apps.credit.models import CreditLog
from .models import Report


class ReportCreateSerializer(serializers.Serializer):
    """创建报修序列化器"""

    order_id = serializers.IntegerField(required=False, allow_null=True)
    umbrella_code = serializers.CharField(required=True, max_length=50)
    damage_type = serializers.ChoiceField(
        choices=Report.DAMAGE_TYPE_CHOICES,
        required=True
    )
    description = serializers.CharField(required=True, max_length=500)
    images = serializers.ListField(
        child=serializers.URLField(),
        required=False,
        default=list,
        max_length=3
    )


class ReportSerializer(serializers.ModelSerializer):
    """报修详情序列化器"""

    damage_type_display = serializers.CharField(source='get_damage_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    umbrella_code = serializers.CharField(source='umbrella.code', read_only=True)

    class Meta:
        model = Report
        fields = [
            'id',
            'report_no',
            'order_id',
            'umbrella_code',
            'damage_type',
            'damage_type_display',
            'description',
            'images',
            'status',
            'status_display',
            'reviewer_remark',
            'approved_at',
            'created_at',
            'updated_at'
        ]
        read_only_fields = [
            'id',
            'report_no',
            'status',
            'created_at',
            'updated_at'
        ]

