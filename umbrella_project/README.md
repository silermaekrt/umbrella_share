# 共享雨伞项目

一个基于 Django REST Framework + 微信小程序的共享雨伞管理平台，支持扫码借伞、在线还伞、信用分管理、订单计费、公益报修等功能。

## 技术栈

### 后端
- Python 3.8+
- Django 4.2+
- Django REST Framework
- MySQL 8.0+
- Redis

### 前端
- uni-app（Vue 3）
- 微信小程序
- Pinia（状态管理）

## 项目结构

```
umbrella_share-develop_v1.0/
├── umbrella_project/     # Django 后端项目
│   ├── umbrella/         # Django 项目配置
│   ├── apps/             # 业务应用模块
│   │   ├── user/         # 用户模块
│   │   ├── station/      # 站点管理
│   │   ├── umbrella/     # 雨伞管理
│   │   ├── order/        # 订单管理
│   │   ├── borrow/       # 借伞业务
│   │   ├── return_/      # 还伞业务
│   │   ├── report/       # 公益报修
│   │   ├── credit/       # 信用分管理
│   │   └── common/       # 公共业务
│   ├── core/             # 核心组件
│   ├── middleware/       # 中间件
│   ├── scripts/          # 运维脚本
│   └── requirements.txt  # Python 依赖
│
└── umbrella_front/       # 微信小程序前端
    ├── pages/            # 页面组件
    ├── api/              # API 请求封装
    ├── utils/            # 工具函数
    ├── store/            # Pinia 状态管理
    └── package.json      # Node 依赖
```

---

## 部署前准备

### 1. 环境要求

| 软件 | 版本要求 | 说明 |
|------|---------|------|
| Python | 3.8+ | 后端运行环境 |
| Node.js | 16+ | 前端构建工具 |
| MySQL | 8.0+ | 主数据库 |
| Redis | 6.0+ | 缓存数据库（可选） |
| HBuilderX | 3.8+ | uni-app 开发工具（可选） |

### 2. 必要账号

- **微信公众平台账号**：用于创建小程序，获取 AppID 和 Secret
- **阿里云账号**（可选）：用于 OSS 对象存储

---

## 后端部署步骤

### 步骤 1：克隆项目

```bash
git clone <项目仓库地址>
cd umbrella_share-develop_v1.0/umbrella_project
```

### 步骤 2：创建虚拟环境

```bash
python -m venv .venv

# Windows 激活
.venv\Scripts\activate

# Linux/Mac 激活
source .venv/bin/activate
```

### 步骤 3：安装依赖

```bash
pip install -r requirements.txt
```

### 步骤 4：配置环境变量

复制 `.env.example` 为 `.env`，修改以下必填项：

| 配置项 | 说明 | 示例 |
|--------|------|------|
| DJANGO_SECRET_KEY | Django 密钥（生产必改） | 生成随机字符串 |
| DEBUG | 调试模式 | False（生产） |
| DB_HOST | 数据库地址 | localhost |
| DB_PORT | 数据库端口 | 3306 |
| DB_NAME | 数据库名 | umbrella_prod |
| DB_USER | 数据库账号 | root |
| DB_PASSWORD | 数据库密码 | 你的密码 |
| WX_APPID | 微信小程序 AppID | wx... |
| WX_SECRET | 微信小程序 Secret | wx... |

### 步骤 5：创建数据库

```sql
CREATE DATABASE umbrella_prod DEFAULT CHARACTER SET utf8mb4;
```

### 步骤 6：执行数据迁移

```bash
python manage.py migrate
```

### 步骤 7：创建超级管理员

```bash
python manage.py createsuperuser
```

### 步骤 8：启动服务

```bash
# 开发环境
python manage.py runserver 0.0.0.0:8000

# 生产环境（推荐使用 Gunicorn）
pip install gunicorn
gunicorn umbrella.wsgi -w 4 -b 0.0.0.0:8000
```

### 步骤 9：验证部署

访问以下地址验证：

| 服务 | 地址 |
|------|------|
| API 文档 (Swagger) | http://localhost:8000/api/docs/ |
| API 文档 (Redoc) | http://localhost:8000/api/redoc/ |
| 管理后台 | http://localhost:8000/admin/ |

---

## 前端部署步骤

### 方式一：使用 HBuilderX（推荐）

1. 下载安装 [HBuilderX](https://www.dcloud.io/hbuilderx.html)
2. 用 HBuilderX 打开 `umbrella_front` 文件夹
3. 修改 `manifest.json` 中的微信小程序 AppID
4. 点击菜单：发行 -> 微信小程序
5. 编译后的文件在 `unpackage/dist/dev/mp-weixin/`
6. 使用微信开发者工具打开该目录

### 方式二：命令行构建

```bash
cd umbrella_front

# 安装依赖
npm install

# 安装 uni-app CLI（如果未安装）
npm install -g @vue/cli @dcloudio/uni-cli-common

# 开发模式
npm run dev:mp-weixin

# 生产构建
npm run build:mp-weixin
```

### 修改 API 地址

开发环境修改 `umbrella_front/.env.development`：

```
VITE_API_BASE_URL=http://你的后端地址:8000/api/v1
```

生产环境修改 `umbrella_front/.env.production`：

```
VITE_API_BASE_URL=https://你的域名/api/v1
```

---

## 微信小程序配置

### 1. 登录微信公众平台

访问 https://mp.weixin.qq.com/ 注册并登录

### 2. 获取 AppID

进入"开发" -> "开发管理" -> "开发设置"，获取：

- AppID
- AppSecret（注意保密）

### 3. 配置服务器域名

进入"开发" -> "开发管理" -> "开发设置" -> "服务器域名"：

- request 合法域名：添加你的后端 API 地址
- uploadFile 合法域名：添加 OSS 地址（如果使用阿里云）

### 4. 配置白名单

开发阶段在"本地设置"中开启：

- 勾选"不校验合法域名、web-view（业务域名）、TLS 版本以及 HTTPS 证书"

---

## 阿里云 OSS 配置（可选）

如果需要使用阿里云存储用户头像、报修图片等：

1. 开通阿里云 OSS 服务
2. 创建 Bucket（设置区域和读写权限）
3. 在 `.env` 中配置：

```
OSS_BUCKET_NAME=你的Bucket名称
OSS_ENDPOINT=oss-cn-xxx.aliyuncs.com
OSS_ACCESS_KEY_ID=你的AccessKeyId
OSS_ACCESS_KEY_SECRET=你的AccessKeySecret
```

如果不配置 OSS，系统将使用本地文件存储。

---

## 常见问题

### 1. 数据库连接失败

- 检查 MySQL 服务是否启动
- 确认数据库账号密码正确
- 确认数据库已创建

### 2. 微信登录失败

- 检查 WX_APPID 和 WX_SECRET 是否正确
- 检查微信公众平台是否启用了"微信登录"
- 检查 request 域名是否在白名单

### 3. 前端请求不到后端

- 确认后端服务已启动
- 确认 API 地址配置正确
- 检查 CORS 配置是否包含前端域名

### 4. 端口被占用

```bash
# Windows 查看端口占用
netstat -ano | findstr 8000
taskkill /PID <PID> /F
```

### 5. 数据迁移报错

```bash
# 删除所有迁移文件后重新迁移
find . -path "*/migrations/*.py" -not -name "__init__.py" -delete
python manage.py makemigrations
python manage.py migrate
```

---

## 接口文档

部署完成后访问：

- Swagger UI: http://your-domain/api/docs/
- ReDoc: http://your-domain/api/redoc/

API 基础路径: `/api/v1/`

---

## 管理后台

访问 http://your-domain/admin/ 使用超级管理员账号登录，可进行：

- 用户管理
- 站点管理
- 雨伞管理
- 订单查看
- 信用分管理
- 数据统计
