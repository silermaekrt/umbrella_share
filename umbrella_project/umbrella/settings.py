"""
Django settings for umbrella project.
"""

from pathlib import Path
from dotenv import load_dotenv
import os

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# 默认主键类型
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# 加载环境变量
load_dotenv(BASE_DIR / '.env')

# Quick-start development settings - 从环境变量读取
SECRET_KEY = os.getenv('DJANGO_SECRET_KEY', 'django-insecure-br%fr7^pdlf31+h^c0@ap8@=f=xa6ufejn0rgw@r^^_nd0!vr$')
DEBUG = os.getenv('DEBUG', 'True').lower() in ('true', '1', 'yes')

# ALLOWED_HOSTS 从 .env 读取，格式：192.168.0.101,0.0.0.0（逗号分隔的字符串）
allowed_hosts_env = os.getenv('ALLOWED_HOSTS', '192.168.1.165,0.0.0.0,localhost,127.0.0.1')
ALLOWED_HOSTS = [host.strip() for host in allowed_hosts_env.split(',')]

# 文件上传大小限制 (10MB)
DATA_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024
FILE_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024

# JWT 配置
JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', SECRET_KEY)

# Application definition
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    # 跨域
    "corsheaders",

    # REST Framework
    "rest_framework",
    "drf_yasg",
    "django_filters",
    'django_extensions',
    "django_cron",  # 定时任务

    # 业务应用
    "apps.user",
    "apps.station",
    "apps.borrow",
    "apps.return_",
    "apps.order",
    "apps.umbrella",
    "apps.common",
    "apps.credit",
    "apps.report",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",  # 跨域中间件（放在最前面）
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "umbrella.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "umbrella.wsgi.application"

# Database（从 .env 读取 MySQL 配置）
# 默认使用 SQLite 进行本地测试，如需使用 MySQL 将下方配置取消注释
DATABASES = {
    "default": {
        "ENGINE": os.getenv('DB_ENGINE', 'django.db.backends.mysql'),
        "NAME": os.getenv('DB_NAME', 'umbrella_v5'),
        "USER": os.getenv('DB_USER', 'root'),
        "PASSWORD": os.getenv('DB_PASSWORD', 'your_mysql_password'),
        "HOST": os.getenv('DB_HOST', '127.0.0.1'),  # 使用 IP 地址而非 localhost（Linux 兼容）
        "PORT": os.getenv('DB_PORT', '3306'),
        "OPTIONS": {
            "charset": os.getenv('DB_CHARSET', 'utf8mb4'),
        },
        "CONN_MAX_AGE": int(os.getenv('DB_CONN_MAX_AGE', '60')),
    },
    # 测试数据库（使用单独的测试数据库，避免污染开发数据）
    "test": {
        "ENGINE": os.getenv('TEST_DB_ENGINE', 'django.db.backends.mysql'),
        "NAME": os.getenv('TEST_DB_NAME', 'umbrella_test'),
        "USER": os.getenv('TEST_DB_USER', 'root'),
        "PASSWORD": os.getenv('TEST_DB_PASSWORD', os.getenv('DB_PASSWORD', 'your_mysql_password')),
        "HOST": os.getenv('TEST_DB_HOST', os.getenv('DB_HOST', '127.0.0.1')),
        "PORT": os.getenv('TEST_DB_PORT', os.getenv('DB_PORT', '3306')),
        "OPTIONS": {
            "charset": os.getenv('DB_CHARSET', 'utf8mb4'),
        },
    }
}

# # 备用 SQLite 配置（本地测试用）
# DATABASES = {
#     "default": {
#         "ENGINE": "django.db.backends.sqlite3",
#         "NAME": BASE_DIR / 'db.sqlite3',
#     }
# }

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# Internationalization（使用中国时区）
LANGUAGE_CODE = "zh-hans"
TIME_ZONE = "Asia/Shanghai"
USE_I18N = True
USE_TZ = True

# CSRF 安全配置 (新增，用于支持 HTTPS 域名，从环境变量读取)
_cors_origins = os.getenv('CSRF_TRUSTED_ORIGINS', '').split(',')
_cors_origins = [o.strip() for o in _cors_origins if o.strip()]
CSRF_TRUSTED_ORIGINS = _cors_origins if _cors_origins else [
    'https://umbrella-share.com',
    'https://www.umbrella-share.com',
]

# Static files
STATIC_URL = "static/"

# Media files（上传文件）
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / 'media'

# 基础URL（用于拼接静态资源完整地址）
BASE_URL = os.getenv('BASE_URL', 'http://192.168.1.165:8000')

# 微信小程序配置（从 .env 读取）
WX_APPID = os.getenv('WX_APPID', '你的小程序APPID')
WX_SECRET = os.getenv('WX_SECRET', '你的小程序SECRET')
WX_LOGIN_URL = os.getenv('WX_LOGIN_URL', 'https://api.weixin.qq.com/sns/jscode2session')

# REST Framework 配置
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'apps.common.auth.JWTAuthentication',  # JWT认证
        'rest_framework.authentication.SessionAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_FILTER_BACKENDS': [
        'django_filters.rest_framework.DjangoFilterBackend',
        'rest_framework.filters.SearchFilter',
        'rest_framework.filters.OrderingFilter',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': int(os.getenv('DEFAULT_PAGE_SIZE', '10')),
    'EXCEPTION_HANDLER': 'core.exceptions.custom_exception_handler',
}

# CORS 配置（允许小程序跨域，从环境变量读取）
_cors_hosts = os.getenv('CORS_ALLOWED_ORIGINS', '').split(',')
_cors_hosts = [h.strip() for h in _cors_hosts if h.strip()]
CORS_ALLOWED_ORIGINS = _cors_hosts if _cors_hosts else [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://192.168.0.101:8000",
    "http://192.168.0.102:8000",
    "https://umbrella-share.com",
    "https://www.umbrella-share.com",
    "https://servicewechat.com",  # 微信小程序真机调试
    "http://192.168.1.165:8000"
]

# 允许所有来源（开发环境）
CORS_ALLOW_ALL_ORIGINS = True

# 允许携带凭证（token等）
CORS_ALLOW_CREDENTIALS = True

# 允许所有请求头（文件上传需要）
CORS_ALLOW_HEADERS = '*'

# 日志配置
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
        'simple': {
            'format': '{levelname} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'INFO',
    },
    'loggers': {
        'django': {
            'handlers': ['console'],
            'level': 'INFO',
            'propagate': False,
        },
        'apps': {
            'handlers': ['console'],
            'level': 'DEBUG',
            'propagate': False,
        },
    },
}

# 测试/演示配置（从环境变量读取）
DEMO_OPENID = os.getenv('DEMO_OPENID', 'oGCxW6dG5LoqZ8L0-W4PNWhhZqT8')
DEMO_AVATAR_URL = os.getenv('DEMO_AVATAR_URL', 'https://example.com/avatar/test.jpg')

# ==================== 定时任务配置 ====================
# django-cron 定时任务配置
CRON_CLASSES = [
    'apps.order.cron.AutoCloseExpiredOrdersCron',
]

# 定时任务运行时间间隔（单位：分钟）
# 每1小时检查一次超期未还的订单
DJANGO_CRON = {
    'CRON_THRESHOLD_TIME': 60,  # 任务必须在60秒内完成
    'REQUIRE_DAILY': False,
    'DEBUG': True,  # 开启调试模式，会输出更详细的日志
}

# ==================== 阿里云 OSS 配置 = Bucket===================
# OSS 名称（如：umbrella-share）
OSS_BUCKET_NAME = os.getenv('OSS_BUCKET_NAME', '')

# OSS 区域节点（如：oss-cn-hangzhou.aliyuncs.com）
OSS_ENDPOINT = os.getenv('OSS_ENDPOINT', '')

# OSS AccessKey（从阿里云控制台获取）
OSS_ACCESS_KEY_ID = os.getenv('OSS_ACCESS_KEY_ID', '')
OSS_ACCESS_KEY_SECRET = os.getenv('OSS_ACCESS_KEY_SECRET', '')

# OSS 自定义域名（可选，如：cdn.umbrella-share.com）
# 如果设置了自定义域名，文件 URL 将使用该域名
OSS_CUSTOM_DOMAIN = os.getenv('OSS_CUSTOM_DOMAIN', '')
