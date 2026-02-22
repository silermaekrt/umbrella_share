# -*- coding: utf-8 -*-
"""
批量生成雨伞二维码命令
用法:
    python manage.py generate_umbrella_qr --prefix SHOP001 --count 100
    python manage.py generate_umbrella_qr --prefix SHOP001 --start 1 --end 50 --output qrcodes/
"""
import os
from django.core.management.base import BaseCommand, CommandError
from apps.umbrella.models import Umbrella
from core.qrcode import generate_qrcode_bytes


class Command(BaseCommand):
    help = '批量生成雨伞二维码图片'

    def add_arguments(self, parser):
        # 雨伞编号前缀
        parser.add_argument(
            '--prefix',
            type=str,
            default='UMB',
            help='雨伞编号前缀 (默认: UMB)',
        )
        # 起始编号
        parser.add_argument(
            '--start',
            type=int,
            default=1,
            help='起始编号 (默认: 1)',
        )
        # 结束编号
        parser.add_argument(
            '--end',
            type=int,
            default=10,
            help='结束编号 (默认: 10)',
        )
        # 输出目录
        parser.add_argument(
            '--output',
            type=str,
            default='qrcode_output',
            help='输出目录 (默认: qrcode_output)',
        )
        # 创建数据库记录
        parser.add_argument(
            '--create-db',
            action='store_true',
            help='同时在数据库中创建雨伞记录',
        )

    def handle(self, *args, **options):
        prefix = options['prefix']
        start = options['start']
        end = options['end']
        output_dir = options['output']
        create_db = options['create_db']

        # 验证参数
        if start > end:
            raise CommandError('起始编号不能大于结束编号')
        
        if end - start + 1 > 10000:
            raise CommandError('单次生成数量不能超过 10000')

        # 创建输出目录
        os.makedirs(output_dir, exist_ok=True)
        self.stdout.write(f'输出目录: {os.path.abspath(output_dir)}')

        # 生成二维码
        success_count = 0
        db_umbrellas = []

        for i in range(start, end + 1):
            # 生成编号：PREFIX-001
            code = f'{prefix}-{i:03d}'
            filename = f'{code}.png'
            filepath = os.path.join(output_dir, filename)

            try:
                # 生成二维码图片
                qr_bytes = generate_qrcode_bytes(code)
                
                # 保存图片
                with open(filepath, 'wb') as f:
                    f.write(qr_bytes)
                
                self.stdout.write(f'✓ {filename}')
                success_count += 1

                # 收集数据库记录
                if create_db:
                    db_umbrellas.append(Umbrella(code=code))

            except Exception as e:
                self.stdout.write(self.style.ERROR(f'✗ {filename}: {e}'))

        # 批量创建数据库记录
        if create_db and db_umbrellas:
            try:
                Umbrella.objects.bulk_create(db_umbrellas, ignore_conflicts=True)
                self.stdout.write(self.style.SUCCESS(f'\n✓ 数据库记录已创建: {len(db_umbrellas)} 条'))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'✗ 数据库记录创建失败: {e}'))

        # 统计信息
        self.stdout.write(self.style.SUCCESS(f'\n完成！'))
        self.stdout.write(f'  - 成功生成: {success_count} 个')
        self.stdout.write(f'  - 输出目录: {os.path.abspath(output_dir)}')

