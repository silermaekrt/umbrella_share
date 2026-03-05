#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
定时任务启动脚本

使用方法：
    python manage.py runcrons

运行所有注册的定时任务。

也可以指定运行某个定时任务：
    python manage.py runcrons apps.order.AutoCloseExpiredOrdersCron

定时任务会在后台每1小时自动运行一次。
生产环境建议使用 systemd 或 supervisor 保持进程常驻。

更多信息请参考：
    https://django-cron.readthedocs.io/en/latest/
"""

import os
import sys


def main():
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'umbrella.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
