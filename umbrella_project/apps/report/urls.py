# -*- coding: utf-8 -*-
"""
报修模块 - URL 路由配置
接口路径、请求方式1:1对齐接口文档
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import ReportViewSet, UploadReportImageView

# 使用路由器注册 ViewSet
router = DefaultRouter()
router.register(r'reports', ReportViewSet, basename='report')

urlpatterns = [
    # 路由器自动生成的路由（CRUD）
    path('', include(router.urls)),
    # 上传报修图片
    path('reports/images/upload/', UploadReportImageView.as_view(), name='upload-report-image'),
]

