# 共享雨伞小程序 - AI提示词库（完整版）

> **版本**: V2.0 | **最后更新**: 2026-02-07
>
> **用途**: uniapp小程序开发 - Cursor AI辅助开发
>
> **特点**: 本文档已整合完整的API文档，可直接生成前端代码

---

## 使用说明

本提示词库用于指导AI生成uniapp小程序代码，确保代码一致性和质量。

### 使用方法

```
1. 打开Cursor，打开 umbrella_front 项目目录
2. 按计划顺序使用提示词
3. Ctrl+A 全选提示词内容
4. Ctrl+C 复制
5. Ctrl+L 粘贴到Cursor对话
6. 根据生成结果调整优化
```

### 提示词结构

```
1. 角色定义 - 统一定义AI角色
2. 项目背景 - 简洁说明项目信息
3. API详情 - 完整的请求/响应参数
4. 代码规范 - 具体的格式要求
5. 约束条件 - 一致性要求
```

### 一致性检查清单

```
□ 文件命名规范
□ 组件使用 <script setup>
□ 样式 scoped
□ API调用使用统一封装的request
□ 错误处理统一使用 uni.showToast
□ 页面跳转使用 uni.navigateTo/uni.reLaunch
□ 存储使用 uni.setStorageSync
□ 变量命名 camelCase
□ 常量命名 UPPER_SNAKE_CASE
□ 路径分隔符使用 /
```

---

## 目录

| 章节 | 内容 | 页码 |
|-----|------|------|
| 第一部分 | 基础设施层 | 3 |
| 第二部分 | API服务层 | 20 |
| 第三部分 | 页面层 | 50 |
| 第四部分 | 组件层 | 80 |
| 第五部分 | 开发计划 | 100 |

---

# 第一部分：基础设施层

---

## 1.1 请求封装模块

```markdown
【创建请求模块】

你是一个uniapp网络请求专家。

## 项目信息
- 项目名称：共享雨伞小程序
- 技术栈：uniapp + Vue3 + JavaScript
- API Base URL：https://api.umbrella.example.com
- 响应格式：{ code: number, msg: string, data: any }

## 功能要求

创建统一的请求模块 utils/request.js，需实现以下功能：

### 1. 请求拦截器
- 自动注入 Authorization 头（格式：Bearer {token}）
- 从本地存储获取 token
- 设置 Content-Type: application/json

### 2. 响应拦截器
- HTTP 状态码 2xx：解析响应，code==200 时 resolve(data)
- HTTP 状态码 401：跳转登录页
- HTTP 状态码 403：显示"无权限访问"
- HTTP 状态码 404：显示"资源不存在"
- HTTP 状态码 500：显示"服务器错误"
- 业务错误码 9003：跳转登录页
- 其他错误码：显示 err.msg

### 3. 请求方法
- get(url, params) - GET 请求
- post(url, data) - POST 请求

### 4. 存储Key
- TOKEN_KEY: 'umbrella_token'
- USER_INFO_KEY: 'umbrella_user_info'

## 代码模板

```javascript
// utils/request.js
const BASE_URL = 'https://api.umbrella.example.com'

const request = (config) => {
  return new Promise((resolve, reject) => {
    uni.request({
      url: BASE_URL + config.url,
      method: config.method || 'GET',
      data: config.data,
      header: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${uni.getStorageSync(TOKEN_KEY)}`
      },
      success: (res) => {
        if (res.statusCode === 200) {
          const { code, msg, data } = res.data
          if (code === 200) {
            resolve(data)
          } else {
            handleBusinessError(code, msg, reject)
          }
        } else {
          handleHttpError(res.statusCode, reject)
        }
      },
      fail: (err) => {
        uni.showToast({ title: '网络请求失败', icon: 'none' })
        reject(err)
      }
    })
  })
}

// 业务错误处理
const handleBusinessError = (code, msg, reject) => {
  if (code === 9003) {
    uni.removeStorageSync(TOKEN_KEY)
    uni.reLaunch({ url: '/pages/login/login' })
  } else {
    uni.showToast({ title: msg || '操作失败', icon: 'none' })
  }
  reject({ code, msg })
}

// HTTP错误处理
const handleHttpError = (status, reject) => {
  const msg = { 401: '未登录', 403: '无权限', 404: '资源不存在', 500: '服务器错误' }
  uni.showToast({ title: msg[status] || '请求失败', icon: 'none' })
  reject({ code: status })
}

export const get = (url, params) => {
  return request({ url, method: 'GET', data: params })
}

export const post = (url, data) => {
  return request({ url, method: 'POST', data })
}

export const TOKEN_KEY = 'umbrella_token'
export const USER_INFO_KEY = 'umbrella_user_info'
```

## 输出要求
- 文件路径：utils/request.js
- 代码简洁，无冗余注释
- 函数不超过20行
- 错误处理完善
```

---

## 1.2 认证模块

```markdown
【创建认证模块】

你是一个认证系统开发者。

## 功能需求

创建 utils/auth.js，需实现以下函数：

### 1. login(jsCode, nickname?, avatar?)
- 调用 wx.login() 获取 code（如果未提供）
- 调用后端登录接口 POST /api/v1/user/wx_login
- 保存 token 和 userInfo 到本地存储
- 返回登录结果

### 2. logout()
- 清除 token 和 userInfo
- 跳转登录页 /pages/login/login

### 3. getToken()
- 获取本地存储的 token
- return: string | null

### 4. isLoggedIn()
- 检查 token 是否存在且有效
- return: boolean

### 5. getUserInfo()
- 获取本地存储的用户信息
- return: object | null

## 存储格式

```javascript
// token 存储
uni.setStorageSync(TOKEN_KEY, 'Bearer xxx')

// userInfo 存储
uni.setStorageSync(USER_INFO_KEY, {
  user_id: 1001,
  nickname: '小明',
  avatar: 'https://...',
  credit_score: 80,
  credit_level: 'NORMAL'
})
```

## 输出要求
- 文件路径：utils/auth.js
- 使用 uni.setStorageSync / getStorageSync / removeStorageSync
- 函数式编程，同步操作
- 无冗余注释
```

---

## 1.3 常量定义模块

```markdown
【创建常量定义模块】

你是一个业务分析师。

## 常量清单

创建 utils/constants.js，需包含以下所有常量：

### 1. 信用等级枚举
```javascript
CREDIT_LEVEL = {
  EXCELLENT: 'EXCELLENT',  // 优秀
  GOOD: 'GOOD',            // 良好
  NORMAL: 'NORMAL',        // 一般
  WARNING: 'WARNING',      // 警告
  FROZEN: 'FROZEN'         // 冻结
}
```

### 2. 订单状态枚举
```javascript
ORDER_STATUS = {
  RENTING: 'RENTING',    // 借出中
  RETURNED: 'RETURNED'  // 已归还
}
```

### 3. 雨伞状态枚举
```javascript
UMBRELLA_STATUS = {
  AVAILABLE: 'AVAILABLE',  // 可借
  BORROWED: 'BORROWED',    // 已借出
  LOST: 'LOST'             // 丢失
}
```

### 4. 站点状态枚举
```javascript
STATION_STATUS = {
  NORMAL: 'NORMAL',    // 正常
  DISABLED: 'DISABLED' // 已禁用
}
```

### 5. 信用等级阈值
```javascript
CREDIT_THRESHOLD = {
  INITIAL: 80,      // 初始信用分
  MIN: 0,          // 最低分
  MAX: 150,        // 最高分
  BORROW_MIN: 60   // 最低借伞分数
}

// 等级分值区间
LEVEL_EXCELLENT = { min: 120, max: 150 }
LEVEL_GOOD = { min: 100, max: 119 }
LEVEL_NORMAL = { min: 80, max: 99 }
LEVEL_WARNING = { min: 60, max: 79 }
LEVEL_FROZEN = { min: 0, max: 59 }
```

### 6. 信用分变化规则
```javascript
CREDIT_CHANGE = {
  ON_TIME_RETURN: 1,          // 按时归还 +1
  MILESTONE_RETURN: 3,        // 里程碑 +3
  CONSECUTIVE_BONUS: 5,       // 连续10次 +5
  OVERDUE_24H: -5,            // 逾期≤24h -5
  OVERDUE_24H_PLUS: -20,      // 逾期>24h -20
  NOT_RETURN: -50              // 超7天未还 -50
}
```

### 7. 错误码枚举
```javascript
ERROR_CODE = {
  SUCCESS: 200,
  NOT_LOGIN: 9003,
  PARAMS_ERROR: 9001,
  USER_NOT_FOUND: 1002,
  CREDIT_FROZEN: 1003,
  BORROW_CREDIT_LOW: 2001,
  BORROW_ACTIVE_ORDER: 2002,
  ORDER_NOT_FOUND: 3002,
  UMBRELLA_NOT_FOUND: 4001,
  UMBRELLA_BORROWED: 4002,
  STATION_NOT_FOUND: 4003,
  UMBRELLA_LOST: 4004
}
```

### 8. 存储Key
```javascript
STORAGE_KEY = {
  TOKEN: 'umbrella_token',
  USER_INFO: 'umbrella_user_info',
  LOCATION: 'umbrella_location'
}
```

### 9. 站点等级
```javascript
STATION_LEVEL = {
  A: 'A',
  B: 'B',
  C: 'C'
}
```

## 输出要求
- 文件路径：utils/constants.js
- 直接导出对象
- 无注释
- 完整覆盖所有业务常量
```

---

## 1.4 格式化工具模块

```markdown
【创建格式化工具模块】

你是一个工具函数开发者。

## 功能需求

创建 utils/format.js，需实现以下纯函数：

### 1. formatTime(datetime, format)
- 功能：时间格式化
- 参数：
  - datetime: string | Date - 日期时间
  - format: string - 格式模板，默认 'YYYY-MM-DD HH:mm:ss'
- 返回：string

### 2. formatDistance(meters)
- 功能：距离格式化（米转公里）
- 参数：
  - meters: number - 距离（米）
- 返回：
  - < 1000: '{xxx}米'
  - >= 1000: '{x.x}公里'

### 3. formatCreditLevel(level)
- 功能：信用等级中文转换
- 参数：
  - level: string - 等级值
- 返回：
  - EXCELLENT → '优秀'
  - GOOD → '良好'
  - NORMAL → '一般'
  - WARNING → '警告'
  - FROZEN → '冻结'

### 4. formatOrderStatus(status)
- 功能：订单状态中文转换
- 参数：
  - status: string - 状态值
- 返回：
  - RENTING → '借出中'
  - RETURNED → '已归还'

### 5. formatUmbrellaStatus(status)
- 功能：雨伞状态中文转换
- 参数：
  - status: string - 状态值
- 返回：
  - AVAILABLE → '可借'
  - BORROWED → '已借出'
  - LOST → '丢失'

### 6. formatStationStatus(status)
- 功能：站点状态中文转换
- 参数：
  - status: string - 状态值
- 返回：
  - NORMAL → '正常'
  - DISABLED → '已禁用'

### 7. formatCreditScore(score)
- 功能：信用分颜色
- 参数：
  - score: number - 信用分
- 返回：
  - >= 120: '#FFD700' (金色)
  - >= 100: '#52c41a' (绿色)
  - >= 80: '#1890ff' (蓝色)
  - >= 60: '#faad14' (橙色)
  - < 60: '#ff4d4f' (红色)

### 8. formatPhone(phone)
- 功能：手机号格式化
- 参数：
  - phone: string - 手机号
- 返回：'138-1234-5678'

## 输出要求
- 文件路径：utils/format.js
- 纯函数，无副作用
- 导出所有格式化函数
```

---

# 第二部分：API服务层

---

## 2.1 用户模块API

```markdown
【创建用户API模块】

你是一个uniapp API开发者。

## 项目信息
- 技术栈：uniapp + Vue3 + JavaScript
- API Base URL：https://api.umbrella.example.com
- 响应格式：{ code: 200, msg: 'success', data: {...} }

## API详情

### 1. 微信登录/注册
POST /api/v1/user/wx_login

**请求参数**：
```javascript
{
  js_code: string,      // 必填，微信登录凭证code
  nickname?: string,    // 可选，用户昵称
  avatar?: string       // 可选，用户头像URL
}
```

**响应数据**：
```javascript
{
  token: "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  is_new_user: true,
  user_id: 1001,
  credit_score: 80,
  credit_level: "NORMAL"
}
```

**响应字段说明**：
| 字段 | 类型 | 说明 |
|-----|------|------|
| token | string | JWT登录令牌，后续请求需携带 |
| is_new_user | boolean | 是否新用户 |
| user_id | int | 用户ID |
| credit_score | int | 信用分（默认80） |
| credit_level | string | 信用等级（默认NORMAL） |

**注意事项**：
- js_code 需通过 wx.login() 获取
- code 只能使用一次

---

### 2. 用户基础信息查询
GET /api/v1/user/profile

**权限**：需要登录（Authorization: Bearer {token}）

**响应数据**：
```javascript
{
  user_id: 1001,
  nickname: "小明",
  avatar: "https://example.com/avatar.jpg",
  credit_score: 85,
  credit_level: "NORMAL",
  total_rentals: 5,
  total_returns: 4,
  consecutive_returns: 3,
  is_active: true,
  created_at: "2024-01-15 10:30:00"
}
```

**响应字段说明**：
| 字段 | 类型 | 说明 |
|-----|------|------|
| user_id | int | 用户ID |
| nickname | string | 用户昵称 |
| avatar | string | 头像URL |
| credit_score | int | 信用分（0-150） |
| credit_level | string | 信用等级 |
| total_rentals | int | 累计借伞次数 |
| total_returns | int | 累计归还次数 |
| consecutive_returns | int | 连续按时归还次数 |
| is_active | boolean | 账号状态 |
| created_at | string | 注册时间 |

---

### 3. 用户信用分/等级查询
GET /api/v1/user/credit

**权限**：需要登录

**响应数据**：
```javascript
{
  credit_score: 85,
  credit_level: "NORMAL",
  can_borrow: true,
  next_level: {
    name: "GOOD",
    score_needed: 15
  },
  level_rules: [
    {
      level: "EXCELLENT",
      min_score: 120,
      max_score: 150,
      description: "信用极好",
      benefits: ["可借2把", "雨伞优先选择"]
    }
    // ... 完整5个等级规则
  ]
}
```

**响应字段说明**：
| 字段 | 类型 | 说明 |
|-----|------|------|
| credit_score | int | 当前信用分 |
| credit_level | string | 当前信用等级 |
| can_borrow | boolean | 是否可借伞 |
| next_level | object | 下一等级信息 |
| next_level.name | string | 下一等级名称 |
| next_level.score_needed | int | 距离下一等级所需分数 |
| level_rules | array | 信用等级规则列表 |

**信用等级说明**：
| 等级 | 分值 | 说明 |
|-----|------|------|
| EXCELLENT | 120-150 | 信用极好，可借2把 |
| GOOD | 100-119 | 信用良好 |
| NORMAL | 80-99 | 信用一般 |
| WARNING | 60-79 | 信用警告，限制借伞次数 |
| FROZEN | 0-59 | 信用冻结，禁止借伞 |

---

## 代码模板

```javascript
// api/user.js
import request, { TOKEN_KEY, USER_INFO_KEY } from '@/utils/request'

/**
 * 微信登录/注册
 * @param {string} jsCode - 微信登录凭证
 * @param {string} nickname - 用户昵称（可选）
 * @param {string} avatar - 头像URL（可选）
 */
export const wxLogin = (jsCode, nickname, avatar) => {
  return request.post('/user/wx_login', {
    js_code: jsCode,
    nickname: nickname || '',
    avatar: avatar || ''
  })
}

/**
 * 获取用户基础信息
 */
export const getProfile = () => {
  return request.get('/user/profile')
}

/**
 * 获取用户信用分/等级
 */
export const getCredit = () => {
  return request.get('/user/credit')
}
```

## 输出要求
- 文件路径：api/user.js
- 函数名与接口功能对应
- 参数使用解构
- 返回Promise
```

---

## 2.2 站点模块API

```markdown
【创建站点API模块】

你是一个uniapp API开发者。

## API详情

### 1. 附近站点查询
GET /api/v1/stations/nearby

**请求参数**（Query String）：
| 参数 | 类型 | 必填 | 默认值 | 说明 |
|-----|------|------|--------|------|
| latitude | decimal | 是 | - | 用户当前纬度（保留6位小数） |
| longitude | decimal | 是 | - | 用户当前经度（保留6位小数） |
| radius | int | 否 | 2000 | 搜索半径（米），最大10000 |
| page_num | int | 否 | 1 | 页码 |
| page_size | int | 否 | 10 | 每页条数，最大100 |

**请求示例**：
```
GET /api/v1/stations/nearby?latitude=39.904200&longitude=116.407414&radius=2000&page_num=1&page_size=10
```

**响应数据**：
```javascript
{
  total: 5,
  pages: 1,
  page_num: 1,
  page_size: 10,
  list: [
    {
      station_id: 1,
      name: "中关村地铁站A站点",
      latitude: 39.904567,
      longitude: 116.408123,
      level: "A",
      status: "NORMAL",
      address: "中关村地铁站A出口",
      contact: "010-12345678",
      distance: 150,
      available_umbrellas: 10
    }
  ]
}
```

**响应字段说明**：
| 字段 | 类型 | 说明 |
|-----|------|------|
| station_id | int | 站点ID |
| name | string | 站点名称 |
| latitude | decimal | 站点纬度 |
| longitude | decimal | 站点经度 |
| level | string | 站点等级（A/B/C） |
| status | string | 站点状态（NORMAL/DISABLED） |
| address | string | 站点地址 |
| contact | string | 联系电话 |
| distance | int | 距离（米） |
| available_umbrellas | int | 可用雨伞数量 |

---

### 2. 站点详情查询
GET /api/v1/stations/{station_id}

**路径参数**：
| 参数 | 类型 | 必填 | 说明 |
|-----|------|------|------|
| station_id | int | 是 | 站点ID |

**响应数据**：
```javascript
{
  station_id: 1,
  name: "中关村地铁站A站点",
  latitude: 39.904567,
  longitude: 116.408123,
  level: "A",
  status: "NORMAL",
  address: "中关村地铁站A出口",
  contact: "010-12345678",
  total_umbrellas: 20,
  available_umbrellas: 10,
  borrowed_umbrellas: 8,
  lost_umbrellas: 2,
  created_at: "2024-01-01 10:00:00"
}
```

**响应字段说明**：
| 字段 | 类型 | 说明 |
|-----|------|------|
| total_umbrellas | int | 站点雨伞总数 |
| available_umbrellas | int | 可用雨伞数量 |
| borrowed_umbrellas | int | 已借出数量 |
| lost_umbrellas | int | 丢失数量 |

---

### 3. 站点可用雨伞列表
GET /api/v1/stations/{station_id}/umbrellas

**路径参数**：
| 参数 | 类型 | 必填 | 说明 |
|-----|------|------|------|
| station_id | int | 是 | 站点ID |

**请求参数**（Query String）：
| 参数 | 类型 | 必填 | 默认值 | 说明 |
|-----|------|------|--------|------|
| page_num | int | 否 | 1 | 页码 |
| page_size | int | 否 | 10 | 每页条数 |

**响应数据**：
```javascript
{
  total: 10,
  pages: 1,
  page_num: 1,
  page_size: 10,
  list: [
    {
      umbrella_id: 1001,
      code: "UMB-001",
      total_rentals: 15,
      last_rented_at: "2024-01-20 14:30:00"
    }
  ]
}
```

---

## 代码模板

```javascript
// api/station.js
import request from '@/utils/request'

/**
 * 获取附近站点列表
 * @param {number} latitude - 纬度
 * @param {number} longitude - 经度
 * @param {number} radius - 搜索半径（米）
 * @param {number} pageNum - 页码
 * @param {number} pageSize - 每页条数
 */
export const getNearbyStations = (latitude, longitude, radius, pageNum, pageSize) => {
  return request.get('/stations/nearby', {
    latitude,
    longitude,
    radius,
    page_num: pageNum,
    page_size: pageSize
  })
}

/**
 * 获取站点详情
 * @param {number} stationId - 站点ID
 */
export const getStationDetail = (stationId) => {
  return request.get(`/stations/${stationId}`)
}

/**
 * 获取站点可用雨伞列表
 * @param {number} stationId - 站点ID
 * @param {number} pageNum - 页码
 * @param {number} pageSize - 每页条数
 */
export const getStationUmbrellas = (stationId, pageNum, pageSize) => {
  return request.get(`/stations/${stationId}/umbrellas`, {
    page_num: pageNum,
    page_size: pageSize
  })
}
```

## 输出要求
- 文件路径：api/station.js
- 使用驼峰命名参数（page_num → pageNum）
```

---

## 2.3 雨伞模块API

```markdown
【创建雨伞API模块】

你是一个uniapp API开发者。

## API详情

### 1. 雨伞扫码查询（GET）
GET /api/v1/umbrellas/scan

**权限**：需要登录

**请求参数**（Query String）：
| 参数 | 类型 | 必填 | 说明 |
|-----|------|------|------|
| code | string | 是 | 雨伞编码（二维码扫描结果） |

**响应数据**：
```javascript
{
  umbrella_id: 1001,
  code: "UMB-001",
  status: "AVAILABLE",
  station: {
    station_id: 1,
    name: "中关村地铁站A站点",
    address: "中关村地铁站A出口"
  },
  total_rentals: 15,
  can_borrow: true,
  unavailable_reason: ""
}
```

**响应字段说明**：
| 字段 | 类型 | 说明 |
|-----|------|------|
| umbrella_id | int | 雨伞ID |
| code | string | 雨伞编码 |
| status | string | 雨伞状态（AVAILABLE/BORROWED/LOST） |
| station | object | 所在站点信息 |
| total_rentals | int | 累计借出次数 |
| can_borrow | boolean | 是否可借 |
| unavailable_reason | string | 不可借原因 |

---

### 2. 雨伞扫码验证（POST）
POST /api/v1/umbrellas/scan

**权限**：需要登录

**请求体**：
| 参数 | 类型 | 必填 | 说明 |
|-----|------|------|------|
| umbrella_code | string | 是 | 雨伞编码 |
| station_id | int | 是 | 当前所在站点ID |

**响应数据**：
```javascript
{
  umbrella_id: 1001,
  umbrella_code: "UMB-001",
  status: "AVAILABLE",
  can_borrow: true,
  unavailable_reason: "",
  station: {
    station_id: 1,
    name: "中关村地铁站A站点",
    address: "中关村地铁站A出口"
  }
}
```

---

### 3. 雨伞状态查询
GET /api/v1/umbrellas/{umbrella_id}

**权限**：无需登录

**路径参数**：
| 参数 | 类型 | 必填 | 说明 |
|-----|------|------|------|
| umbrella_id | int | 是 | 雨伞ID |

**响应数据**：
```javascript
{
  umbrella_id: 1001,
  code: "UMB-001",
  status: "AVAILABLE",
  station_id: 1,
  total_rentals: 15,
  created_at: "2024-01-01 10:00:00",
  updated_at: "2024-01-20 14:30:00"
}
```

---

## 代码模板

```javascript
// api/umbrella.js
import request from '@/utils/request'

/**
 * 扫码查询雨伞信息（GET）
 * @param {string} code - 雨伞编码
 */
export const scanUmbrella = (code) => {
  return request.get('/umbrellas/scan', { code })
}

/**
 * 扫码验证（POST，借伞前校验）
 * @param {string} umbrellaCode - 雨伞编码
 * @param {number} stationId - 站点ID
 */
export const validateUmbrella = (umbrellaCode, stationId) => {
  return request.post('/umbrellas/scan', {
    umbrella_code: umbrellaCode,
    station_id: stationId
  })
}

/**
 * 获取雨伞详情
 * @param {number} umbrellaId - 雨伞ID
 */
export const getUmbrellaDetail = (umbrellaId) => {
  return request.get(`/umbrellas/${umbrellaId}`)
}
```

## 输出要求
- 文件路径：api/umbrella.js
- GET和POST的scan接口要区分命名
- 验证接口需要Authorization头
```

---

## 2.4 借伞模块API

```markdown
【创建借伞API模块】

你是一个uniapp API开发者。

## API详情

### 1. 借伞前校验
GET /api/v1/umbrellas/borrow/check

**权限**：需要登录

**响应数据**：
```javascript
{
  can_borrow: true,
  reasons: [],
  user_credit: {
    score: 85,
    level: "NORMAL"
  },
  active_order: null
}
```

**响应字段说明**：
| 字段 | 类型 | 说明 |
|-----|------|------|
| can_borrow | boolean | 是否可借伞 |
| reasons | array | 不可借原因列表 |
| user_credit | object | 用户信用信息 |
| active_order | object | 进行中订单（借出中时不为空） |

**active_order 结构**：
```javascript
{
  order_id: 5001,
  started_at: "2024-01-20 15:30:00",
  umbrella_code: "UMB-001",
  station_borrow_name: "中关村地铁站A站点"
}
```

**不可借原因**：
- 信用分低于60分
- 存在进行中的借伞订单
- 信用等级已被冻结

---

### 2. 创建借伞订单
POST /api/v1/umbrellas/borrow

**权限**：需要登录

**请求体**：
| 参数 | 类型 | 必填 | 说明 |
|-----|------|------|------|
| umbrella_code | string | 是 | 雨伞编码 |
| station_borrow_id | int | 是 | 借伞站点ID |

**响应数据**：
```javascript
{
  order_id: 5001,
  order_no: "RENT202401200001",
  umbrella_code: "UMB-001",
  station_borrow_id: 1,
  started_at: "2024-01-20 15:30:00",
  status: "RENTING"
}
```

**响应字段说明**：
| 字段 | 类型 | 说明 |
|-----|------|------|
| order_id | int | 订单ID |
| order_no | string | 订单号（格式：RENT+日期+序号） |
| umbrella_code | string | 雨伞编码 |
| station_borrow_id | int | 借伞站点ID |
| started_at | string | 借伞时间 |
| status | string | 订单状态（RENTING/RETURNED） |

**借伞规则**：
- 信用分低于60分禁止借伞
- 存在进行中的借伞订单时禁止重复借伞
- 雨伞状态必须为AVAILABLE
- 雨伞不能是LOST状态

---

## 代码模板

```javascript
// api/borrow.js
import request from '@/utils/request'

/**
 * 借伞前校验
 */
export const checkBorrow = () => {
  return request.get('/umbrellas/borrow/check')
}

/**
 * 创建借伞订单
 * @param {string} umbrellaCode - 雨伞编码
 * @param {number} stationBorrowId - 借伞站点ID
 */
export const createBorrowOrder = (umbrellaCode, stationBorrowId) => {
  return request.post('/umbrellas/borrow', {
    umbrella_code: umbrellaCode,
    station_borrow_id: stationBorrowId
  })
}
```

## 输出要求
- 文件路径：api/borrow.js
- 都需要Authorization头
- 借伞前先调用校验接口
```

---

## 2.5 还伞模块API

```markdown
【创建还伞API模块】

你是一个uniapp API开发者。

## API详情

### 1. 还伞操作
POST /api/v1/umbrellas/return_

**权限**：需要登录

**请求体**：
| 参数 | 类型 | 必填 | 说明 |
|-----|------|------|------|
| order_id | int | 是 | 订单ID |
| station_return_id | int | 是 | 还伞站点ID |

**响应数据**：
```javascript
{
  order_id: 5001,
  order_no: "RENT202401200001",
  status: "RETURNED",
  ended_at: "2024-01-21 10:30:00",
  is_overdue: false,
  overdue_hours: 0,
  credit_change: 1,
  credit_score_after: 86,
  credit_level_after: "NORMAL",
  umbrella_code: "UMB-001",
  station_return_id: 2
}
```

**响应字段说明**：
| 字段 | 类型 | 说明 |
|-----|------|------|
| order_id | int | 订单ID |
| order_no | string | 订单号 |
| status | string | 订单状态 |
| ended_at | string | 还伞时间 |
| is_overdue | boolean | 是否逾期 |
| overdue_hours | decimal | 逾期时长（小时） |
| credit_change | int | 信用分变化 |
| credit_score_after | int | 还伞后信用分 |
| credit_level_after | string | 还伞后信用等级 |
| umbrella_code | string | 雨伞编码 |
| station_return_id | int | 还伞站点ID |

**还伞规则**：
- 订单状态必须为RENTING
- 还伞站点必须是NORMAL状态

**信用分变化规则**：
| 行为 | 信用分变化 |
|------|------------|
| 按时归还（≤24h） | +1 分 |
| 第3/6/9次归还里程碑 | +3 分 |
| 连续10次按时归还 | +5 分 |
| 逾期≤24h归还 | -5 分 |
| 逾期>24h归还 | -20 分 |
| 超7天未还（强制买断） | -50 分 |

---

### 2. 还伞结果查询
GET /api/v1/umbrellas/return_/result

**权限**：需要登录

**请求参数**（Query String）：
| 参数 | 类型 | 必填 | 说明 |
|-----|------|------|------|
| order_id | int | 是 | 订单ID |

**响应数据**：
```javascript
{
  order: {
    order_id: 5001,
    order_no: "RENT202401200001",
    borrow_station: "中关村地铁站A站点",
    return_station: "西直门地铁站B站点",
    started_at: "2024-01-20 15:30:00",
    ended_at: "2024-01-21 10:30:00",
    duration_hours: 19.0,
    is_overdue: false,
    overdue_hours: 0
  },
  credit: {
    credit_before: 85,
    credit_after: 86,
    change_amount: 1,
    level_before: "NORMAL",
    level_after: "NORMAL",
    change_reason: "按时归还，信用分+1"
  }
}
```

---

## 代码模板

```javascript
// api/return.js
import request from '@/utils/request'

/**
 * 还伞操作
 * @param {number} orderId - 订单ID
 * @param {number} stationReturnId - 还伞站点ID
 */
export const returnUmbrella = (orderId, stationReturnId) => {
  return request.post('/umbrellas/return_', {
    order_id: orderId,
    station_return_id: stationReturnId
  })
}

/**
 * 还伞结果查询
 * @param {number} orderId - 订单ID
 */
export const getReturnResult = (orderId) => {
  return request.get('/umbrellas/return_/result', { order_id: orderId })
}
```

## 输出要求
- 文件路径：api/return.js
- 都需要Authorization头
- station_return_id是必填参数
```

---

## 2.6 订单模块API

```markdown
【创建订单API模块】

你是一个uniapp API开发者。

## API详情

### 1. 用户订单列表查询
GET /api/v1/orders

**权限**：需要登录

**请求参数**（Query String）：
| 参数 | 类型 | 必填 | 默认值 | 说明 |
|-----|------|------|--------|------|
| page_num | int | 否 | 1 | 页码 |
| page_size | int | 否 | 10 | 每页条数，最大100 |
| status | string | 否 | 空 | 订单状态筛选（RENTING/RETURNED/空=全部） |

**响应数据**：
```javascript
{
  total: 10,
  pages: 1,
  page_num: 1,
  page_size: 10,
  list: [
    {
      order_id: 5001,
      order_no: "RENT202401200001",
      umbrella_code: "UMB-001",
      station_borrow_name: "中关村地铁站A站点",
      station_return_name: "西直门地铁站B站点",
      status: "RETURNED",
      started_at: "2024-01-20 15:30:00",
      ended_at: "2024-01-21 10:30:00",
      is_overdue: false,
      created_at: "2024-01-20 15:30:00"
    }
  ]
}
```

---

### 2. 单个订单详情查询
GET /api/v1/orders/{order_id}

**权限**：需要登录

**路径参数**：
| 参数 | 类型 | 必填 | 说明 |
|-----|------|------|------|
| order_id | int | 是 | 订单ID |

**响应数据**：
```javascript
{
  order_id: 5001,
  order_no: "RENT202401200001",
  user_id: 1001,
  umbrella: {
    code: "UMB-001",
    total_rentals: 15
  },
  borrow_station: {
    station_id: 1,
    name: "中关村地铁站A站点",
    address: "中关村地铁站A出口"
  },
  return_station: {
    station_id: 2,
    name: "西直门地铁站B站点",
    address: "西直门地铁站B出口"
  },
  status: "RETURNED",
  started_at: "2024-01-20 15:30:00",
  ended_at: "2024-01-21 10:30:00",
  duration_hours: 19.0,
  is_overdue: false,
  overdue_hours: 0,
  credit_deducted: false,
  created_at: "2024-01-20 15:30:00",
  updated_at: "2024-01-21 10:30:00"
}
```

---

### 3. 获取当前进行中订单
GET /api/v1/orders/current

**权限**：需要登录

**响应数据（有进行中订单）**：
```javascript
{
  order_id: 5001,
  order_no: "RENT202401200001",
  umbrella_code: "UMB-001",
  station_borrow_name: "中关村地铁站A站点",
  started_at: "2024-01-20 15:30:00",
  elapsed_hours: 5.5
}
```

**响应数据（无进行中订单）**：
```javascript
null
```

---

## 代码模板

```javascript
// api/order.js
import request from '@/utils/request'

/**
 * 获取订单列表
 * @param {number} pageNum - 页码
 * @param {number} pageSize - 每页条数
 * @param {string} status - 订单状态筛选（可选）
 */
export const getOrderList = (pageNum, pageSize, status) => {
  return request.get('/orders', {
    page_num: pageNum,
    page_size: pageSize,
    status: status || ''
  })
}

/**
 * 获取订单详情
 * @param {number} orderId - 订单ID
 */
export const getOrderDetail = (orderId) => {
  return request.get(`/orders/${orderId}`)
}

/**
 * 获取当前进行中订单
 */
export const getCurrentOrder = () => {
  return request.get('/orders/current')
}
```

## 输出要求
- 文件路径：api/order.js
- 都需要Authorization头
- 订单列表支持状态筛选
```

---

# 第三部分：页面层

---

## 3.1 登录页

```markdown
【创建登录页】

你是一个uniapp页面开发者。

## 页面信息
- 页面名称：微信登录页
- 页面路径：pages/login/login.vue
- 页面功能：微信授权登录

## 关联API
- API：wxLogin(jsCode, nickname, avatar)
- API文件：api/user.js

## 页面结构
```
┌─────────────────────┐
│     Logo区域         │
│   共享雨伞 图标      │
├─────────────────────┤
│     标题文字        │
│   "便捷借伞，信用出行" │
├─────────────────────┤
│   登录按钮          │
│  [微信授权登录]     │
├─────────────────────┤
│   服务协议提示      │
│  "登录即代表同意..." │
└─────────────────────┘
```

## 业务流程
```
1. 页面加载完成
      ↓
2. 显示登录界面
      ↓
3. 用户点击"微信授权登录"
      ↓
4. uni.login() 获取 jsCode
      ↓
5. uni.getUserProfile() 获取昵称和头像（可选）
      ↓
6. 调用 wxLogin(jsCode, nickname, avatar)
      ↓
7. 登录成功：
   - 保存 token: uni.setStorageSync('token', 'Bearer ' + res.token)
   - 保存 userInfo
   - 判断 is_new_user
      ├─ 新用户 → 跳转首页
      └─ 老用户 → 跳转首页
      ↓
8. 登录失败：uni.showToast 显示错误信息
```

## 代码模板

```vue
<template>
  <view class="login-container">
    <view class="logo-area">
      <image class="logo" src="/static/logo.png" />
      <text class="title">共享雨伞</text>
      <text class="subtitle">便捷借伞，信用出行</text>
    </view>
    
    <button 
      class="login-btn" 
      @click="handleLogin"
      :loading="loading"
    >
      微信授权登录
    </button>
    
    <text class="agreement">
      登录即代表同意《服务协议》和《隐私政策》
    </text>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { wxLogin } from '@/api/user'
import { TOKEN_KEY, USER_INFO_KEY } from '@/utils/request'

const loading = ref(false)

const handleLogin = async () => {
  if (loading.value) return
  
  loading.value = true
  
  try {
    // 1. 获取微信登录凭证
    const loginRes = await uni.login({ provider: 'weixin' })
    const jsCode = loginRes.code
    
    // 2. 获取用户信息（昵称、头像）
    let nickname = ''
    let avatar = ''
    try {
      const userProfile = await uni.getUserProfile({
        desc: '用于完善用户资料',
        lang: 'zh_CN'
      })
      nickname = userProfile.userInfo.nickName
      avatar = userProfile.userInfo.avatarUrl
    } catch (e) {
      // 用户拒绝授权，使用默认信息
    }
    
    // 3. 调用登录接口
    const res = await wxLogin(jsCode, nickname, avatar)
    
    // 4. 保存登录信息
    uni.setStorageSync(TOKEN_KEY, res.token)
    uni.setStorageSync(USER_INFO_KEY, {
      user_id: res.user_id,
      nickname: nickname,
      avatar: avatar,
      credit_score: res.credit_score,
      credit_level: res.credit_level
    })
    
    // 5. 跳转首页
    uni.reLaunch({ url: '/pages/index/index' })
    
  } catch (error) {
    uni.showToast({
      title: error.msg || '登录失败',
      icon: 'none'
    })
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 200rpx 60rpx;
  min-height: 100vh;
  background: linear-gradient(180deg, #1890ff 0%, #ffffff 100%);
}

.logo-area {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 200rpx;
}

.logo {
  width: 180rpx;
  height: 180rpx;
  border-radius: 36rpx;
}

.title {
  font-size: 48rpx;
  font-weight: bold;
  color: #333;
  margin-top: 30rpx;
}

.subtitle {
  font-size: 28rpx;
  color: #666;
  margin-top: 16rpx;
}

.login-btn {
  width: 600rpx;
  height: 96rpx;
  line-height: 96rpx;
  background: #07c160;
  color: #fff;
  border-radius: 48rpx;
  font-size: 34rpx;
  font-weight: 500;
}

.agreement {
  font-size: 24rpx;
  color: #999;
  margin-top: 60rpx;
}
</style>
```

## 输出要求
- 文件路径：pages/login/login.vue
- 使用 Vue3 <script setup>
- 需要wx-login组件
- 登录中显示loading
- 失败显示错误提示
```

---

## 3.2 首页

```markdown
【创建首页】

你是一个uniapp页面开发者。

## 页面信息
- 页面名称：首页
- 页面路径：pages/index/index.vue
- 页面功能：展示附近站点地图，实现借伞入口

## 关联API
- API：getNearbyStations(lat, lng, radius, pageNum, pageSize)
- API：getCurrentOrder()
- API文件：api/station.js, api/order.js

## 页面结构
```
┌─────────────────────────────┐
│       搜索框/标题栏          │
├─────────────────────────────┤
│        地图组件              │
│     显示用户位置和站点        │
├─────────────────────────────┤
│     附近站点列表（可展开）    │
├─────────────────────────────┤
│       底部操作按钮           │
│   [有订单: 去还伞]           │
│   [无订单: 去借伞]           │
└─────────────────────────────┘
```

## 数据流
```
onShow时:
  1. 获取用户位置 uni.getLocation()
  2. 调用 getNearbyStations() 获取附近站点
  3. 调用 getCurrentOrder() 获取进行中订单
  4. 更新 markers 站点标记
```

## 代码模板

```vue
<template>
  <view class="index-container">
    <!-- 地图区域 -->
    <map 
      id="map"
      class="map-area"
      :latitude="latitude"
      :longitude="longitude"
      :markers="markers"
      show-location
      @markertap="onMarkerTap"
    />
    
    <!-- 站点列表 -->
    <view class="station-list" v-if="stationList.length > 0">
      <scroll-view scroll-x class="scroll-box">
        <view 
          class="station-card" 
          v-for="item in stationList" 
          :key="item.station_id"
          @click="goToStation(item)"
        >
          <text class="station-name">{{ item.name }}</text>
          <text class="station-distance">{{ formatDistance(item.distance) }}</text>
          <text class="station-umbrellas">可借: {{ item.available_umbrellas }}</text>
        </view>
      </scroll-view>
    </view>
    
    <!-- 底部操作按钮 -->
    <view class="bottom-action">
      <button 
        class="action-btn"
        :class="{ 'return-btn': hasOrder, 'borrow-btn': !hasOrder }"
        @click="handleAction"
      >
        {{ hasOrder ? '去还伞' : '去借伞' }}
      </button>
    </view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getNearbyStations } from '@/api/station'
import { getCurrentOrder } from '@/api/order'

const latitude = ref(39.904200)
const longitude = ref(116.407414)
const markers = ref([])
const stationList = ref([])
const hasOrder = ref(false)
const currentOrder = ref(null)

const loadData = async () => {
  // 获取位置
  const location = await uni.getLocation({ type: 'wgs84' })
  latitude.value = location.latitude
  longitude.value = location.longitude
  
  // 获取附近站点
  const stationRes = await getNearbyStations(
    latitude.value, 
    longitude.value, 
    2000, 
    1, 
    10
  )
  stationList.value = stationRes.list
  markers.value = stationRes.list.map((item, index) => ({
    id: item.station_id,
    latitude: item.latitude,
    longitude: item.longitude,
    iconPath: '/static/marker.png',
    width: 40,
    height: 40,
    callout: {
      content: `${item.name}\n可借: ${item.available_umbrellas}`,
      padding: 10,
      borderRadius: 8,
      display: 'ALWAYS'
    }
  }))
  
  // 获取进行中订单
  const orderRes = await getCurrentOrder()
  hasOrder.value = !!orderRes
  currentOrder.value = orderRes
}

const handleAction = () => {
  if (hasOrder.value) {
    uni.navigateTo({ url: '/pages/return/index' })
  } else {
    uni.navigateTo({ url: '/pages/borrow/scan' })
  }
}

onMounted(() => {
  loadData()
})
</script>
```

## 输出要求
- 文件路径：pages/index/index.vue
- 使用 Vue3 <script setup>
- 展示地图和站点标记
- 根据是否有订单显示不同按钮
```

---

## 3.3 扫码页

```markdown
【创建扫码页】

你是一个uniapp页面开发者。

## 页面信息
- 页面名称：扫码页
- 页面路径：pages/borrow/scan.vue
- 页面功能：扫描雨伞二维码并验证

## 关联API
- API：scanUmbrella(code)
- API：validateUmbrella(umbrellaCode, stationId)
- API文件：api/umbrella.js

## 页面结构
```
┌─────────────────────────────┐
│       标题: 扫描雨伞          │
├─────────────────────────────┤
│      扫描按钮区域            │
│   ┌─────────────────────┐   │
│   │    [  📷  扫描  ]   │   │
│   └─────────────────────┘   │
├─────────────────────────────┤
│      扫描结果展示            │
│   雨伞编码: UMB-001         │
│   状态: ✓ 可借              │
│   站点: xxx                 │
├─────────────────────────────┤
│      底部按钮               │
│   [确认借伞] 或 [重新扫描]   │
└─────────────────────────────┘
```

## 业务流程
```
1. 用户点击扫描按钮
      ↓
2. uni.scanCode({ type: 'qrCode' })
      ↓
3. 解析雨伞编码
      ↓
4. 调用 validateUmbrella(code, stationId)
      ↓
5. 显示验证结果：
   - can_borrow = true: 显示"可借"，底部按钮"确认借伞"
   - can_borrow = false: 显示原因，底部按钮"重新扫描"
```

## 输出要求
- 文件路径：pages/borrow/scan.vue
- 支持 qrCode, barcode
- 扫描类型只处理雨伞编码格式
```

---

## 3.4 确认借伞页

```markdown
【创建确认借伞页】

你是一个uniapp页面开发者。

## 页面信息
- 页面名称：确认借伞页
- 页面路径：pages/borrow/confirm.vue
- 页面功能：确认借伞信息并创建订单

## 关联API
- API：createBorrowOrder(umbrellaCode, stationBorrowId)
- API文件：api/borrow.js

## 页面结构
```
┌─────────────────────────────┐
│       标题: 确认借伞          │
├─────────────────────────────┤
│      雨伞信息卡片            │
│   编码: UMB-001            │
│   状态: ✓ 正常             │
├─────────────────────────────┤
│      借伞站点信息            │
│   站点: xxx地铁站A出口       │
├─────────────────────────────┤
│      用户信用信息            │
│   信用分: 85 分             │
│   等级: 一般                │
├─────────────────────────────┤
│      底部按钮               │
│   [确认借伞]                │
└─────────────────────────────┘
```

## 业务流程
```
1. 接收参数: umbrellaCode, stationId, stationName
      ↓
2. 显示借伞信息卡片
      ↓
3. 用户点击"确认借伞"
      ↓
4. 调用 createBorrowOrder(umbrellaCode, stationId)
      ↓
5. 成功 → 跳转订单详情页
6. 失败 → 显示错误提示
```

## 输出要求
- 文件路径：pages/borrow/confirm.vue
- 清晰展示所有借伞信息
- 点击按钮后有loading状态
```

---

## 3.5 还伞页

```markdown
【创建还伞页】

你是一个uniapp页面开发者。

## 页面信息
- 页面名称：还伞页
- 页面路径：pages/return/index.vue
- 页面功能：用户还伞操作

## 关联API
- API：returnUmbrella(orderId, stationReturnId)
- API：getNearbyStations()
- API文件：api/return.js, api/station.js

## 页面结构
```
┌─────────────────────────────┐
│       标题: 还伞              │
├─────────────────────────────┤
│      当前借伞信息             │
│   借于: xxx站点             │
│   时间: 2024-01-20 15:30    │
│   时长: 5.5 小时            │
├─────────────────────────────┤
│      选择还伞站点            │
│   [📍 选择附近站点]          │
│   或                       │
│   ┌─────────────────────┐   │
│   │  xxx地铁站B  500m   │   │
│   │  可用: 10把  ✓      │   │
│   └─────────────────────┘   │
├─────────────────────────────┤
│      底部按钮               │
│   [确认还伞]               │
└─────────────────────────────┘
```

## 业务流程
```
1. onShow时获取当前订单
      ↓
2. 显示借伞信息
      ↓
3. 用户选择还伞站点（地图选点或列表选择）
      ↓
4. 调用 returnUmbrella(orderId, stationId)
      ↓
5. 成功 → 显示还伞结果弹窗：
   - 信用分变化
   - 是否逾期
      ↓
6. 点击"完成" → 跳转订单列表
```

## 输出要求
- 文件路径：pages/return/index.vue
- 支持地图选点和列表选择
- 还伞结果弹窗展示信用分变化
```

---

## 3.6 订单列表页

```markdown
【创建订单列表页】

你是一个uniapp页面开发者。

## 页面信息
- 页面名称：订单列表页
- 页面路径：pages/order/list.vue
- 页面功能：展示用户所有订单

## 关联API
- API：getOrderList(pageNum, pageSize, status)
- API文件：api/order.js

## 页面结构
```
┌─────────────────────────────┐
│    Tab: [全部] [借出中] [已归还] │
├─────────────────────────────┤
│      下拉刷新               │
├─────────────────────────────┤
│      订单卡片列表            │
│   ┌─────────────────────┐   │
│   │  订单: RENT2024...  │   │
│   │  伞: UMB-001       │   │
│   │  中关村 → 西直门    │   │
│   │  [已归还]  2024-.. │   │
│   └─────────────────────┘   │
├─────────────────────────────┤
│      上拉加载更多           │
└─────────────────────────────┘
```

## 数据流
```
下拉刷新:
  - 重置 pageNum = 1
  - 清空列表
  - 重新请求数据

上拉加载:
  - pageNum++
  - 请求数据
  - 追加到列表

Tab切换:
  - 重置 pageNum = 1
  - 清空列表
  - 重新请求数据（带status筛选）
```

## 输出要求
- 文件路径：pages/order/list.vue
- 支持 Tab 筛选
- 支持下拉刷新和上拉加载
- 订单卡片展示关键信息
```

---

## 3.7 订单详情页

```markdown
【创建订单详情页】

你是一个uniapp页面开发者。

## 页面信息
- 页面名称：订单详情页
- 页面路径：pages/order/detail.vue
- 页面功能：展示订单详细信息

## 关联API
- API：getOrderDetail(orderId)
- API文件：api/order.js

## 页面结构

### 借出中订单 (RENTING)
```
┌─────────────────────────────┐
│    状态: [借出中]           │
├─────────────────────────────┤
│      雨伞信息               │
│   编码: UMB-001            │
│   借出次数: 15 次           │
├─────────────────────────────┤
│      借伞信息               │
│   站点: xxx地铁站A出口      │
│   时间: 2024-01-20 15:30   │
│   时长: 5.5 小时            │
├─────────────────────────────┤
│      操作按钮               │
│   [去还伞]                  │
└─────────────────────────────┘
```

### 已归还订单 (RETURNED)
```
┌─────────────────────────────┐
│    状态: [已归还]           │
├─────────────────────────────┤
│      雨伞信息               │
│   编码: UMB-001            │
│   借出次数: 15 次           │
├─────────────────────────────┤
│      借伞信息               │
│   站点: xxx地铁站A出口      │
│   时间: 2024-01-20 15:30   │
├─────────────────────────────┤
│      还伞信息               │
│   站点: yyy地铁站B出口      │
│   时间: 2024-01-21 10:30   │
│   时长: 19.0 小时           │
├─────────────────────────────┤
│      信用变化               │
│   +1 分（按时归还）         │
└─────────────────────────────┘
```

## 输出要求
- 文件路径：pages/order/detail.vue
- 根据订单状态展示不同内容
- 点击订单卡片跳转到详情页
```

---

## 3.8 个人中心页

```markdown
【创建个人中心页】

你是一个uniapp页面开发者。

## 页面信息
- 页面名称：个人中心
- 页面路径：pages/profile/index.vue
- 页面功能：用户信息展示和设置

## 关联API
- API：getProfile()
- API：getCredit()
- API文件：api/user.js

## 页面结构
```
┌─────────────────────────────┐
│      顶部用户信息区          │
│   ┌─────────────────────┐   │
│   │ [头像]              │   │
│   │   小明              │   │
│   │   信用分: 85 分     │   │
│   │   等级: 一般         │   │
│   └─────────────────────┘   │
├─────────────────────────────┤
│      信用等级卡片            │
│   [优秀] [良好] [一般]...   │
│   进度条展示                │
├─────────────────────────────┤
│      统计区                 │
│   借伞 5次 | 还伞 4次 | 连续3次│
├─────────────────────────────┤
│      菜单列表               │
│   📋 进行中的订单            │
│   📋 全部订单               │
│   ❓ 使用帮助               │
│   ℹ️ 关于我们               │
├─────────────────────────────┤
│      退出登录按钮           │
│   [退出登录]                │
└─────────────────────────────┘
```

## 输出要求
- 文件路径：pages/profile/index.vue
- 清晰展示用户信息和信用等级
- 点击菜单跳转对应页面
- 退出登录调用 auth.logout()
```

---

# 第四部分：组件层

---

## 4.1 信用分展示组件

```markdown
【创建信用分展示组件】

你是一个Vue组件开发者。

## 组件信息
- 组件名称：CreditScore
- 组件路径：components/CreditScore/CreditScore.vue
- 组件功能：展示用户信用分和等级

## Props
| 参数 | 类型 | 必填 | 默认值 | 说明 |
|-----|------|------|--------|------|
| score | Number | 是 | - | 信用分 |
| level | String | 是 | - | 信用等级 |
| showDetail | Boolean | 否 | true | 是否显示详情 |

## 组件结构
```
┌─────────────────────────┐
│       85 分             │  ← 大字显示分数
├─────────────────────────┤
│   一般    NORMAL        │  ← 等级名称
├─────────────────────────┤
│  ████████████░░░░░░    │  ← 进度条
│   60      80   100  120 │  ← 刻度
├─────────────────────────┤
│   可惜xx分升级          │  ← 可选详情
└─────────────────────────┘
```

## 等级颜色
| 等级 | 颜色 | RGB |
|-----|------|------|
| EXCELLENT | 金色 | #FFD700 |
| GOOD | 绿色 | #52c41a |
| NORMAL | 蓝色 | #1890ff |
| WARNING | 橙色 | #faad14 |
| FROZEN | 红色 | #ff4d4f |

## 代码模板

```vue
<template>
  <view class="credit-score">
    <view class="score-circle" :style="{ borderColor: levelColor }">
      <text class="score-value">{{ score }}</text>
      <text class="score-label">分</text>
    </view>
    
    <view class="level-info">
      <text class="level-name" :style="{ color: levelColor }">
        {{ formatLevel(level) }}
      </text>
      
      <view class="progress-bar">
        <view 
          class="progress-fill"
          :style="{ 
            width: `${Math.min(score / 150 * 100, 100)}%`,
            background: levelColor 
          }"
        />
      </view>
      
      <text class="next-level" v-if="score < 120">
        再得 {{ 120 - score }} 分升级为 {{ formatLevel('EXCELLENT') }}
      </text>
    </view>
  </view>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  score: { type: Number, required: true },
  level: { type: String, required: true },
  showDetail: { type: Boolean, default: true }
})

const levelColor = computed(() => {
  const colors = {
    EXCELLENT: '#FFD700',
    GOOD: '#52c41a',
    NORMAL: '#1890ff',
    WARNING: '#faad14',
    FROZEN: '#ff4d4f'
  }
  return colors[props.level] || '#1890ff'
})

const formatLevel = (level) => {
  const names = {
    EXCELLENT: '优秀',
    GOOD: '良好',
    NORMAL: '一般',
    WARNING: '警告',
    FROZEN: '冻结'
  }
  return names[level] || level
}
</script>

<style scoped>
.credit-score {
  display: flex;
  align-items: center;
  padding: 30rpx;
  background: #fff;
  border-radius: 16rpx;
}

.score-circle {
  width: 120rpx;
  height: 120rpx;
  border-radius: 50%;
  border: 8rpx solid;
  display: flex;
  justify-content: center;
  align-items: baseline;
}

.score-value {
  font-size: 48rpx;
  font-weight: bold;
}

.score-label {
  font-size: 24rpx;
  color: #666;
  margin-bottom: 10rpx;
}

.level-info {
  margin-left: 30rpx;
  flex: 1;
}

.level-name {
  font-size: 32rpx;
  font-weight: 500;
}

.progress-bar {
  height: 12rpx;
  background: #eee;
  border-radius: 6rpx;
  margin: 16rpx 0;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  border-radius: 6rpx;
  transition: width 0.3s;
}

.next-level {
  font-size: 24rpx;
  color: #999;
}
</style>
```

## 输出要求
- 文件路径：components/CreditScore/CreditScore.vue
- 根据不同等级显示不同颜色
- 进度条展示分数进度
- 支持自定义样式
```

---

## 4.2 站点卡片组件

```markdown
【创建站点卡片组件】

你是一个Vue组件开发者。

## 组件信息
- 组件名称：StationCard
- 组件路径：components/StationCard/StationCard.vue
- 组件功能：展示站点信息的可点击卡片

## Props
| 参数 | 类型 | 必填 | 说明 |
|-----|------|------|------|
| station | Object | 是 | 站点信息对象 |

## station 对象结构
```javascript
{
  station_id: 1,
  name: "中关村地铁站A站点",
  latitude: 39.904567,
  longitude: 116.408123,
  level: "A",
  status: "NORMAL",
  address: "中关村地铁站A出口",
  contact: "010-12345678",
  distance: 150,
  available_umbrellas: 10
}
```

## 组件结构
```
┌─────────────────────────────────┐
│  🚩 中关村地铁站A站点        A   │  ← 名称 + 等级标签
├─────────────────────────────────┤
│  📍 中关村地铁站A出口             │  ← 地址
├─────────────────────────────────┤
│  📞 010-12345678     🚶 150米   │  ← 联系方式 + 距离
├─────────────────────────────────┤
│  ☂️ 可借: 10 把        [去借伞] │  ← 可用数量 + 操作按钮
└─────────────────────────────────┘
```

## 交互
- 点击卡片触发 @click 事件
- 点击"去借伞"按钮触发 @borrow 事件
- 站点不可用时显示灰色

## 输出要求
- 文件路径：components/StationCard/StationCard.vue
- 展示站点所有关键信息
- 支持禁用状态
```

---

## 4.3 订单卡片组件

```markdown
【创建订单卡片组件】

你是一个Vue组件开发者。

## 组件信息
- 组件名称：OrderCard
- 组件路径：components/OrderCard/OrderCard.vue
- 组件功能：展示订单信息的可点击卡片

## Props
| 参数 | 类型 | 必填 | 说明 |
|-----|------|------|------|
| order | Object | 是 | 订单信息对象 |

## order 对象结构
```javascript
{
  order_id: 5001,
  order_no: "RENT202401200001",
  umbrella_code: "UMB-001",
  station_borrow_name: "中关村地铁站A站点",
  station_return_name: "西直门地铁站B站点",
  status: "RETURNED",
  started_at: "2024-01-20 15:30:00",
  ended_at: "2024-01-21 10:30:00",
  is_overdue: false
}
```

## 组件结构
```
┌─────────────────────────────────┐
│  订单号: RENT202401200001    [标签]│  ← 状态标签
├─────────────────────────────────┤
│  ☂️ UMB-001              🕐 15:30│  ← 雨伞编码 + 借伞时间
├─────────────────────────────────┤
│  🚩 中关村地铁站A → 🚩 西直门B   │  ← 借还站点
├─────────────────────────────────┤
│  🕐 借: 01-20 15:30  │  🕐 还: 01-21│  ← 时间信息
│  ⏱️ 时长: 19.0h      │  ⚠️ 逾期    │
└─────────────────────────────────┘
```

## 状态标签颜色
| 状态 | 颜色 | 标签文字 |
|-----|------|---------|
| RENTING | 蓝色 | 借出中 |
| RETURNED | 绿色 | 已归还 |
| is_overdue=true | 红色 | 逾期 |

## 输出要求
- 文件路径：components/OrderCard/OrderCard.vue
- 点击卡片触发 @click 事件
- 根据状态显示不同颜色
```

---

# 第五部分：开发计划

---

## 5.1 开发阶段规划

### 阶段一：基础设施（1天）

| 序号 | 任务 | 文件路径 | 提示词编号 | 预计时间 |
|-----|------|---------|-----------|---------|
| 1.1 | 请求模块 | utils/request.js | 1.1 | 1h |
| 1.2 | 认证模块 | utils/auth.js | 1.2 | 1h |
| 1.3 | 常量定义 | utils/constants.js | 1.3 | 0.5h |
| 1.4 | 格式化工具 | utils/format.js | 1.4 | 0.5h |

### 阶段二：API服务层（1.5天）

| 序号 | 任务 | 文件路径 | 提示词编号 | 预计时间 |
|-----|------|---------|-----------|---------|
| 2.1 | 用户模块API | api/user.js | 2.1 | 1h |
| 2.2 | 站点模块API | api/station.js | 2.2 | 1h |
| 2.3 | 雨伞模块API | api/umbrella.js | 2.3 | 1h |
| 2.4 | 借伞模块API | api/borrow.js | 2.4 | 1h |
| 2.5 | 还伞模块API | api/return.js | 2.5 | 1h |
| 2.6 | 订单模块API | api/order.js | 2.6 | 1h |

### 阶段三：页面层（3天）

| 序号 | 任务 | 文件路径 | 提示词编号 | 预计时间 |
|-----|------|---------|-----------|---------|
| 3.1 | 登录页 | pages/login/login.vue | 3.1 | 2h |
| 3.2 | 首页 | pages/index/index.vue | 3.2 | 3h |
| 3.3 | 扫码页 | pages/borrow/scan.vue | 3.3 | 2h |
| 3.3 | 确认借伞页 | pages/borrow/confirm.vue | 3.4 | 1.5h |
| 3.4 | 还伞页 | pages/return/index.vue | 3.5 | 3h |
| 3.5 | 订单列表页 | pages/order/list.vue | 3.6 | 2h |
| 3.6 | 订单详情页 | pages/order/detail.vue | 3.7 | 2h |
| 3.7 | 个人中心页 | pages/profile/index.vue | 3.8 | 2h |

### 阶段四：组件层（1天）

| 序号 | 任务 | 文件路径 | 提示词编号 | 预计时间 |
|-----|------|---------|-----------|---------|
| 4.1 | 信用分组件 | components/CreditScore/CreditScore.vue | 4.1 | 2h |
| 4.2 | 站点卡片组件 | components/StationCard/StationCard.vue | 4.2 | 2h |
| 4.3 | 订单卡片组件 | components/OrderCard/OrderCard.vue | 4.3 | 2h |

### 阶段五：联调测试（2天）

| 序号 | 任务 | 说明 |
|-----|------|------|
| 5.1 | 接口联调 | 对接后端API，修复接口问题 |
| 5.2 | 页面跳转测试 | 验证完整业务流程 |
| 5.3 | 边界情况处理 | 空数据、网络错误、登录过期 |
| 5.4 | 真机测试 | 微信开发者工具测试 |

---

## 5.2 总时间估算

| 阶段 | 时间 |
|-----|------|
| 基础设施 | 1天 |
| API服务层 | 1.5天 |
| 页面层 | 3天 |
| 组件层 | 1天 |
| 联调测试 | 2天 |
| **合计** | **8.5天** |

---

## 5.3 提示词索引表

| 编号 | 提示词名称 | 文件路径 | 用途 |
|-----|----------|---------|------|
| 1.1 | 请求模块 | utils/request.js | 网络请求封装 |
| 1.2 | 认证模块 | utils/auth.js | 登录认证 |
| 1.3 | 常量定义 | utils/constants.js | 业务常量 |
| 1.4 | 格式化工具 | utils/format.js | 格式化函数 |
| 2.1 | 用户API | api/user.js | 用户模块 |
| 2.2 | 站点API | api/station.js | 站点模块 |
| 2.3 | 雨伞API | api/umbrella.js | 雨伞模块 |
| 2.4 | 借伞API | api/borrow.js | 借伞模块 |
| 2.5 | 还伞API | api/return.js | 还伞模块 |
| 2.6 | 订单API | api/order.js | 订单模块 |
| 3.1 | 登录页 | pages/login/login.vue | 登录 |
| 3.2 | 首页 | pages/index/index.vue | 首页 |
| 3.3 | 扫码页 | pages/borrow/scan.vue | 借伞-扫码 |
| 3.3 | 确认借伞页 | pages/borrow/confirm.vue | 借伞-确认 |
| 3.4 | 还伞页 | pages/return/index.vue | 还伞 |
| 3.5 | 订单列表页 | pages/order/list.vue | 订单列表 |
| 3.6 | 订单详情页 | pages/order/detail.vue | 订单详情 |
| 3.7 | 个人中心页 | pages/profile/index.vue | 个人中心 |
| 4.1 | 信用分组件 | components/CreditScore/CreditScore.vue | 信用展示 |
| 4.2 | 站点卡片组件 | components/StationCard/StationCard.vue | 站点卡片 |
| 4.3 | 订单卡片组件 | components/OrderCard/OrderCard.vue | 订单卡片 |

---

> 提示词库版本：V2.0
>
> 最后更新：2026-02-07
>
> **特点**：本文档已整合完整的API文档信息，前端开发者可直接复制提示词生成完整代码，无需查阅其他文档。
