import pymysql

try:
    conn = pymysql.connect(host='localhost', user='root', password='zjt81018')
    cursor = conn.cursor()
    cursor.execute("SHOW DATABASES LIKE 'umbrella_v5'")
    result = cursor.fetchone()
    if result:
        print(f'✓ 数据库 {result[0]} 已存在')
    else:
        print('✗ 数据库 umbrella_v5 不存在，需要创建')
    conn.close()
except Exception as e:
    print(f'✗ 连接失败: {e}')
    print('请确保 MySQL 服务已启动')






