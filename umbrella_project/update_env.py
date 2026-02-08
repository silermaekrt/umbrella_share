content = """# ==========================
# 1. Django 核心配置
# ==========================
# Django 密钥【必改：使用复杂的随机字符串，生产环境必须修改】
DJANGO_SECRET_KEY=your-django-secret-key-change-in-production
# 调试模式【本地开发=True，生产=False】
DEBUG=True
# JWT密钥【必改：使用复杂的随机字符串】
JWT_SECRET_KEY=your-jwt-secret-key-change-in-production

# ==========================
# 2. 数据库配置（MySQL）
# ==========================
# 数据库引擎【固定值，PyMySQL已兼容，无需修改】
DB_ENGINE=django.db.backends.mysql
# 数据库主机【本地开发=localhost，远程服务器填IP】
DB_HOST=localhost
# 数据库端口【MySQL默认3306，未修改则无需改】
DB_PORT=3306
# 数据库名【必改：需提前在MySQL手动创建，建议和版本绑定，如umbrella_v5】
DB_NAME=umbrella_v5
# MySQL登录账号【必改：本地一般为root，远程填服务器账号】
DB_USER=root
# MySQL登录密码【必改：你的MySQL实际密码，无密码则留空】
DB_PASSWORD=your_mysql_password
# 数据库字符集【固定utf8mb4，支持emoji/用户昵称特殊字符，无需修改】
DB_CHARSET=utf8mb4
# 数据库连接保持时间【优化性能，默认60秒，无需修改】
DB_CONN_MAX_AGE=60

# ==========================
# 3. 微信小程序对接配置（必改，小程序登录核心）
# ==========================
# 微信小程序APPID【必改：从微信公众平台-开发-开发设置中获取】
WX_APPID=your_wechat_miniprogram_appid
# 微信小程序SECRET【必改：和APPID同位置获取，注意保密】
WX_SECRET=your_wechat_miniprogram_secret
# 微信登录接口地址【固定值，无需修改】
WX_LOGIN_URL=https://api.weixin.qq.com/sns/jscode2session

# ==========================
# 4. 其他配置
# ==========================
# 默认分页大小
DEFAULT_PAGE_SIZE=10
"""
with open(r"d:\program\umbrella_share\umbrella_project\.env", "w", encoding="utf-8") as f:
    f.write(content)
print("OK")
