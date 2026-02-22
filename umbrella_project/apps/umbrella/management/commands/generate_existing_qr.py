# -*- coding: utf-8 -*-
"""
为数据库中已有的雨伞批量生成二维码
用法:
    python manage.py generate_existing_qr --output qrcode_output
"""
import os
from django.core.management.base import BaseCommand
from apps.umbrella.models import Umbrella
from core.qrcode import generate_qrcode_bytes


class Command(BaseCommand):
    help = '为数据库中已有的雨伞批量生成二维码图片'

    def add_arguments(self, parser):
        parser.add_argument(
            '--output',
            type=str,
            default='qrcode_output',
            help='输出目录 (默认: qrcode_output)',
        )

    def handle(self, *args, **options):
        output_dir = options['output']
        os.makedirs(output_dir, exist_ok=True)

        # 获取所有雨伞
        umbrellas = Umbrella.objects.all()
        total = umbrellas.count()

        if total == 0:
            self.stdout.write(self.style.WARNING('数据库中没有雨伞'))
            return

        self.stdout.write(f'共有 {total} 把雨伞，开始生成二维码...')
        self.stdout.write(f'输出目录: {os.path.abspath(output_dir)}\n')

        success_count = 0
        for umbrella in umbrellas:
            code = umbrella.code
            filename = f'{code}.png'
            filepath = os.path.join(output_dir, filename)

            try:
                qr_bytes = generate_qrcode_bytes(code)
                with open(filepath, 'wb') as f:
                    f.write(qr_bytes)
                self.stdout.write(f'✓ {filename}')
                success_count += 1
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'✗ {filename}: {e}'))

        self.stdout.write(self.style.SUCCESS(f'\n完成！'))
        self.stdout.write(f'  - 成功生成: {success_count}/{total} 个')
        self.stdout.write(f'  - 输出目录: {os.path.abspath(output_dir)}')

