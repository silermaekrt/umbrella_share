
## 文档8：共享雨伞API-通用模块
> **版本**：V5.0 | **最后更新**：2026-02-06
>
> **基础URL**：https://api.umbrella.example.com
>
> **关联错误码范围**：9000-9999（系统通用）
>
> **参考文档**：共享雨伞API-总览&公共规范
>
> **说明**：无用户个性化信息，全为系统静态配置/规则查询，前端可无登录调用

### 8.1 信用分等级计算规则查询
| 项目 | 内容 |
|-----|------|
| **接口名称** | 信用分等级计算规则查询 |
| **接口路径** | `/api/v1/rules/credit-levels` |
| **请求方式** | GET |
| **接口描述** | 查询信用分等级的定义、分数范围、各等级权益说明 |
| **权限** | 前端可调用 |

**请求参数**：无

**响应参数**
| 参数名 | 类型 | 说明 |
|-------|------|------|
| code | INT | 状态码 |
| msg | VARCHAR(255) | 状态信息 |
| data | ARRAY | 等级规则列表 |
| data[].level | VARCHAR(20) | 等级名称 |
| data[].min_score | INT | 最低分数 |
| data[].max_score | INT | 最高分数 |
| data[].description | VARCHAR(255) | 等级说明 |
| data[].benefits | ARRAY | 等级权益列表 |

**返回示例**
成功响应（200）：
```json
{
  "code": 200,
  "msg": "success",
  "data": [
    {
      "level": "EXCELLENT",
      "min_score": 120,
      "max_score": 150,
      "description": "信用极好",
      "benefits": ["可借2把", "雨伞优先选择"]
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
```

**业务规则约束**
- 该接口展示静态配置数据，不涉及用户个人信息
- 权益说明中的EXCELLENT和WARNING相关权益为V5.0预留，暂未落地

> **时间格式说明**：响应中无 DATETIME 类型字段

### 8.2 业务规则常量查询
| 项目 | 内容 |
|-----|------|
| **接口名称** | 业务规则常量查询 |
| **接口路径** | `/api/v1/rules/constants` |
| **请求方式** | GET |
| **接口描述** | 查询系统业务规则常量，包括信用分初始值、阈值、奖惩规则等 |
| **权限** | 前端可调用 |

**请求参数**：无

**响应参数**
| 参数名 | 类型 | 说明 |
|-------|------|------|
| code | INT | 状态码 |
| msg | VARCHAR(255) | 状态信息 |
| data | OBJECT | 业务规则常量 |
| data.credit | OBJECT | 信用分相关规则 |
| data.credit.initial_score | INT | 初始信用分 |
| data.credit.min_borrow_score | INT | 最低借伞信用分 |
| data.credit.max_score | INT | 信用分封顶值 |
| data.credit.on_time_return_bonus | INT | 按时归还加分 |
| data.credit.milestone_bonus | INT | 归还里程碑加分（第3、6次） |
| data.credit.consecutive_bonus | INT | 连续归还10次奖励 |
| data.credit.overdue_24h_deduct | INT | 逾期≤24h扣分 |
| data.credit.overdue_24h_plus_deduct | INT | 逾期>24h扣分 |
| data.credit.not_return_deduct | INT | 超7天未还扣分 |
| data.order | OBJECT | 订单相关规则 |
| data.order.overdue_threshold_hours | INT | 逾期判定时长（小时） |
| data.order.force_close_days | INT | 自动关闭天数 |
| data.order.check_interval_minutes | INT | 定时任务检测间隔（分钟） |

**返回示例**
成功响应（200）：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "credit": {
      "initial_score": 80,
      "min_borrow_score": 60,
      "max_score": 150,
      "on_time_return_bonus": 1,
      "milestone_bonus": 3,
      "consecutive_bonus": 5,
      "overdue_24h_deduct": 5,
      "overdue_24h_plus_deduct": 20,
      "not_return_deduct": 50
    },
    "order": {
      "overdue_threshold_hours": 24,
      "force_close_days": 7,
      "check_interval_minutes": 60
    }
  }
}
```

**业务规则约束**
- 该接口展示静态配置数据，不涉及用户个人信息
- 数据来源为数据库设计文档中的业务规则常量章节
