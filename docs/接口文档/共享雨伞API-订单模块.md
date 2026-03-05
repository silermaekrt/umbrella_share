
## 文档5：共享雨伞API-订单模块
> **版本**：V5.0 | **最后更新**：2026-02-06
>
> **基础URL**：https://api.umbrella.example.com
>
> **关联错误码范围**：3000-3999（还伞/订单）、9000-9999（系统通用）
>
> **参考文档**：共享雨伞API-总览&公共规范

### 5.1 用户订单列表查询
|| 项目 | 内容 |
|-----|------|
| **接口名称** | 用户订单列表查询 |
| **接口路径** | `/api/v1/orders` |
| **请求方式** | GET |
| **接口描述** | 查询当前登录用户的所有订单列表，支持分页和状态筛选 |
| **权限** | 前端可调用 |
| **登录态** | 需携带Token |

**请求参数**
|| 类型 | 参数名 | 类型 | 是否必传 | 说明 | 关联数据库字段 |
|-----|-------|------|---------|------|---------------|
| Header | Authorization | VARCHAR(255) | 是 | Bearer Token | 关联User.openid |
| 查询参数 | page_num | INT | 是 | 页码，默认1 | 分页参数 |
| 查询参数 | page_size | INT | 是 | 每页条数，默认10 | 分页参数 |
| 查询参数 | status | VARCHAR(20) | 否 | 订单状态筛选（RENTING/RETURNED） | Order.status |

**响应参数**
|| 参数名 | 类型 | 说明 | 关联数据库字段 |
|-------|------|------|---------------|
| code | INT | 状态码 | - |
| msg | VARCHAR(255) | 状态信息 | - |
| data | OBJECT | 分页数据 | - |
| data.total | INT | 总订单数 | - |
| data.pages | INT | 总页数 | - |
| data.page_num | INT | 当前页码 | - |
| data.page_size | INT | 每页条数 | - |
| data.list | ARRAY | 订单列表 | - |
| data.list[].order_id | BIGINT | 订单ID | Order.id |
| data.list[].order_no | VARCHAR(32) | 订单号 | Order.order_no |
| data.list[].umbrella_code | VARCHAR(50) | 雨伞编码 | Umbrella.code |
| data.list[].station_borrow_name | VARCHAR(100) | 借伞站点名称 | Station.name |
| data.list[].station_return_name | VARCHAR(100) | 还伞站点名称 | Station.name |
| data.list[].status | VARCHAR(20) | 订单状态 | Order.status |
| data.list[].started_at | DATETIME | 借伞时间 | Order.started_at |
| data.list[].ended_at | DATETIME | 还伞时间 | Order.ended_at |
| data.list[].is_overdue | BOOLEAN | 是否逾期 | Order.is_overdue |
| data.list[].created_at | DATETIME | 创建时间 | Order.created_at |

**返回示例**
成功响应（200）：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "total": 15,
    "pages": 2,
    "page_num": 1,
    "page_size": 10,
    "list": [
      {
        "order_id": 50001,
        "order_no": "RENT202602050001",
        "umbrella_code": "UMB-001-A01",
        "station_borrow_name": "地铁站A出口",
        "station_return_name": "商场B入口",
        "status": "RETURNED",
        "started_at": "2026-02-05 08:00:00",
        "ended_at": "2026-02-05 18:00:00",
        "is_overdue": false,
        "created_at": "2026-02-05 08:00:01"
      }
    ]
  }
}
```

**业务规则约束**
- 按Order.created_at降序排序（最新订单在前）
- status筛选不传时返回全部状态订单
- station信息需要关联Station表查询站点名称

### 5.2 单个订单详情查询
|| 项目 | 内容 |
|-----|------|
| **接口名称** | 单个订单详情查询 |
| **接口路径** | `/api/v1/orders/{order_id}` |
| **请求方式** | GET |
| **接口描述** | 查询指定订单的完整详细信息，包括借还站点、信用分变化详情等 |
| **权限** | 前端可调用 |
| **登录态** | 需携带Token |

**请求参数**
|| 类型 | 参数名 | 类型 | 是否必传 | 说明 | 关联数据库字段 |
|-----|-------|------|---------|------|---------------|
| Header | Authorization | VARCHAR(255) | 是 | Bearer Token | 关联User.openid |
| 路径参数 | order_id | BIGINT | 是 | 订单ID | Order.id |

**响应参数**
|| 参数名 | 类型 | 说明 | 关联数据库字段 |
|-------|------|------|---------------|
| code | INT | 状态码 | - |
| msg | VARCHAR(255) | 状态信息 | - |
| data | OBJECT | 订单详情 | - |
| data.order_id | BIGINT | 订单ID | Order.id |
| data.order_no | VARCHAR(32) | 订单号 | Order.order_no |
| data.user_id | BIGINT | 用户ID | Order.user_id |
| data.umbrella | OBJECT | 雨伞信息 | - |
| data.umbrella.code | VARCHAR(50) | 雨伞编码 | Umbrella.code |
| data.umbrella.total_rentals | INT | 累计借出次数 | Umbrella.total_rentals |
| data.borrow_station | OBJECT | 借伞站点信息 | - |
| data.borrow_station.station_id | BIGINT | 站点ID | Station.id |
| data.borrow_station.name | VARCHAR(100) | 站点名称 | Station.name |
| data.borrow_station.address | VARCHAR(255) | 站点地址 | Station.address |
| data.return_station | OBJECT | 还伞站点信息 | - |
| data.return_station.station_id | BIGINT | 站点ID | Station.id |
| data.return_station.name | VARCHAR(100) | 站点名称 | Station.name |
| data.return_station.address | VARCHAR(255) | 站点地址 | Station.address |
| data.status | VARCHAR(20) | 订单状态 | Order.status |
| data.started_at | DATETIME | 借伞时间 | Order.started_at |
| data.ended_at | DATETIME | 还伞时间 | Order.ended_at |
| data.duration_hours | DECIMAL(5,1) | 借伞时长（小时） | 计算字段 |
| data.is_overdue | BOOLEAN | 是否逾期 | Order.is_overdue |
| data.overdue_hours | DECIMAL(5,1) | 逾期时长 | Order.overdue_hours |
| data.credit_deducted | BOOLEAN | 信用分是否已扣除 | Order.credit_deducted |
| data.created_at | DATETIME | 创建时间 | Order.created_at |
| data.updated_at | DATETIME | 更新时间 | Order.updated_at |

**返回示例**
成功响应（200）：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "order_id": 50001,
    "order_no": "RENT202602050001",
    "user_id": 10001,
    "umbrella": {
      "code": "UMB-001-A01",
      "total_rentals": 12
    },
    "borrow_station": {
      "station_id": 30001,
      "name": "地铁站A出口",
      "address": "XX市XX区XX路XX号"
    },
    "return_station": {
      "station_id": 30002,
      "name": "商场B入口",
      "address": "XX市XX区XX路XX号"
    },
    "status": "RETURNED",
    "started_at": "2026-02-05 08:00:00",
    "ended_at": "2026-02-05 18:00:00",
    "duration_hours": 10.0,
    "is_overdue": false,
    "overdue_hours": 0,
    "credit_deducted": false,
    "created_at": "2026-02-05 08:00:01",
    "updated_at": "2026-02-05 18:00:02"
  }
}
```

**异常响应示例**
失败响应（3002-订单不存在）：
```json
{
  "code": 3002,
  "msg": "订单不存在",
  "data": null
}
```
失败响应（9005-无权查看订单）：
```json
{
  "code": 9005,
  "msg": "无权查看该订单",
  "data": null
}
```

> **时间格式说明**：响应中 DATETIME 类型字段（如 started_at, ended_at）格式为 `YYYY-MM-DD HH:mm:ss`

**业务规则约束**
- 需验证订单属于当前登录用户，否则返回 HTTP 403（对应业务码9005）
- duration_hours = (ended_at - started_at) / 3600（仅RETURNED订单计算）

### 5.3 获取当前进行中订单
|| 项目 | 内容 |
|-----|------|
| **接口名称** | 获取当前进行中订单 |
| **接口路径** | `/api/v1/orders/current` |
| **请求方式** | GET |
| **接口描述** | 查询当前用户是否有进行中的借伞订单（RENTING状态），用于借伞前判断 |
| **权限** | 前端可调用 |
| **登录态** | 需携带Token |

**请求参数**
|| 类型 | 参数名 | 类型 | 是否必传 | 说明 | 关联数据库字段 |
|-----|-------|------|---------|------|---------------|
| Header | Authorization | VARCHAR(255) | 是 | Bearer Token | 关联User.openid |

**响应参数**
|| 参数名 | 类型 | 说明 | 关联数据库字段 |
|-------|------|------|---------------|
| code | INT | 状态码 | - |
| msg | VARCHAR(255) | 状态信息 | - |
| data | OBJECT | 进行中订单信息（无则为null） | - |
| data.order_id | BIGINT | 订单ID | Order.id |
| data.order_no | VARCHAR(32) | 订单号 | Order.order_no |
| data.umbrella_code | VARCHAR(50) | 雨伞编码 | Umbrella.code |
| data.station_borrow_name | VARCHAR(100) | 借伞站点名称 | Station.name |
| data.started_at | DATETIME | 借伞时间 | Order.started_at |
| data.elapsed_hours | DECIMAL(5,1) | 已借时长（小时） | 计算字段 |

**返回示例**
成功响应（200-有进行中订单）：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "order_id": 50001,
    "order_no": "RENT202602050001",
    "umbrella_code": "UMB-001-A01",
    "station_borrow_name": "地铁站A出口",
    "started_at": "2026-02-05 08:00:00",
    "elapsed_hours": 2.5
  }
}
```

成功响应（200-无进行中订单）：
```json
{
  "code": 200,
  "msg": "success",
  "data": null
}
```

**业务规则约束**
- 查询条件：Order.user_id=当前用户 AND Order.status='RENTING'
- elapsed_hours = (NOW() - Order.started_at) / 3600
- 该接口用于借伞前判断是否有未归还的雨伞

### 5.4 后台定时任务-自动关闭处理
|| 项目 | 内容 |
|-----|------|
| **接口名称** | 后台定时任务-自动关闭处理 |
| **接口路径** | `/api/v1/admin/orders/force-close` |
| **请求方式** | POST |
| **接口描述** | 定时任务调用，扫描超7天未还订单，执行自动关闭闭环：更新订单状态、标记雨伞丢失、扣除用户信用分、冻结用户 |
| **权限** | 定时任务专用（后台定时任务系统调用，前端不调用） |
| **登录态** | 需后台管理员Token |

**请求参数**
|| 类型 | 参数名 | 类型 | 是否必传 | 说明 | 关联数据库字段 |
|-----|-------|------|---------|------|---------------|
| Header | Authorization | VARCHAR(255) | 是 | 后台管理员Bearer Token | 后台管理员认证 |
| 请求体 | dry_run | BOOLEAN | 否 | 试运行模式（不实际执行，仅返回待处理订单列表），默认false | - |

**响应参数**
|| 参数名 | 类型 | 说明 |
|-------|------|------|
| code | INT | 状态码 |
| msg | VARCHAR(255) | 状态信息 |
| data | OBJECT | 处理结果 |
| data.scanned_count | INT | 扫描到的超时订单数 |
| data.processed_count | INT | 实际处理的订单数 |
| data.processed_orders | ARRAY | 已处理订单列表 |
| data.processed_orders[].order_id | BIGINT | 订单ID |
| data.processed_orders[].order_no | VARCHAR(32) | 订单号 |
| data.processed_orders[].user_id | BIGINT | 用户ID |
| data.processed_orders[].umbrella_code | VARCHAR(50) | 雨伞编码 |
| data.processed_orders[].new_score | INT | 处理后信用分 |
| data.processed_orders[].score_change | INT | 扣除的信用分 |
| data.skipped_orders | ARRAY | 跳过的订单列表（已处理过） |
| data.skipped_count | INT | 跳过数量 |
| data.success_count | INT | 成功处理数量 |
| data.error_count | INT | 处理失败数量 |

**返回示例**
成功响应（200-实际执行）：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "scanned_count": 5,
    "processed_count": 3,
    "success_count": 3,
    "error_count": 0,
    "processed_orders": [
      {
        "order_id": 50010,
        "order_no": "RENT202601280001",
        "user_id": 10005,
        "umbrella_code": "UMB-010-J10",
        "new_score": 30,
        "score_change": -50
      }
    ],
    "skipped_orders": [
      {
        "order_id": 50008,
        "order_no": "RENT202601250001",
        "reason": "已执行过自动关闭"
      }
    ],
    "skipped_count": 2
  }
}
```
**业务规则约束**
- 扫描条件：Order.status='RENTING' AND Order.started_at < NOW() - INTERVAL 7 DAY
- 跳过条件：Order.credit_deducted=True（已执行过自动关闭的订单不再处理）
- 数据库操作（单订单独立事务）：
  1. 更新Order记录：status='RETURNED', credit_deducted=True
  2. 更新Umbrella记录：status='LOST'
  3. 更新User记录：credit_score -= 50, credit_level='FROZEN'
- 定时任务配置：建议每1小时执行1次

---

