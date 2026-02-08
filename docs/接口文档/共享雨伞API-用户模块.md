## 文档2：共享雨伞API-用户模块
> **版本**：V5.0 | **最后更新**：2026-02-08
>
> **基础URL**：https://api.umbrella.example.com
>
> **关联错误码范围**：1000-1999（用户模块）、9000-9999（系统通用）
>
> **参考文档**：共享雨伞API-总览&公共规范

### 2.1 微信登录/注册
|| 项目 | 内容 |
|-----|------|
| **接口名称** | 微信登录/注册 |
| **接口路径** | `/api/v1/user/wx_login` |
| **请求方式** | POST |
| **接口描述** | 用户通过微信OpenID登录或注册新账号，支持新用户自动注册，返回登录token |
| **权限** | 前端可调用 |

**请求参数**
|| 类型 | 参数名 | 类型 | 是否必传 | 说明 | 关联数据库字段 |
|-----|-------|------|---------|------|---------------|
| 请求体 | js_code | VARCHAR(128) | 是 | 微信登录凭证code | User.openid（登录后关联） |
| 请求体 | nickname | VARCHAR(50) | 否 | 用户昵称（仅新用户注册时有效），长度1-50字符 | User.nickname |
| 请求体 | avatar | VARCHAR(255) | 否 | 用户头像URL（仅新用户注册时有效） | User.avatar |

**响应参数**
|| 参数名 | 类型 | 说明 |
||-------|------|------|
| code | INT | 状态码，200=成功 |
| msg | VARCHAR(255) | 状态信息 |
| data | OBJECT | 响应数据 |
| data.token | VARCHAR(255) | 登录令牌（Bearer Token） |
| data.is_new_user | BOOLEAN | 是否新用户（true=新注册，false=已存在） |
| data.user_id | BIGINT | 用户ID |
| data.nickname | VARCHAR(50) | 用户昵称 |
| data.avatar | VARCHAR(255) | 用户头像URL |
| data.credit_score | INT | 信用分 |
| data.credit_level | VARCHAR(20) | 信用等级 |
| data.needs_info | BOOLEAN | 是否需要完善信息（true=需要，false=不需要） |

**返回示例**
成功响应（200-老用户）：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "is_new_user": false,
    "user_id": 10001,
    "nickname": "用户昵称",
    "avatar": "https://example.com/avatar.jpg",
    "credit_score": 85,
    "credit_level": "NORMAL",
    "needs_info": false
  }
}
```
成功响应（200-新用户）：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "is_new_user": true,
    "user_id": 10002,
    "nickname": "用户12345",
    "avatar": "",
    "credit_score": 80,
    "credit_level": "NORMAL",
    "needs_info": true
  }
}
```
失败响应（9001-参数错误）：
```json
{
  "code": 9001,
  "msg": "参数错误：js_code不能为空",
  "data": null
}
```
失败响应（1002-用户不存在）：
```json
{
  "code": 1002,
  "msg": "用户不存在",
  "data": null
}
```

> **时间格式说明**：响应中 DATETIME 类型字段（如 created_at）格式为 `YYYY-MM-DD HH:mm:ss`

**业务规则约束**
- 用户首次使用微信登录时，系统自动创建新用户账户
- 新用户默认信用分=80、信用等级=NORMAL、累计借伞次数=0、连续按时归还次数=0
- 登录成功后返回Bearer Token，后续请求需在Header中携带：`Authorization: Bearer {token}`
- needs_info用于判断用户是否需要完善个人信息（没有昵称或头像）

### 2.2 用户基础信息查询
|| 项目 | 内容 |
|-----|------|
| **接口名称** | 用户基础信息查询 |
| **接口路径** | `/api/v1/user/profile` |
| **请求方式** | GET |
| **接口描述** | 获取当前登录用户的完整基础信息，包括昵称、头像、信用分、累计借还次数等 |
| **权限** | 前端可调用 |
| **登录态** | 需携带Token |

**请求参数**
|| 类型 | 参数名 | 类型 | 是否必传 | 说明 | 关联数据库字段 |
|-----|-------|------|---------|------|---------------|
| Header | Authorization | VARCHAR(255) | 是 | Bearer Token | 关联User.openid |

**响应参数**
|| 参数名 | 类型 | 说明 | 关联数据库字段 |
||-------|------|------|---------------|
| code | INT | 状态码 | - |
| msg | VARCHAR(255) | 状态信息 | - |
| data | OBJECT | 用户信息对象 | - |
| data.user_id | BIGINT | 用户ID | User.id |
| data.nickname | VARCHAR(50) | 用户昵称，长度1-50字符 | User.nickname |
| data.avatar | VARCHAR(255) | 头像URL | User.avatar |
| data.credit_score | INT | 信用分 | User.credit_score |
| data.credit_level | VARCHAR(20) | 信用等级 | User.credit_level |
| data.total_rentals | INT | 累计借伞次数 | User.total_rentals |
| data.total_returns | INT | 累计归还次数 | User.total_returns |
| data.consecutive_returns | INT | 连续按时归还次数 | User.consecutive_returns |
| data.is_active | BOOLEAN | 账号状态 | User.is_active |
| data.created_at | DATETIME | 注册时间 | User.created_at |

**返回示例**
成功响应（200）：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "user_id": 10001,
    "nickname": "用户昵称",
    "avatar": "https://example.com/avatar.jpg",
    "credit_score": 85,
    "credit_level": "NORMAL",
    "total_rentals": 5,
    "total_returns": 4,
    "consecutive_returns": 2,
    "is_active": true,
    "created_at": "2026-01-15 10:30:00"
  }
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
- 需从Header中获取Authorization Token并验证用户身份
- Token失效或用户被禁用时返回 HTTP 401（对应业务码9003）

### 2.3 用户信用分/等级查询
|| 项目 | 内容 |
|-----|------|
| **接口名称** | 用户信用分/等级查询 |
| **接口路径** | `/api/v1/user/credit` |
| **请求方式** | GET |
| **接口描述** | 查询当前登录用户的信用分、信用等级、等级权益说明 |
| **权限** | 前端可调用 |
| **登录态** | 需携带Token |

**请求参数**
|| 类型 | 参数名 | 类型 | 是否必传 | 说明 | 关联数据库字段 |
|-----|-------|------|---------|------|---------------|
| Header | Authorization | VARCHAR(255) | 是 | Bearer Token | 关联User.openid |

**响应参数**
|| 参数名 | 类型 | 说明 |
||-------|------|------|
| code | INT | 状态码 |
| msg | VARCHAR(255) | 状态信息 |
| data | OBJECT | 信用信息对象 |
| data.credit_score | INT | 当前信用分 |
| data.credit_level | VARCHAR(20) | 信用等级 |
| data.can_borrow | BOOLEAN | 是否可借伞 | 基于信用分计算 |
| data.next_level | OBJECT | 下一等级信息 |
| data.next_level.name | VARCHAR(20) | 下一等级名称 |
| data.next_level.score_needed | INT | 距离下一等级所需分数 |
| data.level_rules | ARRAY | 等级规则说明 |

**返回示例**
成功响应（200）：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "credit_score": 85,
    "credit_level": "NORMAL",
    "can_borrow": true,
    "next_level": {
      "name": "GOOD",
      "score_needed": 15
    },
    "level_rules": [
      {
        "level": "EXCELLENT",
        "min_score": 120,
        "max_score": 150,
        "description": "信用极好",
        "benefits": ["可借2把", "雨伞优先选择"]
      },
      {
        "level": "GOOD",
        "min_score": 100,
        "max_score": 119,
        "description": "信用良好",
        "benefits": ["正常借伞"]
      },
      {
        "level": "NORMAL",
        "min_score": 80,
        "max_score": 99,
        "description": "信用一般",
        "benefits": ["正常借伞"]
      },
      {
        "level": "WARNING",
        "min_score": 60,
        "max_score": 79,
        "description": "信用警告",
        "benefits": ["限制借伞次数"]
      },
      {
        "level": "FROZEN",
        "min_score": 0,
        "max_score": 59,
        "description": "信用冻结",
        "benefits": ["禁止借伞"]
      }
    ]
  }
}
```

**业务规则约束**
- 信用等级计算规则：
  - EXCELLENT: credit_score >= 120
  - GOOD: 100 <= credit_score < 120
  - NORMAL: 80 <= credit_score < 100
  - WARNING: 60 <= credit_score < 80
  - FROZEN: credit_score < 60
- can_borrow = (credit_score >= 60 AND credit_level != 'FROZEN')
- level_rules返回完整的等级规则列表，包括各等级的description和benefits

---
