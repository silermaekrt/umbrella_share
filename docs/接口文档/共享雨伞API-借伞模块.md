
## 文档3：共享雨伞API-借伞模块
> **版本**：V5.0 | **最后更新**：2026-02-06
>
> **基础URL**：https://api.umbrella.example.com
>
> **关联错误码范围**：2000-2999（借伞模块）、9000-9999（系统通用）
>
> **参考文档**：共享雨伞API-总览&公共规范

### 3.1 借伞前校验
|| 项目 | 内容 |
|-----|------|
| **接口名称** | 借伞前校验 |
| **接口路径** | `/api/v1/umbrellas/borrow/check` |
| **请求方式** | GET |
| **接口描述** | 用户点击借伞前进行前置条件校验，包括信用分检查、进行中订单检查，返回是否可借伞及原因 |
| **权限** | 前端可调用 |
| **登录态** | 需携带Token |

**请求参数**
|| 类型 | 参数名 | 类型 | 是否必传 | 说明 | 关联数据库字段 |
|-----|-------|------|---------|------|---------------|
| Header | Authorization | VARCHAR(255) | 是 | Bearer Token | 关联User.openid |

**响应参数**
|| 参数名 | 类型 | 说明 |
|-------|------|------|
| code | INT | 状态码 |
| msg | VARCHAR(255) | 状态信息 |
| data | OBJECT | 校验结果 |
| data.can_borrow | BOOLEAN | 是否可借伞 |
| data.reasons | ARRAY | 不可借原因列表（可借时为空） |
| data.user_credit | OBJECT | 用户信用信息 |
| data.user_credit.score | INT | 当前信用分 |
| data.user_credit.level | VARCHAR(20) | 信用等级 |
| data.active_order | OBJECT | 进行中订单信息（无则为null） |
| data.active_order.order_id | BIGINT | 订单ID |
| data.active_order.started_at | DATETIME | 借伞时间 |
| data.active_order.umbrella_code | VARCHAR(50) | 雨伞编码 |
| data.active_order.station_borrow_name | VARCHAR(100) | 借伞站点名称 |

**返回示例**
成功响应（200-可借）：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "can_borrow": true,
    "reasons": [],
    "user_credit": {
      "score": 85,
      "level": "NORMAL"
    },
    "active_order": null
  }
}
```
成功响应（200-不可借）：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "can_borrow": false,
    "reasons": ["存在进行中的借伞订单，请先归还后再借"],
    "user_credit": {
      "score": 85,
      "level": "NORMAL"
    },
    "active_order": {
      "order_id": 50001,
      "started_at": "2026-02-05 08:30:00",
      "umbrella_code": "UMB-001-A01",
      "station_borrow_name": "地铁站A出口"
    }
  }
}
```

**异常响应示例**
失败响应（9003-未登录）：
```json
{
  "code": 9003,
  "msg": "未登录或token已过期",
  "data": null
}
```

**业务规则约束**
- 校验条件1（信用分）：User.credit_score >= 60 AND User.credit_level != 'FROZEN'
- 校验条件2（进行中订单）：Order.user_id=当前用户 AND Order.status='RENTING'，有数据则禁止借伞
- 校验失败返回原因数组，前端根据原因显示对应提示

> **时间格式说明**：响应中 DATETIME 类型字段（如 started_at）格式为 `YYYY-MM-DD HH:mm:ss`

### 3.2 创建借伞订单
|| 项目 | 内容 |
|-----|------|
| **接口名称** | 创建借伞订单（核心借伞操作） |
| **接口路径** | `/api/v1/umbrellas/borrow` |
| **请求方式** | POST |
| **接口描述** | 用户确认借伞，创建借伞订单，更新雨伞状态为已借出，记录用户借伞信息 |
| **权限** | 前端可调用 |
| **登录态** | 需携带Token |

**请求参数**
|| 类型 | 参数名 | 类型 | 是否必传 | 说明 | 关联数据库字段 |
|-----|-------|------|---------|------|---------------|
| Header | Authorization | VARCHAR(255) | 是 | Bearer Token | 关联User.openid |
| 请求体 | umbrella_code | VARCHAR(50) | 是 | 雨伞编码（二维码扫描结果） | Umbrella.code |
| 请求体 | station_borrow_id | BIGINT | 是 | 借伞站点ID | Order.station_borrow_id |

**响应参数**
|| 参数名 | 类型 | 说明 | 关联数据库字段 |
|-------|------|------|---------------|
| code | INT | 状态码 | - |
| msg | VARCHAR(255) | 状态信息 | - |
| data | OBJECT | 订单信息 | - |
| data.order_id | BIGINT | 订单ID | Order.id |
| data.order_no | VARCHAR(32) | 订单号 | Order.order_no |
| data.umbrella_code | VARCHAR(50) | 雨伞编码 | Umbrella.code |
| data.station_borrow_id | BIGINT | 借伞站点ID | Order.station_borrow_id |
| data.started_at | DATETIME | 借伞时间 | Order.started_at |
| data.status | VARCHAR(20) | 订单状态 | Order.status |

**返回示例**
成功响应（200）：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "order_id": 50001,
    "order_no": "RENT202602050001",
    "umbrella_code": "UMB-001-A01",
    "station_borrow_id": 30001,
    "started_at": "2026-02-05 10:30:00",
    "status": "RENTING"
  }
}
```

**异常响应示例**
失败响应（1003-信用分冻结）：
```json
{
  "code": 1003,
  "msg": "您的信用等级已被冻结，禁止借伞",
  "data": null
}
```
失败响应（2001-信用分不足）：
```json
{
  "code": 2001,
  "msg": "信用分低于60分，禁止借伞",
  "data": null
}
```
失败响应（2002-存在进行中的订单）：
```json
{
  "code": 2002,
  "msg": "您有尚未归还的雨伞，请先归还后再借",
  "data": null
}
```
失败响应（3001-存在进行中的订单）：
```json
{
  "code": 3001,
  "msg": "存在进行中的订单，无法重复创建",
  "data": null
}
```
失败响应（4001-雨伞不存在）：
```json
{
  "code": 4001,
  "msg": "雨伞不存在",
  "data": null
}
```
失败响应（4002-雨伞已借出）：
```json
{
  "code": 4002,
  "msg": "该雨伞已被借出，无法重复借伞",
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
失败响应（4004-雨伞已丢失）：
```json
{
  "code": 4004,
  "msg": "该雨伞已标记丢失，无法借伞",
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

> **时间格式说明**：响应中 DATETIME 类型字段（如 started_at）格式为 `YYYY-MM-DD HH:mm:ss`

**业务规则约束**
- 前置校验：调用前必须先调用借伞前校验接口，确认can_borrow=true
- 数据库操作（同一事务）：
  1. 创建Order记录：status='RENTING', started_at=NOW()
  2. 更新Umbrella记录：status='BORROWED', station_id=NULL（雨伞不再属于任何站点）
  3. 更新User记录：total_rentals += 1, last_order_id=新订单ID
- 订单号生成规则：格式=RENT{YYYYMMDD}{序号}，如RENT202602050001
- 事务要求：以上操作需在同一个数据库事务中完成，保证数据一致性

---
