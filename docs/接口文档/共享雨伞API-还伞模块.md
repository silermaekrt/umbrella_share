
## 文档4：共享雨伞API-还伞模块
> **版本**：V5.0 | **最后更新**：2026-02-10
>
> **基础URL**：https://api.umbrella.example.com
>
> **关联错误码范围**：3000-3999（还伞模块）、9000-9999（系统通用）
>
> **参考文档**：共享雨伞API-总览&公共规范

### 4.1 还伞操作
| 项目 | 内容 |
|-----|------|
| **接口名称** | 还伞操作（核心还伞操作） |
| **接口路径** | `/api/v1/umbrellas/return_` |
| **请求方式** | POST |
| **接口描述** | 用户确认还伞，选择还伞站点，系统判断是否逾期，计算信用分变化，更新订单和雨伞状态 |
| **权限** | 前端可调用 |
| **登录态** | 需携带Token |

**请求参数**
| 类型 | 参数名 | 类型 | 是否必传 | 说明 | 关联数据库字段 |
|-----|-------|------|---------|------|---------------|
| Header | Authorization | VARCHAR(255) | 是 | Bearer Token | 关联User.openid |
| 请求体 | order_id | BIGINT | 是 | 订单ID | Order.id |
| 请求体 | station_return_id | BIGINT | 是 | 还伞站点ID | Order.station_return_id |

**响应参数**
| 参数名 | 类型 | 说明 | 关联数据库字段 |
|-------|------|------|---------------|
| code | INT | 状态码 | - |
| msg | VARCHAR(255) | 状态信息 | - |
| data | OBJECT | 还伞结果信息 | - |
| data.order_id | BIGINT | 订单ID | Order.id |
| data.order_no | VARCHAR(32) | 订单号 | Order.order_no |
| data.started_at | DATETIME | 借伞时间 | Order.started_at |
| data.status | VARCHAR(20) | 订单状态（已更新为RETURNED） | Order.status |
| data.ended_at | DATETIME | 还伞时间 | Order.ended_at |
| data.is_overdue | BOOLEAN | 是否逾期 | Order.is_overdue |
| data.overdue_hours | DECIMAL(5,1) | 逾期时长（小时） | Order.overdue_hours |
| data.credit_change | INT | 信用分变化 | - |
| data.credit_score_after | INT | 还伞后信用分 | User.credit_score |
| data.credit_level_after | VARCHAR(20) | 还伞后信用等级 | User.credit_level |
| data.umbrella_code | VARCHAR(50) | 雨伞编码 | Umbrella.code |
| data.station_return_id | BIGINT | 还伞站点ID | Order.station_return_id |

**返回示例**
成功响应（200-正常还伞）：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "order_id": 50001,
    "order_no": "RENT202602050001",
    "started_at": "2026-02-05 08:00:00",
    "status": "RETURNED",
    "ended_at": "2026-02-05 18:30:00",
    "is_overdue": false,
    "overdue_hours": 0,
    "credit_change": 1,
    "credit_score_after": 86,
    "credit_level_after": "NORMAL",
    "umbrella_code": "UMB-001-A01",
    "station_return_id": 30002
  }
}
```
成功响应（200-逾期>24h）：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "order_id": 50003,
    "order_no": "RENT202602010001",
    "started_at": "2026-02-01 08:00:00",
    "status": "RETURNED",
    "ended_at": "2026-02-05 10:30:00",
    "is_overdue": true,
    "overdue_hours": 98.5,
    "credit_change": -20,
    "credit_score_after": 65,
    "credit_level_after": "WARNING",
    "umbrella_code": "UMB-003-C03",
    "station_return_id": 30002
  }
}
```

**异常响应示例**
失败响应（3004-订单非RENTING状态）：
```json
{
  "code": 3004,
  "msg": "订单非RENTING状态，无法还伞",
  "data": null
}
```
失败响应（3005-订单不存在）：
```json
{
  "code": 3005,
  "msg": "订单不存在",
  "data": null
}
```
失败响应（4003-站点不存在）：
```json
{
  "code": 4003,
  "msg": "站点不存在或已禁用",
  "data": null
}
```
失败响应（9003-未登录）：
```json
{
  "code": 9003,
  "msg": "未登录或token已过期",
  "data": null
}
```

> **时间格式说明**：响应中 DATETIME 类型字段（如 started_at, ended_at）格式为 `YYYY-MM-DD HH:mm:ss`

**业务规则约束**
- 前置校验：order_id对应的订单必须属于当前用户且status='RENTING'
- 逾期判断逻辑：
  - 计算方式：overdue_hours = (NOW() - Order.started_at) / 3600
  - 逾期≤24小时：is_overdue=true，信用分-5
  - 逾期>24小时：is_overdue=true，信用分-20
- 数据库操作（同一事务）：
  1. 更新Order记录：status='RETURNED', ended_at=NOW(), is_overdue=计算值, overdue_hours=计算值
  2. 更新Umbrella记录：status='AVAILABLE', station_id=还伞站点ID
  3. 触发信用分计算：按时归还+1；第3/6次连续归还额外+3；连续10次按时归还额外+5
  4. 更新User记录：total_returns += 1, consecutive_returns += 1, credit_score=计算值, credit_level=重新计算
- 信用分封顶：最高不超过150分

### 4.2 还伞结果查询
| 项目 | 内容 |
|-----|------|
| **接口名称** | 还伞结果查询 |
| **接口路径** | `/api/v1/umbrellas/return_/result` |
| **请求方式** | GET |
| **接口描述** | 用户还伞后查询还伞结果详情，包括订单信息、信用分变化、等级变化等 |
| **权限** | 前端可调用 |
| **登录态** | 需携带Token |

**请求参数**
| 类型 | 参数名 | 类型 | 是否必传 | 说明 | 关联数据库字段 |
|-----|-------|------|---------|------|---------------|
| Header | Authorization | VARCHAR(255) | 是 | Bearer Token | 关联User.openid |
| 查询参数 | order_id | BIGINT | 是 | 订单ID | Order.id |

**响应参数**
| 参数名 | 类型 | 说明 |
|-------|------|------|
| code | INT | 状态码 |
| msg | VARCHAR(255) | 状态信息 |
| data | OBJECT | 还伞结果详情 |
| data.order | OBJECT | 订单信息 |
| data.order.order_id | BIGINT | 订单ID |
| data.order.order_no | VARCHAR(32) | 订单号 |
| data.order.borrow_station | VARCHAR(100) | 借伞站点名称 |
| data.order.return_station | VARCHAR(100) | 还伞站点名称 |
| data.order.started_at | DATETIME | 借伞时间 |
| data.order.ended_at | DATETIME | 还伞时间 |
| data.order.duration_hours | DECIMAL(5,1) | 借伞时长（小时） |
| data.order.is_overdue | BOOLEAN | 是否逾期 |
| data.order.overdue_hours | DECIMAL(5,1) | 逾期时长 |
| data.credit | OBJECT | 信用分信息 |
| data.credit.credit_before | INT | 还伞前信用分 |
| data.credit.credit_after | INT | 还伞后信用分 |
| data.credit.change_amount | INT | 信用分变化 |
| data.credit.level_before | VARCHAR(20) | 还伞前等级 |
| data.credit.level_after | VARCHAR(20) | 还伞后等级 |
| data.credit.change_reason | VARCHAR(255) | 信用分变化原因说明 |

**返回示例**
成功响应（200）：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "order": {
      "order_id": 50001,
      "order_no": "RENT202602050001",
      "borrow_station": "地铁站A出口",
      "return_station": "商场B入口",
      "started_at": "2026-02-05 08:00:00",
      "ended_at": "2026-02-05 18:00:00",
      "duration_hours": 10.0,
      "is_overdue": false,
      "overdue_hours": 0
    },
    "credit": {
      "credit_before": 85,
      "credit_after": 86,
      "change_amount": 1,
      "level_before": "NORMAL",
      "level_after": "NORMAL",
      "change_reason": "按时归还，信用分+1"
    }
  }
}
```

**业务规则约束**
- 该接口用于还伞成功后展示详情，调用时需验证订单属于当前用户
- change_reason根据实际信用分变化生成对应文案

---
