# 部署后续步骤清单

## 1. 服务器环境准备 (后端)
- [ ] **安装 Python 环境**: 确保服务器上有 Python 3.8+。
- [ ] **安装依赖**: 在服务器上运行 `pip install -r requirements.txt`。
- [ ] **安装 MySQL**: 确保服务器上安装了 MySQL，并创建了对应的数据库 (`umbrella_test`) 和用户。
- [ ] **迁移数据库**: 运行 `python manage.py migrate`。

## 2. 后端配置 (Django)
- [ ] **上传代码**: 将修改后的 `umbrella_project` 文件夹上传到服务器。
- [ ] **配置 .env**: 在服务器上编辑 `.env` 文件，确保 `DEBUG=False` 和 `BASE_URL=https://umbrella-share.com`。
- [ ] **收集静态文件**: 运行 `python manage.py collectstatic` (如果 Nginx 需要代理静态文件)。

## 3. Web 服务器配置 (Nginx + HTTPS)
- [ ] **安装 Nginx**: 在服务器上安装 Nginx。
- [ ] **申请 SSL 证书**: 在阿里云/腾讯云或 Let's Encrypt 申请免费的 SSL 证书 (.key 和 .crt 文件)。
- [ ] **配置 Nginx**:
    - 上传 SSL 证书到服务器目录 (如 `/etc/nginx/ssl/`).
    - 编写 Nginx 配置文件，监听 443 端口，启用 SSL，并将请求转发到 Django (8000 端口)。
    - 示例配置见根目录下的 `nginx_config_example.conf` (如果生成了的话)。

## 4. 启动服务
- [ ] **启动 Django**: 使用 Gunicorn 或 uwsgi 启动 Django (建议使用 Gunicorn: `gunicorn umbrella.wsgi:application -b 127.0.0.1:8000`)。
- [ ] **启动 Nginx**: `nginx -t` 检查配置，`nginx -s reload` 重载配置。

## 5. 小程序配置
- [ ] **登录微信公众平台**: 后台管理 -> 开发管理 -> 开发设置 -> 服务器域名。
- [ ] **配置 request 合法域名**: 添加 `https://umbrella-share.com`。
- [ ] **配置 socket 合法域名**: (如果有 WebSocket) 添加 `wss://umbrella-share.com`。

## 6. 测试
- [ ] 使用 postman 或手机扫码访问 `https://umbrella-share.com/api/...` 测试接口。
