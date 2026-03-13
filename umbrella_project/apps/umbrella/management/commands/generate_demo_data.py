# -*- coding: utf-8 -*-
"""
批量生成测试数据脚本
用于生成站点、雨伞、用户、订单等测试数据

用法:
    # 使用配置文件生成所有数据（推荐）
    python manage.py generate_demo_data --all

    # 手动指定位置（可选，如果配置文件存在则优先使用配置文件）
    python manage.py generate_demo_data --all --lat 31.2304 --lng 121.4737 --city 上海

    # 使用自定义配置文件
    python manage.py generate_demo_data --all --config my_config.json

    # 分别生成各类数据
    python manage.py generate_demo_data --users
    python manage.py generate_demo_data --stations
    python manage.py generate_demo_data --umbrellas
    python manage.py generate_demo_data --orders

    # 清理数据
    python manage.py generate_demo_data --cleanup
"""
import json
import math
import os
import random
import string
from pathlib import Path
from datetime import datetime, timedelta

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.station.models import Station
from apps.umbrella.models import Umbrella
from apps.user.models import User
from apps.order.models import Order
from core.qrcode import generate_qrcode_bytes

# 项目根目录（从当前文件向上找5层）
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent


# 用户OpenID
USER_OPENID = 'oGCxW6dG5LoqZ8L0-W4PNWhhZqT8'

# 默认配置文件
DEFAULT_CONFIG = 'demo_config.json'

# 二维码输出目录
QRCODE_OUTPUT_DIR = 'qrcode_output'


def calculate_distance(lat1, lng1, lat2, lng2):
    """
    计算两点间的距离（公里）
    使用 Haversine 公式

    Args:
        lat1, lng1: 中心点坐标
        lat2, lng2: 目标点坐标

    Returns:
        float: 距离（公里），保留2位小数
    """
    R = 6371  # 地球半径（公里）

    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lng = math.radians(lng2 - lng1)

    a = (math.sin(delta_lat / 2) ** 2 +
         math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lng / 2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return round(R * c, 2)


def generate_nearby_coordinate(center_lat, center_lng, max_radius_km, min_radius_km=0):
    """
    在中心点周围生成随机坐标（指定半径范围内）

    Args:
        center_lat: 中心纬度
        center_lng: 中心经度
        max_radius_km: 最大半径（公里）
        min_radius_km: 最小半径（公里），默认为0

    Returns:
        tuple: (纬度, 经度, 实际距离)
    """
    # 地球半径（公里）
    R = 6371

    # 随机距离（使用平方根使分布更均匀，避免过于集中在中心）
    r = max_radius_km * math.sqrt(random.random())
    if min_radius_km > 0:
        r = min_radius_km + r * (1 - min_radius_km / max_radius_km)

    # 随机角度
    theta = random.random() * 2 * math.pi

    # 转换为弧度
    center_lat_rad = math.radians(center_lat)

    # 计算偏移量
    # 1度纬度 ≈ 111km
    # 1度经度 ≈ 111km * cos(纬度)
    lat_offset = (r * math.cos(theta)) / 111.0
    lng_offset = (r * math.sin(theta)) / (111.0 * math.cos(center_lat_rad))

    new_lat = center_lat + lat_offset
    new_lng = center_lng + lng_offset

    # 计算实际距离验证
    actual_distance = calculate_distance(center_lat, center_lng, new_lat, new_lng)

    return round(new_lat, 6), round(new_lng, 6), actual_distance


class Command(BaseCommand):
    help = '批量生成测试数据（站点、雨伞、用户、订单）'

    def add_arguments(self, parser):
        parser.add_argument('--stations', action='store_true', help='生成站点数据')
        parser.add_argument('--station-count', type=int, default=10, help='站点数量')
        parser.add_argument('--lat', type=float, help='中心纬度')
        parser.add_argument('--lng', type=float, help='中心经度')
        parser.add_argument('--city', type=str, help='城市名称')
        parser.add_argument('--umbrellas', action='store_true', help='生成雨伞数据')
        parser.add_argument('--umbrella-count', type=int, default=50, help='雨伞数量')
        parser.add_argument('--users', action='store_true', help='生成用户数据')
        parser.add_argument('--orders', action='store_true', help='生成订单数据')
        parser.add_argument('--all', action='store_true', help='生成所有数据')
        parser.add_argument('--cleanup', action='store_true', help='清理数据')
        parser.add_argument('--force', action='store_true', help='强制执行')
        parser.add_argument('--config', type=str, help='配置文件路径（JSON格式）')

    def handle(self, *args, **options):
        do_all = options['all']
        do_stations = options['stations'] or do_all
        do_umbrellas = options['umbrellas'] or do_all
        do_users = options['users'] or do_all
        do_orders = options['orders'] or do_all

        # 默认加载 demo_config.json（如果未指定配置文件且未手动指定位置）
        config = None
        config_path = options.get('config')
        lat = options['lat']
        lng = options['lng']
        city = options['city']

        # 如果没有手动指定 --config、--lat、--lng，则尝试加载默认配置文件
        if not config_path and lat is None and lng is None:
            config_path = DEFAULT_CONFIG
            self.stdout.write(f'自动加载配置文件: {config_path}')

        if config_path:
            config = self._load_config(config_path)
            if config:
                self.stdout.write(f'配置文件: {config_path}')
                self.stdout.write(f'中心位置: {config["location"]["city"]} ({config["location"]["lat"]}, {config["location"]["lng"]})')
                self.stdout.write(f'生成半径: {config.get("radius_km", 20)} 公里')
                self.stdout.write(f'站点数量: {len(config.get("stations", []))} 个')

        # 如果有配置文件，使用配置文件中的位置
        if config:
            lat = config['location']['lat']
            lng = config['location']['lng']
            city = config['location'].get('city', '未知')

        if not any([options['cleanup'], do_stations, do_umbrellas, do_users, do_orders]):
            self.stdout.write(self.style.ERROR('请指定操作参数'))
            return

        # 清理
        if options['cleanup']:
            if not options['force']:
                confirm = input('确定清理所有数据吗？（用户保留）[y/N]: ')
                if confirm.lower() != 'y':
                    self.stdout.write('已取消')
                    return
            self._cleanup_data()
            return

        # 生成数据
        with transaction.atomic():
            if do_users:
                self._generate_user()
            if do_stations:
                if config:
                    self._generate_stations_from_config(config)
                else:
                    if lat is None or lng is None:
                        raise CommandError('请使用 --config 或 --lat/--lng 指定位置')
                    self._generate_stations(options['station_count'], city, lat, lng)
            if do_umbrellas:
                self._generate_umbrellas(options['umbrella_count'])
                # 生成雨伞后自动生成二维码
                self._generate_qrcodes()
            if do_orders:
                self._generate_orders()

        self._print_stats()

    def _generate_user(self):
        self.stdout.write('\n正在生成用户...')
        if User.objects.filter(openid=USER_OPENID).exists():
            self.stdout.write('[SKIP] 用户已存在')
            return
        User.objects.create(
            openid=USER_OPENID,
            nickname='测试用户',
            avatar='https://example.com/avatar.jpg',
            credit_score=80,
            credit_level='NORMAL',
            total_rentals=0,
            total_returns=0,
            consecutive_returns=0,
            is_active=True,
        )
        self.stdout.write('[OK] 用户创建成功')

    def _load_config(self, config_path):
        """
        加载JSON配置文件

        Args:
            config_path: 配置文件路径

        Returns:
            dict: 配置数据，或None（加载失败时）
        """
        try:
            # 支持绝对路径和相对路径（标准化路径处理，Linux 兼容）
            config_path_obj = Path(config_path)
            if not config_path_obj.is_absolute():
                # 相对于项目根目录
                config_path_obj = PROJECT_ROOT / config_path

            with open(config_path_obj, 'r', encoding='utf-8') as f:
                config = json.load(f)

            # 验证必要字段
            if 'location' not in config:
                raise CommandError('配置文件缺少 location 字段')
            if 'lat' not in config['location'] or 'lng' not in config['location']:
                raise CommandError('配置文件缺少 location.lat 或 location.lng')

            return config

        except FileNotFoundError:
            raise CommandError(f'配置文件不存在: {config_path}')
        except json.JSONDecodeError as e:
            raise CommandError(f'配置文件JSON格式错误: {e}')

    def _generate_stations_from_config(self, config):
        """
        根据配置文件生成站点

        站点配置支持两种方式：
        1. 指定 lat/lng：使用配置文件中的真实坐标
        2. 未指定 lat/lng：自动在指定半径内生成随机坐标

        Args:
            config: 配置数据字典
        """
        location = config['location']
        center_lat = location['lat']
        center_lng = location['lng']
        city = location.get('city', '未知')
        radius_km = config.get('radius_km', 20)  # 默认20公里
        stations_config = config.get('stations', [])

        self.stdout.write(f'\n正在生成站点 ({city}, 半径{radius_km}km范围内)...')

        if not stations_config:
            self.stdout.write('[WARN] 配置文件中没有站点定义')
            return

        existing = set(Station.objects.values_list('name', flat=True))
        stations = []
        out_of_range = []
        skipped = []
        use_fixed_coord = 0
        use_random_coord = 0

        for station_conf in stations_config:
            name = station_conf.get('name', f'{city}站点')
            level = station_conf.get('level', 'B').upper()

            # 检查是否已存在
            if name in existing:
                skipped.append(name)
                continue

            # 获取坐标（优先使用配置文件指定的坐标）
            specified_lat = station_conf.get('lat')
            specified_lng = station_conf.get('lng')

            if specified_lat is not None and specified_lng is not None:
                # 使用配置文件中的指定坐标
                latitude = specified_lat
                longitude = specified_lng
                distance = calculate_distance(center_lat, center_lng, latitude, longitude)
                coord_source = '指定坐标'
                use_fixed_coord += 1
            else:
                # 生成在指定半径内的随机坐标
                latitude, longitude, distance = generate_nearby_coordinate(
                    center_lat, center_lng, radius_km
                )
                coord_source = '随机生成'
                use_random_coord += 1

            # 验证距离（双重保险）
            if distance > radius_km:
                out_of_range.append((name, distance, coord_source))
                continue

            stations.append(Station(
                name=name,
                latitude=round(latitude, 6),
                longitude=round(longitude, 6),
                level=level,
                status='NORMAL',
                address=f'{name}地址',
                contact=f'1380000{random.randint(10000, 99999)}',
            ))

        # 批量创建
        if stations:
            Station.objects.bulk_create(stations)
            self.stdout.write(f'[OK] 新建 {len(stations)} 个站点')

        # 输出统计信息
        self.stdout.write(f'\n[STAT] 生成统计:')
        self.stdout.write(f'  中心位置: ({center_lat}, {center_lng})')
        self.stdout.write(f'  生成半径: {radius_km} km')
        self.stdout.write(f'  配置站点: {len(stations_config)} 个')
        self.stdout.write(f'  跳过已存在: {len(skipped)} 个')
        self.stdout.write(f'  超出范围: {len(out_of_range)} 个')
        self.stdout.write(f'  成功创建: {len(stations)} 个')
        self.stdout.write(f'    - 指定坐标: {use_fixed_coord} 个')
        self.stdout.write(f'    - 随机生成: {use_random_coord} 个')

        # 显示超出范围的站点（警告）
        if out_of_range:
            self.stdout.write(self.style.WARNING('\n[WARN] 以下站点超出半径范围，已跳过:'))
            for name, dist, source in out_of_range:
                self.stdout.write(f'   - {name}: {dist} km ({source})')

        # 显示被跳过的站点
        if skipped:
            self.stdout.write(f'\n[SKIP] 以下站点已存在，已跳过:')
            for name in skipped:
                self.stdout.write(f'   - {name}')

    def _generate_stations(self, count, city, center_lat, center_lng):
        self.stdout.write(f'\n正在生成站点 ({city})...')
        templates = ['中央广场', '火车站', '地铁口', '大学城', '商业中心', '公园', '医院', '学校', '社区', '商场']
        levels = ['A', 'B', 'C']
        existing = set(Station.objects.values_list('name', flat=True))
        stations = []

        for i in range(count):
            name = f'{city}{templates[i % len(templates)]}{i + 1:02d}号站'
            if name in existing:
                continue
            stations.append(Station(
                name=name,
                latitude=round(center_lat + random.uniform(-0.045, 0.045), 6),
                longitude=round(center_lng + random.uniform(-0.045, 0.045), 6),
                level=random.choice(levels),
                status='NORMAL',
                address=f'{name}地址',
                contact=f'1380000{random.randint(10000, 99999)}',
            ))

        if stations:
            Station.objects.bulk_create(stations)
            self.stdout.write(f'[OK] 新建 {len(stations)} 个站点')

    def _generate_umbrellas(self, count):
        self.stdout.write('\n正在生成雨伞...')
        stations = list(Station.objects.all())
        if not stations:
            raise CommandError('请先创建站点')
        umbrellas = []
        existing = set(Umbrella.objects.values_list('code', flat=True))

        # 获取最大编号，从最大编号+1开始生成
        max_code = 0
        for code in existing:
            try:
                code_num = int(code)
                if code_num > max_code:
                    max_code = code_num
            except ValueError:
                pass

        start_num = max_code + 1
        end_num = start_num + count

        for i in range(start_num, end_num):
            code = f'{i:08d}'
            if code in existing:
                continue
            umbrellas.append(Umbrella(
                code=code,
                status=random.choice(['AVAILABLE', 'AVAILABLE', 'BORROWED', 'LOST']),
                station=random.choice(stations),
                total_rentals=0,
            ))

        if umbrellas:
            Umbrella.objects.bulk_create(umbrellas)
            self.stdout.write(f'[OK] 新建 {len(umbrellas)} 把雨伞')

    def _generate_orders(self):
        self.stdout.write('\n正在生成订单...')

        # 检查是否已有订单
        existing_count = Order.objects.count()
        if existing_count > 0:
            self.stdout.write(f'[INFO] 已有 {existing_count} 个订单，跳过生成')
            return

        user = User.objects.filter(openid=USER_OPENID).first()
        if not user:
            raise CommandError('请先创建用户')

        stations = list(Station.objects.all())
        if not stations:
            raise CommandError('请先创建站点')

        umbrellas = list(Umbrella.objects.all())
        if len(umbrellas) < 50:
            raise CommandError(f'需要至少50把雨伞，当前只有 {len(umbrellas)} 把')

        # 生成已归还的订单（50个）
        self.stdout.write('正在生成已归还订单 (50个)...')
        returned_orders = []
        for i in range(50):
            borrow_time = datetime.now() - timedelta(days=random.randint(1, 30))
            # 归还时间在借出后1-7天
            return_time = borrow_time + timedelta(days=random.randint(1, 7))

            umbrella = umbrellas[i % len(umbrellas)]

            order = Order(
                order_no=f'RET{datetime.now().strftime("%Y%m%d%H%M%S")}{i:04d}',
                user=user,
                umbrella=umbrella,
                station_borrow=random.choice(stations),
                station_return=random.choice(stations),
                status='RETURNED',
                started_at=borrow_time,
                ended_at=return_time,
            )
            returned_orders.append(order)

        Order.objects.bulk_create(returned_orders)
        self.stdout.write(f'[OK] 已生成 {len(returned_orders)} 个已归还订单')

        # 生成借出中的订单（1个）
        self.stdout.write('正在生成借出中订单...')
        umbrella = umbrellas[50] if len(umbrellas) > 50 else umbrellas[-1]
        station = random.choice(stations)
        order = Order.objects.create(
            order_no=f'UMB{datetime.now().strftime("%Y%m%d%H%M%S")}{"".join(random.choices(string.ascii_uppercase + string.digits, k=10))}',
            user=user,
            umbrella=umbrella,
            station_borrow=station,
            status='RENTING',
            started_at=datetime.now() - timedelta(days=random.randint(0, 3)),
        )
        umbrella.status = 'BORROWED'
        umbrella.save()
        self.stdout.write(f'[OK] 借出中订单创建成功: {order.order_no}')

    def _print_stats(self):
        self.stdout.write('\n数据统计:')
        self.stdout.write(f'  站点: {Station.objects.count()}')
        self.stdout.write(f'  雨伞: {Umbrella.objects.count()}')
        self.stdout.write(f'  用户: {User.objects.count()}')
        self.stdout.write(f'  订单: {Order.objects.count()}')
        self.stdout.write('\n[DONE] 完成！')

    def _cleanup_data(self):
        """清理所有数据（不包括用户）"""
        self.stdout.write('\n正在清理数据...')

        # 显示清理前统计
        self.stdout.write(f'  清理前:')
        self.stdout.write(f'    订单: {Order.objects.count()} 条')
        self.stdout.write(f'    雨伞: {Umbrella.objects.count()} 把')
        self.stdout.write(f'    站点: {Station.objects.count()} 个')
        self.stdout.write(f'    用户: {User.objects.count()} (保留)')

        # 删除顺序：订单 -> 雨伞 -> 站点
        deleted_orders = Order.objects.all().delete()[0]
        deleted_umbrellas = Umbrella.objects.all().delete()[0]
        deleted_stations = Station.objects.all().delete()[0]

        # 显示清理后统计
        self.stdout.write(f'\n  清理后:')
        self.stdout.write(f'    订单: {Order.objects.count()} 条')
        self.stdout.write(f'    雨伞: {Umbrella.objects.count()} 把')
        self.stdout.write(f'    站点: {Station.objects.count()} 个')
        self.stdout.write(f'    用户: {User.objects.count()} (保留)')

        total = deleted_orders + deleted_umbrellas + deleted_stations
        self.stdout.write(f'\n[OK] 已删除 {total} 条记录 (订单{deleted_orders}, 雨烟{deleted_umbrellas}, 站点{deleted_stations})')

    def _generate_qrcodes(self):
        """为所有雨伞生成二维码"""
        self.stdout.write('\n正在生成二维码...')

        umbrellas = Umbrella.objects.all()
        total = umbrellas.count()

        if total == 0:
            self.stdout.write('[WARN] 没有雨伞，跳过二维码生成')
            return

        # 创建输出目录
        output_dir = PROJECT_ROOT / QRCODE_OUTPUT_DIR
        os.makedirs(output_dir, exist_ok=True)

        self.stdout.write(f'共有 {total} 把雨伞，开始生成二维码...')
        self.stdout.write(f'输出目录: {output_dir}\n')

        success_count = 0
        for umbrella in umbrellas:
            code = umbrella.code
            filename = f'{code}.png'
            filepath = output_dir / filename

            try:
                qr_bytes = generate_qrcode_bytes(code)
                with open(filepath, 'wb') as f:
                    f.write(qr_bytes)
                self.stdout.write(f'✓ {filename}')
                success_count += 1
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'✗ {filename}: {e}'))

        self.stdout.write(self.style.SUCCESS(f'\n[OK] 二维码生成完成！'))
        self.stdout.write(f'  - 成功生成: {success_count}/{total} 个')
        self.stdout.write(f'  - 输出目录: {output_dir}')
