

## 文档6：共享雨伞API-站点模块
> **版本**：V5.0 | **最后更新**：2026-02-06
>
> **基础URL**：https://api.umbrella.example.com
>
> **关联错误码范围**：4000-4999（站点/雨伞）、9000-9999（系统通用）
>
> **参考文档**：共享雨伞API-总览&公共规范

### 6.1 附近站点查询
| 项目 | 内容 |
|-----|------|
| **接口名称** | 附近站点查询 |
| **接口路径** | `/api/v1/stations/nearby` |
| **请求方式** | GET |
| **接口描述** | 根据用户经纬度查询附近的可用站点，按距离由近到远排序，支持分页 |
| **权限** | 前端可调用 |
| **登录态** | 可选（登录后可以个性化推荐） |

**请求参数**
| 类型 | 参数名 | 类型 | 是否必传 | 说明 | 关联数据库字段 |
|-----|-------|------|---------|------|---------------|
| Header | Authorization | VARCHAR(255) | 否 | Bearer Token（可选） | 关联User.openid |
| 查询参数 | latitude | DECIMAL(10,6) | 是 | 用户当前纬度 | - |
| 查询参数 | longitude | DECIMAL(10,6) | 是 | 用户当前经度 | - |
| 查询参数 | radius | INT | 否 | 搜索半径（米），默认2000，最大10000米 | - |
| 查询参数 | page_num | INT | 是 | 页码，默认1 | 分页参数 |
| 查询参数 | page_size | INT | 是 | 每页条数，默认10 | 分页参数 |

**响应参数**
| 参数名 | 类型 | 说明 | 关联数据库字段 |
|-------|------|------|---------------|
| code | INT | 状态码 | - |
| msg | VARCHAR(255) | 状态信息 | - |
| data | OBJECT | 分页数据 | - |
| data.total | INT | 符合条件的站点总数 | - |
| data.pages | INT | 总页数 | - |
| data.page_num | INT | 当前页码 | - |
| data.page_size | INT | 每页条数 | - |
| data.list | ARRAY | 站点列表 | - |
| data.list[].station_id | BIGINT | 站点ID | Station.id |
| data.list[].name | VARCHAR(100) | 站点名称 | Station.name |
| data.list[].latitude | DECIMAL(10,6) | 纬度 | Station.latitude |
| data.list[].longitude | DECIMAL(10,6) | 经度 | Station.longitude |
| data.list[].level | VARCHAR(10) | 站点等级 | Station.level |
| data.list[].status | VARCHAR(20) | 站点状态 | Station.status |
| data.list[].address | VARCHAR(255) | 详细地址 | Station.address |
| data.list[].contact | VARCHAR(50) | 联系电话 | Station.contact |
| data.list[].distance | INT | 距离（米） | 计算字段 |
| data.list[].available_umbrellas | INT | 可用雨伞数量 | 统计查询 |

**返回示例**
成功响应（200）：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "total": 8,
    "pages": 1,
    "page_num": 1,
    "page_size": 10,
    "list": [
      {
        "station_id": 30001,
        "name": "地铁站A出口",
        "latitude": 39.123456,
        "longitude": 116.234567,
        "level": "A",
        "status": "NORMAL",
        "address": "XX市XX区XX路XX号",
        "contact": "138-0000-0001",
        "distance": 150,
        "available_umbrellas": 5
      }
    ]
  }
}
```

**业务规则约束**
- 查询条件：Station.status='NORMAL'（仅返回启用状态的站点）
- 距离计算：使用GEO计算用户位置到站点的距离，按distance升序排序
- available_umbrellas：统计该站点下Umbrella.status='AVAILABLE'的雨伞数量
- 分页限制：radius最大10000米（10公里），防止恶意请求

**时间格式说明**：响应中无 DATETIME 类型字段

### 6.2 站点详情查询
| 项目 | 内容 |
|-----|------|
| **接口名称** | 站点详情查询 |
| **接口路径** | `/api/v1/stations/{station_id}` |
| **请求方式** | GET |
| **接口描述** | 查询指定站点的完整详细信息 |
| **权限** | 前端可调用 |
| **登录态** | 无需登录 |

**请求参数**
| 类型 | 参数名 | 类型 | 是否必传 | 说明 | 关联数据库字段 |
|-----|-------|------|---------|------|---------------|
| 路径参数 | station_id | BIGINT | 是 | 站点ID | Station.id |

**响应参数**
| 参数名 | 类型 | 说明 | 关联数据库字段 |
|-------|------|------|---------------|
| code | INT | 状态码 | - |
| msg | VARCHAR(255) | 状态信息 | - |
| data | OBJECT | 站点详情 | - |
| data.station_id | BIGINT | 站点ID | Station.id |
| data.name | VARCHAR(100) | 站点名称 | Station.name |
| data.latitude | DECIMAL(10,6) | 纬度 | Station.latitude |
| data.longitude | DECIMAL(10,6) | 经度 | Station.longitude |
| data.level | VARCHAR(10) | 站点等级 | Station.level |
| data.status | VARCHAR(20) | 站点状态 | Station.status |
| data.address | VARCHAR(255) | 详细地址 | Station.address |
| data.contact | VARCHAR(50) | 联系电话 | Station.contact |
| data.total_umbrellas | INT | 站点雨伞总数 | Umbrella.count |
| data.available_umbrellas | INT | 可用雨伞数量 | Umbrella.status='AVAILABLE' |
| data.borrowed_umbrellas | INT | 已借出数量 | Umbrella.status='BORROWED' |
| data.lost_umbrellas | INT | 丢失数量 | Umbrella.status='LOST' |
| data.created_at | DATETIME | 创建时间 | Station.created_at |

**返回示例**
成功响应（200）：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "station_id": 30001,
    "name": "地铁站A出口",
    "latitude": 39.123456,
    "longitude": 116.234567,
    "level": "A",
    "status": "NORMAL",
    "address": "XX市XX区XX路XX号",
    "contact": "138-0000-0001",
    "total_umbrellas": 20,
    "available_umbrellas": 12,
    "borrowed_umbrellas": 7,
    "lost_umbrellas": 1,
    "created_at": "2025-01-01 00:00:00"
  }
}
```

**异常响应示例**
失败响应（4003-站点不存在）：
```json
{
  "code": 4003,
  "msg": "站点不存在或已禁用",
  "data": null
}
```

> **时间格式说明**：响应中 DATETIME 类型字段（如 created_at）格式为 `YYYY-MM-DD HH:mm:ss`

**业务规则约束**
- 仅返回status='NORMAL'的站点详情
- total/available/borrowed/lost数量需关联Umbrella表统计

### 6.3 站点可用雨伞列表
| 项目 | 内容 |
|-----|------|
| **接口名称** | 站点可用雨伞列表 |
| **接口路径** | `/api/v1/stations/{station_id}/umbrellas` |
| **请求方式** | GET |
| **接口描述** | 查询指定站点下所有可用雨伞（status=AVAILABLE）的列表，支持分页 |
| **权限** | 前端可调用 |
| **登录态** | 无需登录 |

**请求参数**
| 类型 | 参数名 | 类型 | 是否必传 | 说明 | 关联数据库字段 |
|-----|-------|------|---------|------|---------------|
| 路径参数 | station_id | BIGINT | 是 | 站点ID | Station.id |
| 查询参数 | page_num | INT | 是 | 页码，默认1 | 分页参数 |
| 查询参数 | page_size | INT | 是 | 每页条数，默认10 | 分页参数 |

**响应参数**
| 参数名 | 类型 | 说明 | 关联数据库字段 |
|-------|------|------|---------------|
| code | INT | 状态码 | - |
| msg | VARCHAR(255) | 状态信息 | - |
| data | OBJECT | 分页数据 | - |
| data.total | INT | 可用雨伞总数 | - |
| data.pages | INT | 总页数 | - |
| data.page_num | INT | 当前页码 | - |
| data.page_size | INT | 每页条数 | - |
| data.list | ARRAY | 雨伞列表 | - |
| data.list[].umbrella_id | BIGINT | 雨伞ID | Umbrella.id |
| data.list[].code | VARCHAR(50) | 雨伞编码 | Umbrella.code |
| data.list[].total_rentals | INT | 累计借出次数 | Umbrella.total_rentals |
| data.list[].last_rented_at | DATETIME | 最近一次借出时间 | Umbrella.updated_at |

**返回示例**
成功响应（200）：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "total": 12,
    "pages": 2,
    "page_num": 1,
    "page_size": 10,
    "list": [
      {
        "umbrella_id": 40001,
        "code": "UMB-001-A01",
        "total_rentals": 15,
        "last_rented_at": "2026-02-04 18:00:00"
      }
    ]
  }
}
```
**业务规则约束**
- 仅返回Umbrella.status='AVAILABLE'的雨伞
- 按Umbrella.code升序排序
- 站点不存在或无权限访问返回 HTTP 404（对应业务码4003）

> **时间格式说明**：响应中 DATETIME 类型字段（如 last_rented_at）格式为 `YYYY-MM-DD HH:mm:ss`

---

