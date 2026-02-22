"""
URL configuration for umbrella project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.staticfiles.views import serve
import os

from apps.order.urls import admin_urlpatterns
from apps.user.admin import demo_data_site

# Demo Data Admin URLs
demo_data_urlpatterns = [
    path('demo/', demo_data_site.urls),
]

urlpatterns = [
    # Admin
    path("admin/", admin.site.urls),
    
    # Demo Data Admin
    path("admin/", include(demo_data_urlpatterns)),
    
    # API v1 routes - 按模块顺序集成
    # user → station → umbrella → common → borrow → return_ → order → credit → report
    path("api/v1/", include("apps.user.urls")),
    path("api/v1/", include("apps.station.urls")),
    path("api/v1/", include("apps.umbrella.urls")),
    path("api/v1/", include("apps.common.urls")),
    path("api/v1/", include("apps.borrow.urls")),
    path("api/v1/", include("apps.return_.urls")),
    # 订单模块需要独立前缀
    path("api/v1/", include("apps.order.urls")),
    # 信用分模块
    path("api/v1/", include("apps.credit.urls")),
    # 报修模块
    path("api/v1/", include("apps.report.urls")),
] + admin_urlpatterns

# 开发环境：提供前端静态文件
if settings.DEBUG:
    # 媒体文件
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    
    # 前端静态文件 (uni-app static 文件夹)
    FRONTEND_STATIC = os.path.join(settings.BASE_DIR.parent, 'umbrella_front', 'static')
    urlpatterns += [
        path('static/<path:path>', serve, {'document_root': FRONTEND_STATIC}),
    ]
