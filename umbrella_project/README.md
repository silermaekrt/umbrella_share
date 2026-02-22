# 共享雨伞项目 - Django后端

## 技术栈
- Django 4.2+
- Django REST framework
- MySQL 8.0+
- Redis

## 项目结构
```
umbrella_project/
├── umbrella/          # Django项目配置
├── apps/             # 业务应用
│   ├── users/        # 用户认证
│   ├── stations/    # 站点雨伞
│   ├── orders/      # 订单
│   ├── payments/    # 支付账单
│   ├── appeals/     # 申诉
│   └── repairs/     # 公益报修
├── common/          # 公共组件
├── extensions/      # 第三方扩展
├── middleware/      # 中间件
├── scripts/         # 运维脚本
├── logs/            # 日志
├── media/           # 上传文件
└── static/          # 静态文件
```

## 快速开始
1. 创建虚拟环境: `python -m venv .venv`
2. 安装依赖: `pip install -r requirements.txt`
3. 配置环境变量: 复制 `.env.example` 为 `.env` 并修改
4. 执行迁移: `python manage.py migrate`
5. 启动服务: `python manage.py runserver`

## 接口文档
- Swagger: http://localhost:8000/api/docs/
- Redoc: http://localhost:8000/api/redoc/

---

# Common 公共组件模块

`common` 模块提供项目所需的公共组件，包括响应格式、异常处理、权限控制、工具函数等。

## 目录结构

```
common/
├── __init__.py           # 统一导出所有公共组件
├── core/                 # 核心组件
│   ├── __init__.py
│   ├── mixins.py         # 抽象基类模型
│   ├── pagination.py     # 分页器
│   └── permissions.py   # 权限控制
├── response/            # 响应与异常
│   ├── __init__.py
│   ├── exceptions.py    # 业务异常类
│   ├── messages.py      # 错误消息常量
│   └── response.py      # 统一响应格式
└── utils/               # 工具函数
    ├── __init__.py
    ├── business_config.py # 业务配置常量
    ├── datetime.py       # 日期时间工具
    ├── decorators.py     # 装饰器工具
    ├── validators.py     # 数据校验器
    └── wechat.py         # 微信工具
```

---

## 1. 统一响应格式

### 使用方法

```python
from common import ApiResponse, ApiCode, success_response, fail_response

# 成功响应
return ApiResponse.success(data={'id': 1, 'name': 'test'})

# 带元信息的成功响应
return ApiResponse.success_with_meta(
    data=users,
    meta={'total': 100, 'page': 1}
)

# 失败响应
return ApiResponse.fail(message='参数错误', code=4002)

# 使用快捷函数
return success_response(data={'id': 1})
return fail_response(message='用户不存在', code=2001)
```

### 响应格式

```json
{
    "code": 0,
    "message": "ok",
    "data": {...}
}
```

### 错误码说明

| 错误码范围 | 说明 |
|-----------|------|
| 0 | 成功 |
| 1xxx | 认证/授权错误 |
| 2xxx | 业务/资源错误 |
| 3xxx | 申诉/报修模块错误 |
| 4xxx | 通用参数/系统错误 |
| 9xxx | 支付相关错误 |

---

## 2. 业务异常类

### 异常类列表

```python
from common import (
    BusinessException,           # 业务异常基类
    ValidationException,        # 参数验证异常
    AuthenticationException,    # 认证异常
    TokenExpiredException,       # Token过期
    TokenInvalidException,       # Token无效
    UserInactiveException,      # 用户被禁用
    PermissionException,        # 权限异常
    CreditScoreException,       # 信用分不足
    UnpaidBillException,        # 存在未支付账单
    DepositNotPaidException,    # 押金未缴纳
    ActiveOrderException,       # 有进行中订单
    ResourceNotFoundException,   # 资源不存在
    ResourceExistsException,    # 资源已存在
    PaymentException,          # 支付异常
    # ... 更多异常
)
```

### 使用示例

```python
from common import ResourceNotFoundException, ValidationException

# 抛出异常
def get_user(user_id):
    user = User.objects.filter(id=user_id).first()
    if not user:
        raise ResourceNotFoundException(
            resource_type='用户',
            resource_id=user_id
        )
    return user

# 捕获异常
try:
    user = get_user(123)
except ResourceNotFoundException as e:
    return ApiResponse.fail(message=e.message, code=e.code)
```

### 全局异常处理器

在 `settings.py` 中配置：

```python
REST_FRAMEWORK = {
    'EXCEPTION_HANDLER': 'common.response.exceptions.custom_exception_handler',
}
```

---

## 3. 权限控制

### 可用权限类

```python
from common import (
    IsAuthenticated,            # 登录认证
    IsOwner,                     # 资源归属
    IsActive,                    # 账号状态
    CreditScorePermission,       # 信用分权限
    NoUnpaidBillPermission,     # 无未支付账单
    NoActiveOrderPermission,    # 无进行中订单
    IsDepositPaidPermission,    # 押金已缴纳
    AllowAnyWithoutAuth,        # 允许匿名
    ReadOnly,                   # 只读权限
)
```

### 使用示例

```python
from rest_framework.views import APIView
from common import IsAuthenticated, CreditScorePermission

class BorrowUmbrellaView(APIView):
    permission_classes = [IsAuthenticated, CreditScorePermission]
    
    def get(self, request):
        # 需要登录且信用分足够
        pass
```

---

## 4. 分页器

### 可用分页器

```python
from common import (
    PageNumberPagination,     # 标准页码分页
    LimitOffsetPagination,    # 限制偏移分页
    SimplePagination,        # 简洁分页（无总数）
)
```

### 使用示例

```python
from rest_framework.generics import ListAPIView
from common import PageNumberPagination

class UserListView(ListAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    pagination_class = PageNumberPagination
    
    # 或在 settings.py 中全局配置
    # REST_FRAMEWORK = {
    #     'DEFAULT_PAGINATION_CLASS': 'common.core.PageNumberPagination',
    #     'PAGE_SIZE': 10,
    # }
```

---

## 5. 抽象基类模型

### SoftDeleteModel（软删除）

```python
from common import SoftDeleteModel

class Order(SoftDeleteModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    status = models.CharField(max_length=20)
    
    # 默认只查询未删除记录
    # Order.objects.all()  # 只返回 is_deleted=False 的记录
    
    # 查询已删除记录
    # Order.objects.deleted().all()
    
    # 查询所有记录（含已删除）
    # Order.objects.with_deleted().all()
```

### TimestampModel（时间戳）

```python
from common import TimestampModel

class Log(TimestampModel):
    action = models.CharField(max_length=100))
    # 只有 created_at 和 updated_at
```

---

## 6. 工具函数

### 日期时间

```python
from common import (
    now,                     # 当前时间
    today,                   # 今天日期
    format_datetime,         # 格式化日期时间
    format_date,             # 格式化日期
    format_time,             # 格式化时间
    format_relative_time,    # 相对时间（如 "3分钟前"）
    parse_datetime,          # 解析日期时间
    add_minutes,             # 增加分钟
    add_hours,               # 增加小时
    add_days,                # 增加天数
    get_start_of_day,        # 获取当天开始时间
    get_end_of_day,          # 获取当天结束时间,
    get_duration_minutes,    # 计算分钟差
    is_today,                 # 判断是否为今天
)

# 使用示例
now_time = now()
formatted = format_datetime(now_time, '%Y年%m月%d日')
relative = format_relative_time(order.created_at)  # "3分钟前"
```

### 数据校验

```python
from common import (
    validate_phone,          # 手机号校验
    validate_email,          # 邮箱校验
    validate_id_card,        # 身份证校验
    validate_umbrella_code,  # 雨伞编码校验
    validate_order_no,       # 订单号校验
    validate_amount,         # 金额校验
    validate_password,       # 密码校验
    validate_score,          # 信用分校验
)

# 使用示例
is_valid, message = validate_phone('13800138000')
if not is_valid:
    raise ValidationException(message)
```

### DRF 校验器

```python
from rest_framework import serializers
from common import (
    PhoneValidator,
    EmailValidator,
    NicknameValidator,
    PasswordValidator,
)

class UserSerializer(serializers.ModelSerializer):
    phone = serializers.CharField(validators=[PhoneValidator()])
    email = serializers.CharField(validators=[EmailValidator()])
```

---

## 7. 装饰器

### 事务装饰器

```python
from common import transaction_atomic

@transaction_atomic
def create_order(user, umbrella):
    # 多个数据库操作，自动回滚
    order = Order.objects.create(...)
    # ...
    return order
```

### 缓存装饰器

```python
from common import cached

@cached(timeout=300, key_prefix='user')
def get_user_info(user_id):
    return User.objects.get(id=user_id)
```

### 日志装饰器

```python
from common import log_operation

@log_operation(action='创建订单', level='INFO')
def create_order(request):
    # 自动记录参数、耗时、结果
    pass
```

### 重试装饰器

```python
from common import retry

@retry(max_retries=3, delay=1.0, backoff=2.0)
def call_external_api():
    # 失败自动重试
    pass
```

---

## 8. 审计日志

```python
from common import (
    generate_log_id,
    create_audit_log,
    log_credit_change,
    log_order_status_change,
    log_payment,
    log_bill_generation,
    audit_log_decorator,
)

# 记录信用分变动
log_credit_change(
    user_id=123,
    change_score=+1,
    before_score=80,
    after_score=81,
    reason='按时归还',
    description='归还雨伞按时完成',
    related_type='ORDER',
    related_id=456
)

# 使用装饰器
@audit_log_decorator(operation='借伞操作', log_id_prefix='BORROW')
def borrow_umbrella(user, umbrella):
    pass
```

---

## 9. 业务配置

```python
from common import BusinessConfig, get_credit_level, can_borrow

# 获取信用等级
level = get_credit_level(85)  # 'NORMAL'

# 判断是否可以借伞
can_borrow(70)  # True（>=60分）

# 判断是否可以免押金
can_waive_deposit(120)  # True（>=110分）

# 使用配置类
BusinessConfig.CREDIT.INITIAL_SCORE  # 80
BusinessConfig.BILLING.FREE_MINUTES   # 90
BusinessConfig.BILLING.DEPOSIT_AMOUNT  # 29.0
```

---

## 10. 微信工具

```python
from common import (
    WeChatClient,
    WeChatLogin,
    WeChatPayment,
    get_wechat_client,
    get_wechat_login,
    get_wechat_payment,
)

# 微信登录
login = get_wechat_login()
result = login.code_to_openid(code)
# result: {'openid': xxx, 'session_key': xxx, ...}

# 微信支付
payment = get_wechat_payment()
params = payment.get_jsapi_params(prepay_id='xxx')
```

---

## 枚举类

```python
from common import (
    CreditLevel,        # 信用等级
    DepositStatus,     # 押金状态
    OrderStatus,       # 订单状态
    BillStatus,        # 账单状态
    AppealStatus,      # 申诉状态
    AppealType,        # 申诉类型
    RepairStatus,      # 报修状态
    StationStatus,     # 站点状态
    UmbrellaStatus,    # 雨伞状态
    FundType,          # 资金类型
    PayChannel,        # 支付渠道
    CreditChangeReason, # 信用分变动原因
    BillStage,         # 计费阶段
    FundLogStatus,     # 资金流水状态
)

# 使用示例
OrderStatus.CHOICES  # [('RENTING', '租用中'), ...]
```

---

## 导入方式

### 方式一：统一导入

```python
from common import ApiResponse, ApiCode, success_response
```

### 方式二：按需导入

```python
# 从 core 导入
from common.core import SoftDeleteModel, PageNumberPagination

# 从 response 导入
from common.response import ApiResponse, ApiCode

# 从 utils 导入
from common.utils import now, format_datetime
```

---

## 配置要求

确保在 `settings.py` 中正确配置：

```python
INSTALLED_APPS = [
    'rest_framework',
    'common',  # 如果需要单独注册
]

REST_FRAMEWORK = {
    'DEFAULT_PAGINATION_CLASS': 'common.core.PageNumberPagination',
    'PAGE_SIZE': 10,
    'EXCEPTION_HANDLER': 'common.response.exceptions.custom_exception_handler',
    'DEFAULT_AUTHENTICATION_CLASSES': [
        # 添加你的认证类
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
}

# 微信配置
WECHAT_APP_ID = 'your_app_id'
WECHAT_APP_SECRET = 'your_app_secret'
WECHAT_API_KEY = 'your_api_key'
WECHAT_MCH_ID = 'your_mch_id'

# Redis 配置
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
    }
}
```

---

## 注意事项

1. **软删除**：继承 `SoftDeleteModel` 的模型默认只查询未删除记录
2. **时区处理**：所有日期时间函数自动处理时区（UTC+8）
3. **缓存依赖**：部分装饰器依赖 Redis 缓存
4. **异常处理**：建议全局配置 `custom_exception_handler`
5. **微信支付**：需要提前配置好微信商户信息
