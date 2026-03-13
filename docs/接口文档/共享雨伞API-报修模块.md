
## 文档X：共享雨伞API-报修模块
> **版本**：V5.1 | **最后更新**：2026-02-21
>
> **基础URL**：https://api.umbrella.example.com
>
> **关联错误码范围**：5000-5999（报修模块）、9000-9999（系统通用）
>
> **参考文档**：共享雨伞API-总览&公共规范

---

### 模块说明

报修模块用于用户反馈雨伞损坏情况，审核通过后可获得 **+10 信用分** 奖励。

**核心规则：**
- 报修审核通过：用户信用分 **+10分**，雨伞状态变更为 `MAINTENANCE`
- 报修审核拒绝：无信用分变动
- 每位用户每把雨伞只能提交一次报修申请

---

### 报修模块接口清单

| 序号 | 接口名称 | 接口路径 | 请求方式 | 说明 |
|------|----------|----------|----------|------|
| 1 | 报修列表查询 | `/api/v1/reports` | GET | 查询当前用户的报修列表 |
| 2 | 报修详情查询 | `/api/v1/reports/{id}` | GET | 查询指定报修详情 |
| 3 | 创建报修 | `/api/v1/reports` | POST | 用户提交报修申请 |
| 4 | 更新报修 | `/api/v1/reports/{id}` | PUT | 更新报修信息 |
| 5 | 删除报修 | `/api/v1/reports/{id}` | DELETE | 删除报修单 |
| 6 | 关联订单列表 | `/api/v1/reports/orders` | GET | 获取可关联的已归还订单 |
| 7 | 上传报修图片 | `/api/v1/reports/images/upload` | POST | 上传报修现场照片（最多3张） |

---

### 3.1 报修列表查询
| 项目 | 内容 |
|-----|------|
| **接口名称** | 报修列表查询 |
| **接口路径** | `/api/v1/reports` |
| **请求方式** | GET |
| **接口描述** | 查询当前用户的报修列表，支持分页 |
| **权限** | 前端可调用 |
| **登录态** | 需携带Token |

**请求参数**
| 类型 | 参数名 | 类型 | 是否必传 | 说明 | 关联数据库字段 |
|-----|-------|------|---------|------|---------------|
| Header | Authorization | VARCHAR(255) | 是 | Bearer Token | 关联User.openid |
| 查询参数 | page_num | INT | 否 | 页码，默认1 | 分页参数 |
| 查询参数 | page_size | INT | 否 | 每页条数，默认10 | 分页参数 |

**响应参数**
| 参数名 | 类型 | 说明 | 关联数据库字段 |
|-------|------|------|---------------|
| code | INT | 状态码 | - |
| msg | VARCHAR(255) | 状态信息 | - |
| data | OBJECT | 分页数据 | - |
| data.total | INT | 总记录数 | - |
| data.results | ARRAY | 报修列表 | - |
| data.results[].id | BIGINT | 报修ID | Report.id |
| data.results[].report_no | VARCHAR(32) | 报修单号 | Report.report_no |
| data.results[].status | VARCHAR(20) | 报修状态 | Report.status |
| data.results[].damage_type | VARCHAR(20) | 损坏类型 | Report.damage_type |
| data.results[].description | TEXT | 损坏描述 | Report.description |
| data.results[].umbrella_code | VARCHAR(50) | 雨伞编码 | Umbrella.code |
| data.results[].created_at | DATETIME | 创建时间 | Report.created_at |
| data.results[].updated_at | DATETIME | 更新时间 | Report.updated_at |

**返回示例**
成功响应（200）：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "count": 5,
    "next": null,
    "previous": null,
    "results": [
      {
        "id": 1001,
        "report_no": "RPT202602080001",
        "status": "PENDING",
        "damage_type": "UMBRELLA_SURFACE",
        "description": "伞面有破洞",
        "umbrella_code": "UMB-001-A01",
        "created_at": "2026-02-08 15:30:00",
        "updated_at": "2026-02-08 15:30:00"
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

>**时间格式说明**：响应中 DATETIME 类型字段格式为 `YYYY-MM-DD HH:mm:ss`

**业务规则约束**
- 仅返回当前用户提交的报修记录
- 按 created_at 降序排列（最新在前）
- 支持分页，page_num 和 page_size 为可选参数

---

### 3.2 报修详情查询
| 项目 | 内容 |
|-----|------|
| **接口名称** | 报修详情查询 |
| **接口路径** | `/api/v1/reports/{id}` |
| **请求方式** | GET |
| **接口描述** | 查询指定报修的详细信息 |
| **权限** | 前端可调用 |
| **登录态** | 需携带Token |

**请求参数**
| 类型 | 参数名 | 类型 | 是否必传 | 说明 | 关联数据库字段 |
|-----|-------|------|---------|------|---------------|
| Header | Authorization | VARCHAR(255) | 是 | Bearer Token | 关联User.openid |
| 路径参数 | id | BIGINT | 是 | 报修ID | Report.id |

**响应参数**
| 参数名 | 类型 | 说明 | 关联数据库字段 |
|-------|------|------|---------------|
| code | INT | 状态码 | - |
| msg | VARCHAR(255) | 状态信息 | - |
| data | OBJECT | 报修详情 | - |
| data.id | BIGINT | 报修ID | Report.id |
| data.report_no | VARCHAR(32) | 报修单号 | Report.report_no |
| data.status | VARCHAR(20) | 报修状态 | Report.status |
| data.damage_type | VARCHAR(20) | 损坏类型 | Report.damage_type |
| data.description | TEXT | 损坏描述 | Report.description |
| data.images | ARRAY | 现场照片URL数组 | Report.images |
| data.umbrella_code | VARCHAR(50) | 雨伞编码 | Umbrella.code |
| data.order_id | BIGINT | 关联订单ID | Report.order_id |
| data.reviewer | VARCHAR(50) | 审核人 | Report.reviewer |
| data.review_comment | TEXT | 审核意见 | Report.review_comment |
| data.created_at | DATETIME | 创建时间 | Report.created_at |
| data.updated_at | DATETIME | 更新时间 | Report.updated_at |

**返回示例**
成功响应（200）：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "id": 1001,
    "report_no": "RPT202602080001",
    "status": "APPROVED",
    "damage_type": "UMBRELLA_SURFACE",
    "description": "伞面有破洞",
    "images": [
      "https://api.example.com/media/reports/2026/02/abc123.jpg"
    ],
    "umbrella_code": "UMB-001-A01",
    "order_id": 50001,
    "reviewer": "admin",
    "review_comment": "情况属实，已通过",
    "created_at": "2026-02-08 15:30:00",
    "updated_at": "2026-02-09 10:00:00"
  }
}
```

**异常响应示例**
失败响应（5001-报修不存在）：
```json
{
  "code": 5001,
  "msg": "报修不存在",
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

>**时间格式说明**：响应中 DATETIME 类型字段格式为 `YYYY-MM-DD HH:mm:ss`

**业务规则约束**
- 需验证报修属于当前登录用户，否则返回 404
- reviewer、review_comment 仅在 status 为 APPROVED 或 REJECTED 时有值

---

### 3.3 创建报修
||| 项目 | 内容 |
|-----|------|
|| **接口名称** | 创建报修 |
|| **接口路径** | `/api/v1/reports` |
|| **请求方式** | POST |
|| **接口描述** | 用户提交报修申请，关联已归还的订单，填写损坏类型和描述，可上传现场照片 |
|| **权限** | 前端可调用 |
|| **登录态** | 需携带Token |

**请求参数**
||| 类型 | 参数名 | 类型 | 是否必传 | 说明 | 关联数据库字段 |
|-----|-------|------|---------|------|---------------|----------------|
|| Header | Authorization | VARCHAR(255) | 是 | Bearer Token | 关联User.openid |
|| 请求体 | order_id | BIGINT | 否 | 关联订单ID | Report.order_id |
|| 请求体 | umbrella_code | VARCHAR(50) | 是 | 雨伞编码 | Report.umbrella_id |
|| 请求体 | damage_type | VARCHAR(20) | 是 | 损坏类型 | Report.damage_type |
|| 请求体 | description | TEXT | 是 | 损坏描述 | Report.description |
|| 请求体 | images | ARRAY | 否 | 现场照片URL数组（最多3张） | Report.images |

**损坏类型（damage_type）枚举值：**
| 枚举值 | 说明 |
|--------|------|
| UMBRELLA_SURFACE | 伞面破损 |
| UMBRELLA_BONE | 伞骨断裂 |
| UMBRELLA_HANDLE | 伞柄损坏 |
| OTHER | 其他 |

**响应参数**
||| 参数名 | 类型 | 说明 | 关联数据库字段 |
|-------|------|------|---------------|----------------|
|| code | INT | 状态码 | - |
|| msg | VARCHAR(255) | 状态信息 | - |
|| data | OBJECT | 报修信息 | - |
|| data.report_id | BIGINT | 报修单ID | Report.id |
|| data.report_no | VARCHAR(32) | 报修单号 | Report.report_no |
|| data.status | VARCHAR(20) | 报修状态 | Report.status |
|| data.created_at | DATETIME | 创建时间 | Report.created_at |
|| data.tip | VARCHAR(255) | 提示信息 | - |

**返回示例**
成功响应（200）：
```json
{
  "code": 200,
  "msg": "提交成功",
  "data": {
    "report_id": 1001,
    "report_no": "RPT202602080001",
    "status": "PENDING",
    "created_at": "2026-02-08 15:30:00",
    "tip": "报修审核通过后，将获得 +10 信用分奖励"
  }
}
```

**异常响应示例**
失败响应（9001-参数错误）：
```json
{
  "code": 9001,
  "msg": "参数错误：损坏描述不能为空",
  "data": null
}
```
失败响应（5001-订单不存在或不属于当前用户）：
```json
{
  "code": 5001,
  "msg": "订单不存在或不属于当前用户",
  "data": null
}
```
失败响应（5002-雨伞不存在）：
```json
{
  "code": 5002,
  "msg": "雨伞不存在",
  "data": null
}
```
失败响应（5003-该雨伞已报修）：
```json
{
  "code": 5003,
  "msg": "该雨伞已有待审核的报修申请，请勿重复提交",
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

> **时间格式说明**：响应中 DATETIME 类型字段（如 created_at）格式为 `YYYY-MM-DD HH:mm:ss`

**业务规则约束**
- 必填字段：umbrella_code、damage_type、description
- damage_type 必须为枚举中的有效值
- images 数组最多包含3个URL元素
- 同一用户对同一雨伞只能有一笔待审核的报修单
- 报修单号生成规则：格式=RPT{YYYYMMDD}{序号}，如 RPT202602080001
- 关联订单必须满足：status='RETURNED' 且属于当前用户

---

### 3.4 关联订单列表
||| 项目 | 内容 |
|-----|------|
|| **接口名称** | 关联订单列表 |
|| **接口路径** | `/api/v1/reports/orders` |
|| **请求方式** | GET |
|| **接口描述** | 获取当前用户可关联的已归还订单列表，用于报修时选择关联订单 |
|| **权限** | 前端可调用 |
|| **登录态** | 需携带Token |

**请求参数**
||| 类型 | 参数名 | 类型 | 是否必传 | 说明 | 关联数据库字段 |
|-----|-------|------|---------|------|---------------|----------------|
|| Header | Authorization | VARCHAR(255) | 是 | Bearer Token | 关联User.openid |

**响应参数**
||| 参数名 | 类型 | 说明 | 关联数据库字段 |
|-------|------|------|---------------|----------------|
|| code | INT | 状态码 | - |
|| msg | VARCHAR(255) | 状态信息 | - |
|| data | ARRAY | 订单列表 | - |
|| data[].order_id | BIGINT | 订单ID | Order.id |
|| data[].order_no | VARCHAR(32) | 订单号 | Order.order_no |
|| data[].umbrella_code | VARCHAR(50) | 雨伞编码 | Umbrella.code |
|| data[].ended_at | DATETIME | 归还时间 | Order.ended_at |
|| data[].station_return_name | VARCHAR(100) | 还伞站点名称 | Station.name |

**返回示例**
成功响应（200）：
```json
{
  "code": 200,
  "msg": "success",
  "data": [
    {
      "order_id": 789,
      "order_no": "RENT202602080001",
      "umbrella_code": "00000001",
      "ended_at": "2026-02-08 10:00:00",
      "station_return_name": "A站点"
    },
    {
      "order_id": 788,
      "order_no": "RENT202602070001",
      "umbrella_code": "00000002",
      "ended_at": "2026-02-07 18:30:00",
      "station_return_name": "B站点"
    }
  ]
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

> **时间格式说明**：响应中 DATETIME 类型字段（如 ended_at）格式为 `YYYY-MM-DD HH:mm:ss`

**业务规则约束**
- 仅返回 status='RETURNED' 的订单
- 按 ended_at 降序排列（最新的排在前面）
- 关联的雨伞必须存在且可查询

---

### 3.5 上传报修图片
||| 项目 | 内容 |
|-----|------|
|| **接口名称** | 上传报修图片 |
|| **接口路径** | `/api/v1/reports/images/upload` |
|| **请求方式** | POST |
|| **接口描述** | 上传报修现场照片，支持 jpg/png 格式，单张最大 5MB，最多可上传3张 |
|| **权限** | 前端可调用 |
|| **登录态** | 需携带Token |

**请求参数**
||| 类型 | 参数名 | 类型 | 是否必传 | 说明 |
|-----|-------|------|---------|------|---------------|
|| Header | Authorization | VARCHAR(255) | 是 | Bearer Token |
|| 请求体 | image | File | 是 | 图片文件（multipart/form-data） |

**响应参数**
||| 参数名 | 类型 | 说明 |
|-------|------|------|---------------|
|| code | INT | 状态码 |
|| msg | VARCHAR(255) | 状态信息 |
|| data | OBJECT | 图片信息 |
|| data.url | VARCHAR(255) | 上传后的图片访问URL |

**返回示例**
成功响应（200）：
```json
{
  "code": 200,
  "msg": "上传成功",
  "data": {
    "url": "https://cdn.example.com/media/reports/2026/02/abc12345.jpg"
  }
}
```

**异常响应示例**
失败响应（9001-未上传图片）：
```json
{
  "code": 9001,
  "msg": "请选择要上传的图片",
  "data": null
}
```
失败响应（5004-不支持的图片格式）：
```json
{
  "code": 5004,
  "msg": "不支持的图片格式，请上传 jpg 或 png 格式",
  "data": null
}
```
失败响应（5005-图片大小超限）：
```json
{
  "code": 5005,
  "msg": "图片大小不能超过 5MB",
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

**业务规则约束**
- 支持的图片格式：jpg、jpeg、png
- 单张图片大小限制：最大 5MB
- 最多可上传 3 张图片
- 图片存储路径：MEDIA_ROOT/reports/{year}/{month}/
- 文件名生成规则：uuidhex 前8位 + 扩展名

---

### 3.6 更新报修
| 项目 | 内容 |
|-----|------|
| **接口名称** | 更新报修 |
| **接口路径** | `/api/v1/reports/{id}` |
| **请求方式** | PUT |
| **接口描述** | 更新报修信息（仅限待审核状态的报修） |
| **权限** | 前端可调用 |
| **登录态** | 需携带Token |

>**说明**：仅 PENDING 状态的报修可更新，审核中或已审核的报修不可修改。

**请求参数**
| 类型 | 参数名 | 类型 | 是否必传 | 说明 | 关联数据库字段 |
|-----|-------|------|---------|------|---------------|
| Header | Authorization | VARCHAR(255) | 是 | Bearer Token | 关联User.openid |
| 路径参数 | id | BIGINT | 是 | 报修ID | Report.id |
| 请求体 | damage_type | VARCHAR(20) | 是 | 损坏类型 | Report.damage_type |
| 请求体 | description | TEXT | 是 | 损坏描述 | Report.description |
| 请求体 | images | ARRAY | 否 | 现场照片URL数组（最多3张） | Report.images |

**损坏类型（damage_type）枚举值：**
| 枚举值 | 说明 |
|--------|------|
| UMBRELLA_SURFACE | 伞面破损 |
| UMBRELLA_BONE | 伞骨断裂 |
| UMBRELLA_HANDLE | 伞柄损坏 |
| OTHER | 其他 |

**响应参数**
| 参数名 | 类型 | 说明 | 关联数据库字段 |
|-------|------|------|---------------|
| code | INT | 状态码 | - |
| msg | VARCHAR(255) | 状态信息 | - |
| data | OBJECT | 更新后的报修信息 | - |
| data.id | BIGINT | 报修ID | Report.id |
| data.report_no | VARCHAR(32) | 报修单号 | Report.report_no |
| data.status | VARCHAR(20) | 报修状态 | Report.status |
| data.damage_type | VARCHAR(20) | 损坏类型 | Report.damage_type |
| data.description | TEXT | 损坏描述 | Report.description |
| data.updated_at | DATETIME | 更新时间 | Report.updated_at |

**返回示例**
成功响应（200）：
```json
{
  "code": 200,
  "msg": "更新成功",
  "data": {
    "id": 1001,
    "report_no": "RPT202602080001",
    "status": "PENDING",
    "damage_type": "UMBRELLA_BONE",
    "description": "伞骨断裂，需要更换",
    "updated_at": "2026-02-08 16:00:00"
  }
}
```

**异常响应示例**
失败响应（5006-报修状态不可修改）：
```json
{
  "code": 5006,
  "msg": "该报修状态不可修改",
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

>**时间格式说明**：响应中 DATETIME 类型字段格式为 `YYYY-MM-DD HH:mm:ss`

**业务规则约束**
- 仅 PENDING 状态的报修可更新
- 审核中（REVIEWING）、已通过（APPROVED）、已拒绝（REJECTED）状态的报修不可修改
- 更新时会验证报修属于当前用户

---

### 3.7 删除报修
| 项目 | 内容 |
|-----|------|
| **接口名称** | 删除报修 |
| **接口路径** | `/api/v1/reports/{id}` |
| **请求方式** | DELETE |
| **接口描述** | 删除报修单（仅限待审核状态的报修） |
| **权限** | 前端可调用 |
| **登录态** | 需携带Token |

>**说明**：仅 PENDING 状态的报修可删除，审核中或已审核的报修不可删除。

**请求参数**
| 类型 | 参数名 | 类型 | 是否必传 | 说明 | 关联数据库字段 |
|-----|-------|------|---------|------|---------------|
| Header | Authorization | VARCHAR(255) | 是 | Bearer Token | 关联User.openid |
| 路径参数 | id | BIGINT | 是 | 报修ID | Report.id |

**响应参数**
| 参数名 | 类型 | 说明 |
|-------|------|------|
| code | INT | 状态码 |
| msg | VARCHAR(255) | 状态信息 |
| data | OBJECT | 空对象 |

**返回示例**
成功响应（200）：
```json
{
  "code": 200,
  "msg": "删除成功",
  "data": {}
}
```

**异常响应示例**
失败响应（5006-报修状态不可删除）：
```json
{
  "code": 5006,
  "msg": "该报修状态不可删除",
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

**业务规则约束**
- 仅 PENDING 状态的报修可删除
- 审核中（REVIEWING）、已通过（APPROVED）、已拒绝（REJECTED）状态的报修不可删除
- 删除时会验证报修属于当前用户

---

### 附录A：报修状态枚举

| 状态值 | 说明 | 后续状态 |
|--------|------|----------|
| PENDING | 待审核 | REVIEWING |
| REVIEWING | 审核中 | APPROVED / REJECTED |
| APPROVED | 已通过 | - |
| REJECTED | 已拒绝 | - |

### 附录B：错误码汇总

| 错误码 | 说明 |
|--------|------|
| 5001 | 报修不存在或不属于当前用户 |
| 5002 | 雨伞不存在 |
| 5003 | 该雨伞已有待审核的报修申请 |
| 5004 | 不支持的图片格式 |
| 5005 | 图片大小超过限制 |
| 5006 | 报修状态不可修改/删除 |
| 9001 | 参数错误 |
| 9003 | 未登录或token已过期 |

---

