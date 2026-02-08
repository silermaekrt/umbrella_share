
## 文档7：共享雨伞API-雨伞模块
> **版本**：V5.0 | **最后更新**：2026-02-08
>
> **基础URL**：https://api.umbrella.example.com
>
> **关联错误码范围**：4000-4999（站点/雨伞）、9000-9999（系统通用）
>
> **参考文档**：共享雨伞API-总览&公共规范

### 7.1 雨伞扫码查询
| 项目 | 内容 |
|-----|------|
| **接口名称** | 雨伞扫码查询 |
| **接口路径** | `/api/v1/umbrellas/scan` |
| **请求方式** | GET |
| **接口描述** | 用户扫描雨伞二维码，查询该雨伞的详细信息及当前状态，判断是否可借 |
| **权限** | 前端可调用 |
| **登录态** | 需携带Token |

**请求参数**
| 类型 | 参数名 | 类型 | 是否必传 | 说明 | 关联数据库字段 |
|-----|-------|------|---------|------|---------------|
| Header | Authorization | VARCHAR(255) | 是 | Bearer Token | 关联User.openid |
| 查询参数 | code | VARCHAR(50) | 是 | 雨伞编码（二维码扫描结果） | Umbrella.code |

**响应参数**
| 参数名 | 类型 | 说明 | 关联数据库字段 |
|-------|------|------|---------------|
| code | INT | 状态码 | - |
| msg | VARCHAR(255) | 状态信息 | - |
| data | OBJECT | 雨伞信息 | - |
| data.umbrella_id | BIGINT | 雨伞ID | Umbrella.id |
| data.code | VARCHAR(50) | 雨伞编码 | Umbrella.code |
| data.status | VARCHAR(20) | 雨伞状态 | Umbrella.status |
| data.station | OBJECT | 所在站点信息（可能为null） | - |
| data.station.station_id | BIGINT | 站点ID | Station.id |
| data.station.name | VARCHAR(100) | 站点名称 | Station.name |
| data.station.address | VARCHAR(255) | 站点地址 | Station.address |
| data.total_rentals | INT | 累计借出次数 | Umbrella.total_rentals |
| data.can_borrow | BOOLEAN | 是否可借 | 基于状态判断 |
| data.unavailable_reason | VARCHAR(255) | 不可借原因（可借时为空） | 基于status判断 |

**返回示例**
成功响应（200-可借）：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "umbrella_id": 40001,
    "code": "UMB-001-A01",
    "status": "AVAILABLE",
    "station": {
      "station_id": 30001,
      "name": "地铁站A出口",
      "address": "XX市XX区XX路XX号"
    },
    "total_rentals": 15,
    "can_borrow": true,
    "unavailable_reason": null
  }
}
```

**异常响应示例**
失败响应（4001-雨伞不存在）：
```json
{
  "code": 4001,
  "msg": "雨伞不存在",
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

成功响应（200-已借出）：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "umbrella_id": 40002,
    "code": "UMB-002-B02",
    "status": "BORROWED",
    "station": {
      "station_id": 30001,
      "name": "地铁站A出口",
      "address": "XX市XX区XX路XX号"
    },
    "total_rentals": 20,
    "can_borrow": false,
    "unavailable_reason": "该雨伞已被借出"
  }
}
```

**业务规则约束**
- can_borrow判断：status='AVAILABLE'时为true，否则为false
- unavailable_reason生成规则：
  - status='BORROWED' → "该雨伞已被借出"
  - status='LOST' → "该雨伞已丢失，请联系管理员"
- 若雨伞status='AVAILABLE'但station_id为空（异常数据），station返回null
- 该接口需要用户登录后才能调用

> **时间格式说明**：响应中无 DATETIME 类型字段

### 7.2 雨伞状态查询
| 项目 | 内容 |
|-----|------|
| **接口名称** | 雨伞状态查询 |
| **接口路径** | `/api/v1/umbrellas/{umbrella_id}` |
| **请求方式** | GET |
| **接口描述** | 根据雨伞ID查询雨伞的详细信息和当前状态 |
| **权限** | 前端可调用 |
| **登录态** | 无需登录 |

**请求参数**
| 类型 | 参数名 | 类型 | 是否必传 | 说明 | 关联数据库字段 |
|-----|-------|------|---------|------|---------------|
| 路径参数 | umbrella_id | BIGINT | 是 | 雨伞ID | Umbrella.id |

**响应参数**
| 参数名 | 类型 | 说明 | 关联数据库字段 |
|-------|------|------|---------------|
| code | INT | 状态码 | - |
| msg | VARCHAR(255) | 状态信息 | - |
| data | OBJECT | 雨伞详情 | - |
| data.umbrella_id | BIGINT | 雨伞ID | Umbrella.id |
| data.code | VARCHAR(50) | 雨伞编码 | Umbrella.code |
| data.status | VARCHAR(20) | 雨伞状态 | Umbrella.status |
| data.station_id | BIGINT | 所在站点ID | Umbrella.station_id |
| data.total_rentals | INT | 累计借出次数 | Umbrella.total_rentals |
| data.created_at | DATETIME | 入库时间 | Umbrella.created_at |
| data.updated_at | DATETIME | 更新时间 | Umbrella.updated_at |

**返回示例**
成功响应（200）：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "umbrella_id": 40001,
    "code": "UMB-001-A01",
    "status": "AVAILABLE",
    "station_id": 30001,
    "total_rentals": 15,
    "created_at": "2025-01-01 00:00:00",
    "updated_at": "2026-02-05 10:30:00"
  }
}
```

**业务规则约束**
- 雨伞不存在返回 HTTP 404（对应业务码4001）
- 该接口无需用户登录即可调用

---

### 7.3 扫码验证（借伞前校验）
| 项目 | 内容 |
|-----|------|
| **接口名称** | 扫码验证（借伞前校验） |
| **接口路径** | `/api/v1/umbrellas/scan` |
| **请求方式** | POST |
| **接口描述** | 用户扫描雨伞二维码后调用，验证雨伞是否可借，返回雨伞详细信息，验证通过后可调用创建订单接口 |
| **权限** | 前端可调用 |
| **登录态** | 需携带Token |

**请求参数**
| 类型 | 参数名 | 类型 | 是否必传 | 说明 | 关联数据库字段 |
|-----|-------|------|---------|------|---------------|
| Header | Authorization | VARCHAR(255) | 是 | Bearer Token | 关联User.openid |
| 请求体 | umbrella_code | VARCHAR(50) | 是 | 雨伞编码（二维码扫描结果） | Umbrella.code |
| 请求体 | station_id | BIGINT | 是 | 当前所在站点ID | 用于确认借伞站点 |

**响应参数**
| 参数名 | 类型 | 说明 | 关联数据库字段 |
|-------|------|------|---------------|
| code | INT | 状态码 | - |
| msg | VARCHAR(255) | 状态信息 | - |
| data | OBJECT | 验证结果 | - |
| data.umbrella_id | BIGINT | 雨伞ID | Umbrella.id |
| data.umbrella_code | VARCHAR(50) | 雨伞编码 | Umbrella.code |
| data.status | VARCHAR(20) | 雨伞状态 | Umbrella.status |
| data.can_borrow | BOOLEAN | 是否可借 | 基于status判断 |
| data.unavailable_reason | VARCHAR(255) | 不可借原因 | - |
| data.station | OBJECT | 所在站点信息 | - |
| data.station.station_id | BIGINT | 站点ID | Station.id |
| data.station.name | VARCHAR(100) | 站点名称 | Station.name |
| data.station.address | VARCHAR(255) | 站点地址 | Station.address |

**返回示例**
成功响应（200-可借）：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "umbrella_id": 40001,
    "umbrella_code": "UMB-001-A01",
    "status": "AVAILABLE",
    "can_borrow": true,
    "unavailable_reason": null,
    "station": {
      "station_id": 30001,
      "name": "地铁站A出口",
      "address": "XX市XX区XX路XX号"
    }
  }
}
```

**异常响应示例**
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
  "msg": "该雨伞已被借出，无法借伞",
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
  "msg": "该雨伞已丢失，请联系管理员",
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
- 验证条件：Umbrella.code={umbrella_code} AND Umbrella.status='AVAILABLE'
- can_borrow = (status='AVAILABLE')
- unavailable_reason生成规则：
  - status='BORROWED' → "该雨伞已被借出"
  - status='LOST' → "该雨伞已丢失，请联系管理员"
- station_id参数用于前端确认用户当前所在站点，创建订单时需要传入
- 该接口为借伞流程的前置验证，验证通过后需调用创建订单接口完成借伞

> **时间格式说明**：响应中无 DATETIME 类型字段

---

### 7.4 获取雨伞二维码图片
| 项目 | 内容 |
|-----|------|
| **接口名称** | 获取雨伞二维码图片 |
| **接口路径** | `/api/v1/umbrellas/qrcode/<umbrella_code>` |
| **请求方式** | GET |
| **接口描述** | 获取指定雨伞的二维码图片，用于打印或分享 |
| **权限** | 公开（管理员可调用） |
| **登录态** | 无需登录 |

**请求参数**
| 类型 | 参数名 | 类型 | 是否必传 | 说明 | 关联数据库字段 |
|-----|-------|------|---------|------|---------------|
| 路径参数 | umbrella_code | VARCHAR(50) | 是 | 雨伞编码 | Umbrella.code |

**响应**
- 返回 PNG 图片二进制流
- Content-Type: `image/png`
- Content-Disposition: `inline; filename="{umbrella_code}.png"`

**异常响应示例**
失败响应（400-参数错误）：
```json
{
  "code": 4001,
  "msg": "参数错误：雨伞编号格式不正确",
  "data": null
}
```
失败响应（500-服务器错误）：
```json
{
  "code": 9002,
  "msg": "二维码生成失败: {错误信息}",
  "data": null
}
```

**业务规则约束**
- 该接口为公开接口，无需登录即可访问
- 主要供管理员调用，用于生成打印用的二维码
- 雨伞编号长度限制：1-50个字符
- 二维码内容为雨伞编码字符串

> **时间格式说明**：该接口返回二进制图片数据，不涉及时间格式

---
