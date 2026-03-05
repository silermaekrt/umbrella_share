
## 文档X：共享雨伞API-信用分模块
> **版本**：V5.0 | **最后更新**：2026-02-10
>
> **基础URL**：https://api.umbrella.example.com
>
> **关联错误码范围**：1000-1999（用户模块）、6000-6999（信用分模块）、9000-9999（系统通用）
>
> **参考文档**：共享雨伞API-总览&公共规范、共享雨伞API-用户模块

---

## 模块说明

信用分模块用于管理用户的信用分体系，包含信用分变动记录等功能。

**说明**：`/api/v1/user/credit` 接口已在用户模块2.3节详细描述，本模块仅记录信用分变动记录查询接口。

**信用等级说明：**
| 等级 | 分值范围 | 说明 |
|------|----------|------|
| EXCELLENT | 120-150 | 信用极好 |
| GOOD | 100-119 | 信用良好 |
| NORMAL | 80-99 | 信用一般 |
| WARNING | 60-79 | 信用警告 |
| FROZEN | 0-59 | 信用冻结 |

**信用分变动规则：**
| 变动类型 | 变动分数 | 说明 |
|----------|----------|------|
| RETURN_ON_TIME | +1 | 按时归还 |
| RETURN_MILESTONE_3 | +3 | 第3次连续归还 |
| RETURN_MILESTONE_6 | +3 | 第6次连续归还 |
| RETURN_10_CONSECUTIVE | +5 | 连续10次归还 |
| OVERDUE_NORMAL | -5 | 普通逾期 |
| OVERDUE_MALICIOUS | -20 | 恶意逾期 |
| AUTO_CLOSE_7D | -50 | 超7天未还 |
| REPORT_APPROVED | +10 | 报修奖励 |

---

### 信用分模块接口清单

| 序号 | 接口名称 | 接口路径 | 请求方式 | 说明 |
|------|----------|----------|----------|------|
| 1 | 信用分变动记录列表 | `/api/v1/credits/logs` | GET | 分页查询信用分变动记录 |

---

### 3.1 信用分变动记录列表
| 项目 | 内容 |
|-----|------|
| **接口名称** | 信用分变动记录列表 |
| **接口路径** | `/api/v1/credits/logs` |
| **请求方式** | GET |
| **接口描述** | 分页查询当前用户的信用分变动记录，支持按变动类型筛选 |
| **权限** | 前端可调用 |
| **登录态** | 需携带Token |

**请求参数**
| 类型 | 参数名 | 类型 | 是否必传 | 说明 | 关联数据库字段 |
|-----|-------|------|---------|------|----------------|
| Header | Authorization | VARCHAR(255) | 是 | Bearer Token | 关联User.openid |
| Query | page | INT | 否 | 页码，默认1 | - |
| Query | page_size | INT | 否 | 每页数量，默认20 | - |
| Query | change_type | VARCHAR(30) | 否 | 变动类型筛选 | CreditLog.change_type |

**变动类型（change_type）筛选枚举值：**
| 枚举值 | 说明 |
|--------|------|
| RETURN_ON_TIME | 按时归还 |
| RETURN_MILESTONE_3 | 第3次连续归还 |
| RETURN_MILESTONE_6 | 第6次连续归还 |
| RETURN_10_CONSECUTIVE | 连续10次归还 |
| OVERDUE_NORMAL | 普通逾期 |
| OVERDUE_MALICIOUS | 恶意逾期 |
| AUTO_CLOSE_7D | 超7天未还 |
| REPORT_APPROVED | 报修奖励 |

**响应参数**
| 参数名 | 类型 | 说明 | 关联数据库字段 |
|-------|------|------|----------------|
| code | INT | 状态码 | - |
| msg | VARCHAR(255) | 状态信息 | - |
| data | OBJECT | 分页结果对象 | - |
| data.total | INT | 总记录数 | - |
| data.page | INT | 当前页码 | - |
| data.page_size | INT | 每页数量 | - |
| data.logs | ARRAY | 变动记录列表 | - |
| data.logs[].id | BIGINT | 记录ID | CreditLog.id |
| data.logs[].change_type | VARCHAR(30) | 变动类型 | CreditLog.change_type |
| data.logs[].change_type_display | VARCHAR(30) | 变动类型（中文） | - |
| data.logs[].change_amount | INT | 变动分数 | CreditLog.change_amount |
| data.logs[].before_score | INT | 变动前分数 | CreditLog.before_score |
| data.logs[].after_score | INT | 变动后分数 | CreditLog.after_score |
| data.logs[].related_id | BIGINT | 关联业务ID | CreditLog.related_id |
| data.logs[].related_type | VARCHAR(20) | 关联业务类型 | CreditLog.related_type |
| data.logs[].created_at | DATETIME | 创建时间 | CreditLog.created_at |

**关联业务类型（related_type）说明：**
| 类型值 | 说明 |
|--------|------|
| ORDER | 关联订单 |
| REPORT | 关联报修单 |

**返回示例**
成功响应（200）：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "total": 100,
    "page": 1,
    "page_size": 20,
    "logs": [
      {
        "id": 1001,
        "change_type": "REPORT_APPROVED",
        "change_type_display": "报修奖励",
        "change_amount": 10,
        "before_score": 75,
        "after_score": 85,
        "related_id": 1001,
        "related_type": "REPORT",
        "created_at": "2026-02-08 18:00:00"
      },
      {
        "id": 1002,
        "change_type": "RETURN_ON_TIME",
        "change_type_display": "按时归还",
        "change_amount": 1,
        "before_score": 74,
        "after_score": 75,
        "related_id": 789,
        "related_type": "ORDER",
        "created_at": "2026-02-07 10:30:00"
      },
      {
        "id": 1003,
        "change_type": "OVERDUE_NORMAL",
        "change_type_display": "普通逾期",
        "change_amount": -5,
        "before_score": 79,
        "after_score": 74,
        "related_id": 788,
        "related_type": "ORDER",
        "created_at": "2026-02-05 20:00:00"
      }
    ]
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
失败响应（6001-无效的变动类型）：
```json
{
  "code": 6001,
  "msg": "不支持的变动类型筛选",
  "data": null
}
```

> **时间格式说明**：响应中 DATETIME 类型字段（如 created_at）格式为 `YYYY-MM-DD HH:mm:ss`

**业务规则约束**
- 按 created_at 降序排列（最新的排在前面）
- change_type 为空时返回所有类型的记录
- change_type 非空时仅返回该类型的记录
- related_id 和 related_type 用于关联具体的订单或报修单
- 分页参数 page 和 page_size 超出合理范围时使用默认值

---

### 附录A：信用等级枚举

| 枚举值 | 分值范围 | 说明 |
|--------|----------|------|
| EXCELLENT | 120-150 | 信用极好 |
| GOOD | 100-119 | 信用良好 |
| NORMAL | 80-99 | 信用一般 |
| WARNING | 60-79 | 信用警告 |
| FROZEN | 0-59 | 信用冻结 |

### 附录B：信用分变动类型枚举

| 枚举值 | 变动分数 | 说明 | 关联类型 |
|--------|----------|------|----------|
| RETURN_ON_TIME | +1 | 按时归还 | ORDER |
| RETURN_MILESTONE_3 | +3 | 第3次连续归还 | ORDER |
| RETURN_MILESTONE_6 | +3 | 第6次连续归还 | ORDER |
| RETURN_10_CONSECUTIVE | +5 | 连续10次归还 | ORDER |
| OVERDUE_NORMAL | -5 | 普通逾期 | ORDER |
| OVERDUE_MALICIOUS | -20 | 恶意逾期 | ORDER |
| AUTO_CLOSE_7D | -50 | 超7天未还 | ORDER |
| REPORT_APPROVED | +10 | 报修奖励 | REPORT |

### 附录C：错误码汇总

| 错误码 | 说明 |
|--------|------|
| 1001 | 用户OpenID为空 |
| 1002 | 用户不存在 |
| 1003 | 用户信用分已被冻结 |
| 6001 | 不支持的变动类型筛选 |
| 9001 | 参数错误 |
| 9003 | 未登录或token已过期 |

### 附录D：关联业务查询说明

根据 `related_type` 和 `related_id` 可查询关联的业务详情：

| related_type | related_id | 查询接口 |
|--------------|------------|----------|
| ORDER | 订单ID | `GET /api/v1/orders/{id}` |
| REPORT | 报修单ID | `GET /api/v1/reports/{id}` |

---
