# 共享雨伞管理系统 - Mermaid 图片汇总

> 本文件包含论文中需要用到的Mermaid图表
> 请复制对应的代码到支持Mermaid的编辑器（如Typora、VSCode等）

---

## 图3-1：系统用例图

```mermaid
%%{init: {'theme': 'base', 'themeVariables': { 'primaryColor': '#1890ff', 'primaryTextColor': '#fff', 'primaryBorderColor': '#1890ff', 'lineColor': '#666', 'secondaryColor': '#07c160', 'tertiaryColor': '#f5f5f5'}}}%%
graph TD
    subgraph 普通用户
        UC1[微信登录] --> UC2[扫码借伞]
        UC2 --> UC3[扫码还伞]
        UC3 --> UC4[查看站点]
        UC4 --> UC5[查看订单]
        UC5 --> UC6[查看信用分]
        UC6 --> UC7[查看信用明细]
        UC7 --> UC8[提交报修]
        UC8 --> UC9[查看报修记录]
    end

    subgraph 管理员
        Admin1[用户管理]
        Admin2[站点管理]
        Admin3[雨伞管理]
        Admin4[订单管理]
        Admin5[报修审核]
        Admin6[数据统计]
    end

    系统((共享雨伞管理系统))
    系统 --> 普通用户
    系统 --> 管理员
```

---

## 图3-2：借伞业务流程图

```mermaid
%%{init: {'theme': 'base', 'themeVariables': { 'primaryColor': '#07c160', 'primaryTextColor': '#fff', 'lineColor': '#666'}}}%%
flowchart TD
    Start([用户扫码借伞]) --> A[解析雨伞二维码]
    A --> B{雨伞是否存在?}
    B -->|否| E1[提示：雨伞不存在]
    E1 --> End1([结束])
    
    B -->|是| C{雨伞状态=可用?}
    C -->|否| E2[提示：雨伞不可借]
    E2 --> End1
    
    C -->|是| D{用户有未还订单?}
    D -->|是| E3[提示：您有未还雨伞]
    E3 --> End1
    
    D -->|否| E{信用分>=60?}
    E -->|否| E4[提示：信用分过低]
    E4 --> End1
    
    E -->|是| F[创建借伞订单]
    F --> G[更新雨伞状态为已借出]
    G --> H[更新用户借伞次数]
    H --> I[返回借伞成功]
    I --> End([结束])
    
    style Start fill:#1890ff,color:#fff
    style End fill:#07c160,color:#fff
    style E1 fill:#ff4d4f,color:#fff
    style E2 fill:#ff4d4f,color:#fff
    style E3 fill:#ff4d4f,color:#fff
    style E4 fill:#ff4d4f,color:#fff
```

---

## 图3-3：还伞业务流程图

```mermaid
%%{init: {'theme': 'base', 'themeVariables': { 'primaryColor': '#07c160', 'primaryTextColor': '#fff', 'lineColor': '#666'}}}%%
flowchart TD
    Start([用户扫码还伞]) --> A[解析站点二维码]
    A --> B{站点是否存在?}
    B -->|否| E1[提示：站点不存在]
    E1 --> End1([结束])
    
    B -->|是| C{用户有待还订单?}
    C -->|否| E2[提示：无待还订单]
    E2 --> End1
    
    C -->|是| D[获取当前订单]
    D --> E{计算借伞时长}
    E --> F{是否超过24小时?}
    
    F -->|否| G[按时归还]
    G --> H[信用分+1分]
    H --> I{是否达到里程碑?}
    I -->|是| J[额外+3分]
    I -->|否| K{连续>=10次?}
    J --> L[更新用户还伞次数]
    K -->|是| M[额外+5分]
    K -->|否| L
    
    F -->|是| N[逾期归还]
    N --> O{逾期>24小时?}
    O -->|是| P[扣20分-恶意逾期]
    O -->|否| Q[扣5分-普通逾期]
    P --> R[扣除信用分]
    Q --> R
    
    L --> S[更新订单状态为已归还]
    M --> S
    R --> S
    S --> T[更新雨伞状态为可用]
    T --> U[返回还伞结果]
    U --> End([结束])
    
    style Start fill:#1890ff,color:#fff
    style End fill:#07c160,color:#fff
    style E1 fill:#ff4d4f,color:#fff
    style E2 fill:#ff4d4f,color:#fff
```

---

## 图4-1：系统总体架构图

```mermaid
%%{init: {'theme': 'base'}}%%
graph TB
    subgraph 客户端层
        WeChat[微信小程序] --> |HTTPS/JSON| CDN[CDN加速]
    end

    subgraph 前端服务层["前端 (uni-app + Vue 3 + Pinia)"]
        CDN --> UI[用户界面]
        UI --> State[Pinia状态管理]
        State --> Router[路由管理]
        Router --> API[API请求封装]
    end

    subgraph 安全层
        API --> JWT[JWT令牌认证]
    end

    subgraph 后端服务层["后端 (Django + DRF)"]
        JWT --> APIG[API网关]
        APIG --> User[用户模块]
        APIG --> Station[站点模块]
        APIG --> Umbrella[雨伞模块]
        APIG --> Borrow[借伞模块]
        APIG --> Return[还伞模块]
        APIG --> Order[订单模块]
        APIG --> Credit[信用分模块]
        APIG --> Report[报修模块]
    end

    subgraph 数据层
        User --> ORM1[Django ORM]
        Station --> ORM1
        Umbrella --> ORM1
        Order --> ORM1
        Credit --> ORM1
        Report --> ORM1
        ORM1 --> MySQL[(MySQL 8.0)]
    end

    subgraph 定时任务层
        Cron[django-cron<br/>定时任务] --> Order
    end

    style WeChat fill:#07c160,color:#fff
    style UI fill:#1890ff,color:#fff
    style APIG fill:#722ed1,color:#fff
    style MySQL fill:#faad14,color:#000
    style Cron fill:#eb2f96,color:#fff
```

---

## 图4-3：系统功能模块结构图

```mermaid
%%{init: {'theme': 'base', 'themeVariables': { 'primaryColor': '#1890ff', 'lineColor': '#666'}}}%%
graph TD
    Core((共享雨伞<br/>管理系统)) --> User[用户管理模块]
    Core --> Station[站点管理模块]
    Core --> Umbrella[雨伞管理模块]
    Core --> Borrow[借伞模块]
    Core --> Return[还伞模块]
    Core --> Order[订单管理模块]
    Core --> Credit[信用分模块]
    Core --> Report[报修模块]

    User --> U1[微信登录]
    User --> U2[用户信息]
    User --> U3[信用分查询]
    User --> U4[信用明细]

    Station --> S1[站点列表]
    Station --> S2[站点详情]
    Station --> S3[附近站点]
    Station --> S4[站点导航]

    Umbrella --> M1[雨伞查询]
    Umbrella --> M2[雨伞状态]
    Umbrella --> M3[雨伞统计]

    Borrow --> B1[扫码借伞]
    Borrow --> B2[借伞校验]
    Borrow --> B3[订单创建]

    Return --> R1[扫码还伞]
    Return --> R2[逾期检测]
    Return --> R3[信用计算]

    Order --> O1[订单列表]
    Order --> O2[订单详情]
    Order --> O3[当前订单]

    Credit --> C1[信用查询]
    Credit --> C2[等级计算]
    Credit --> C3[定时逾期检测]
    Credit --> C4[自动关闭超期]

    Report --> P1[提交报修]
    Report --> P2[报修列表]
    Report --> P3[报修审核]

    style Core fill:#1890ff,color:#fff
    style User fill:#07c160,color:#fff
    style Station fill:#1890ff,color:#fff
    style Umbrella fill:#722ed1,color:#fff
    style Borrow fill:#faad14,color:#000
    style Return fill:#faad14,color:#000
    style Order fill:#eb2f96,color:#fff
    style Credit fill:#13c2c2,color:#fff
    style Report fill:#fa8c16,color:#fff
```

---

## 图4-4：借伞活动图

```mermaid
%%{init: {'theme': 'base', 'themeVariables': { 'primaryColor': '#07c160', 'lineColor': '#666'}}}%%
flowchart TD
    START([开始借伞]) --> A[扫描雨伞二维码]
    A --> B[获取雨伞编码]
    B --> C{查询雨伞信息}
    C -->|不存在| E1[返回错误：雨伞不存在]
    E1 --> END1([结束])
    
    C -->|存在| D{雨伞状态=可用?}
    D -->|否| E2[返回错误：雨伞不可借<br/>已借出/维修中/丢失]
    E2 --> END1
    
    D -->|是| E{查询用户信息}
    E --> F{有进行中订单?}
    F -->|是| E3[返回错误：已有未还雨伞]
    E3 --> END1
    
    F -->|否| G{信用分>=60?}
    G -->|否| E4[返回错误：信用分过低<br/>无法借伞]
    E4 --> END1
    
    G -->|是| H[校验通过]
    
    H --> I[创建借伞订单<br/>生成订单号]
    I --> J[更新雨伞状态<br/>BORROWED]
    J --> K[更新用户信息<br/>借伞次数+1]
    K --> L[返回借伞成功]
    L --> END([结束])
    
    style START fill:#1890ff,color:#fff
    style END fill:#07c160,color:#fff
    style E1 fill:#ff4d4f,color:#fff
    style E2 fill:#ff4d4f,color:#fff
    style E3 fill:#ff4d4f,color:#fff
    style E4 fill:#ff4d4f,color:#fff
    style H fill:#07c160,color:#fff
    style L fill:#07c160,color:#fff
```

---

## 图4-5：还伞活动图

```mermaid
%%{init: {'theme': 'base', 'themeVariables': { 'primaryColor': '#4A90D9', 'lineColor': '#666'}}}%%
flowchart TD
    START([开始还伞]) --> A[扫描站点二维码]
    A --> B[获取站点编码]
    B --> C{查询用户当前订单}
    C -->|无订单| E1[返回错误：无待还订单]
    E1 --> END([结束])
    
    C -->|有订单| D{订单状态=借伞中?}
    D -->|否| E2[返回错误：订单状态异常]
    E2 --> END
    
    D -->|是| E[计算借伞时长]
    E --> F{时长>24小时?}
    F -->|否| G[按时归还流程]
    F -->|是| H[逾期归还流程]
    
    subgraph 按时归还流程
    G --> I[信用分+1]
    I --> J{连续归还=3/6/9?}
    J -->|是| K[里程碑+3分]
    J -->|否| L{连续归还>=10?}
    K --> M[更新用户还伞次数]
    L -->|是| N[连续奖励+5分]
    L -->|否| M
    N --> M
    end
    
    subgraph 逾期归还流程
    H --> O{逾期时长>24小时?}
    O -->|是| P[恶意逾期-20分]
    O -->|否| Q[普通逾期-5分]
    P --> R[扣除信用分]
    Q --> R
    R --> S[重置连续归还次数]
    end
    
    M --> T[更新订单状态=已归还]
    S --> T
    T --> U[更新雨伞状态=可用<br/>关联还伞站点]
    U --> V[返回还伞结果<br/>含信用分变化]
    V --> END
    
    %% 统一颜色样式
    style START fill:#4A90D9,color:#fff,stroke:#2E6CB5
    style END fill:#0A7A4B,color:#fff,stroke:#0A7A4B
    style A fill:#D6E8FA,color:#333,stroke:#4A90D9
    style B fill:#D6E8FA,color:#333,stroke:#4A90D9
    style C fill:#FFE8CC,color:#333,stroke:#D9850E
    style D fill:#FFE8CC,color:#333,stroke:#D9850E
    style E fill:#D6E8FA,color:#333,stroke:#4A90D9
    style F fill:#FFE8CC,color:#333,stroke:#D9850E
    style E1 fill:#FFE6E6,color:#C00,stroke:#C00
    style E2 fill:#FFE6E6,color:#C00,stroke:#C00
    style G fill:#D6F5E8,color:#0A7A4B,stroke:#0A7A4B
    style H fill:#FFF4CC,color:#996600,stroke:#CCA300
    style I fill:#D6F5E8,color:#0A7A4B,stroke:#0A7A4B
    style J fill:#FFE8CC,color:#333,stroke:#D9850E
    style K fill:#D6F5E8,color:#0A7A4B,stroke:#0A7A4B
    style L fill:#FFE8CC,color:#333,stroke:#D9850E
    style M fill:#D6F5E8,color:#0A7A4B,stroke:#0A7A4B
    style N fill:#D6F5E8,color:#0A7A4B,stroke:#0A7A4B
    style O fill:#FFE8CC,color:#333,stroke:#D9850E
    style P fill:#FFE6E6,color:#C00,stroke:#C00
    style Q fill:#FFE6E6,color:#C00,stroke:#C00
    style R fill:#FFE6E6,color:#C00,stroke:#C00
    style S fill:#FFE6E6,color:#C00,stroke:#C00
    style T fill:#D6E8FA,color:#333,stroke:#4A90D9
    style U fill:#D6E8FA,color:#333,stroke:#4A90D9
    style V fill:#D6F5E8,color:#0A7A4B,stroke:#0A7A4B
```

---

## 图4-6：信用分计算流程图

```mermaid
%%{init: {'theme': 'base', 'themeVariables': { 'primaryColor': '#13c2c2', 'lineColor': '#666'}}}%%
flowchart TD
    START([还伞触发信用计算]) --> A{是否逾期?}
    
    A -->|是| B{逾期时长>24h?}
    B -->|是| C[恶意逾期]
    C --> D[扣除20分]
    D --> E[重置连续归还次数]
    E --> F[记录信用变动日志]
    
    B -->|否| G[普通逾期]
    G --> H[扣除5分]
    H --> E
    
    A -->|否| I[按时归还]
    I --> J[基础+1分]
    J --> K{连续归还=3/6/9?}
    K -->|是| L[里程碑+3分]
    K -->|否| M{连续归还>=10?}
    L --> N[更新连续次数]
    M -->|是| O[连续奖励+5分]
    M -->|否| N
    O --> N
    N --> P[更新用户还伞次数]
    P --> F
    
    F --> Q[计算新信用等级]
    Q --> R{新分数>=120?}
    R -->|是| S[等级=优秀]
    R -->|否| T{新分数>=100?}
    T -->|是| U[等级=良好]
    T -->|否| V{新分数>=80?}
    V -->|是| W[等级=一般]
    V -->|否| X{新分数>=60?}
    X -->|是| Y[等级=警告]
    X -->|否| Z[等级=冻结]
    
    S --> END([结束])
    U --> END
    W --> END
    Y --> END
    Z --> END
    
    style START fill:#1890ff,color:#fff
    style C fill:#ff4d4f,color:#fff
    style G fill:#faad14,color:#000
    style I fill:#07c160,color:#fff
    style J fill:#07c160,color:#fff
    style L fill:#07c160,color:#fff
    style O fill:#07c160,color:#fff
    style END fill:#07c160,color:#fff
```

---

## 图4-7：数据库ER图

```mermaid
%%{init: {'theme': 'base', 'themeVariables': { 
    'primaryColor': '#1890ff', 
    'primaryTextColor': '#fff', 
    'lineColor': '#666',
    'tertiaryColor': '#f5f5f5'
}}}%%
erDiagram
    %% 实体关系定义
    USER ||--o{ ORDER : "用户下单"
    USER ||--o{ CREDIT_LOG : "信用记录"
    USER ||--o{ REPORT : "提交报修"
    STATION ||--o{ UMBRELLA : "站点存放"
    STATION ||--o{ ORDER : "借出站点"
    STATION ||--o{ ORDER : "归还站点"
    UMBRELLA ||--o{ ORDER : "订单关联"
    UMBRELLA ||--o{ REPORT : "损坏报修"
    ORDER ||--o{ REPORT : "触发报修"

    %% 用户表
    USER {
        bigint id PK "用户ID"
        string openid UK "微信OpenID"
        string nickname "用户昵称"
        string avatar "头像URL"
        int credit_score "信用分(默认80)"
        string credit_level "信用等级"
        int total_rentals "累计借伞次数"
        int total_returns "累计还伞次数"
        int consecutive_returns "连续按时还伞次数"
        bigint last_order_id "最后订单ID"
        bool is_active "账号状态"
        datetime created_at "注册时间"
        datetime updated_at "更新时间"
    }

    %% 站点表
    STATION {
        bigint id PK "站点ID"
        string name "站点名称"
        decimal latitude "纬度"
        decimal longitude "经度"
        string level "站点等级(A/B/C)"
        string status "站点状态"
        string address "详细地址"
        string contact "联系电话"
        datetime created_at "创建时间"
        datetime updated_at "更新时间"
    }

    %% 雨伞表
    UMBRELLA {
        bigint id PK "雨伞ID"
        string code UK "雨伞编码"
        string status "雨伞状态"
        bigint station_id FK "所属站点"
        int total_rentals "累计借出次数"
        datetime created_at "入库时间"
        datetime updated_at "更新时间"
    }

    %% 订单表
    ORDER {
        bigint id PK "订单ID"
        string order_no UK "订单号"
        bigint user_id FK "用户ID"
        bigint umbrella_id FK "雨伞ID"
        bigint station_borrow_id FK "借伞站点"
        bigint station_return_id FK "还伞站点"
        string status "订单状态"
        datetime started_at "借伞时间"
        datetime ended_at "还伞时间"
        bool is_overdue "是否逾期"
        decimal overdue_hours "逾期时长(小时)"
        bool credit_deducted "信用分是否已扣除"
        datetime created_at "创建时间"
        datetime updated_at "更新时间"
    }

    %% 信用分记录表
    CREDIT_LOG {
        bigint id PK "记录ID"
        bigint user_id FK "用户ID"
        bigint admin_id FK "管理员ID"
        string change_type "变动类型"
        int change_amount "变动分数"
        int before_score "变动前分数"
        int after_score "变动后分数"
        string related_type "关联业务类型"
        bigint related_id "关联业务ID"
        datetime created_at "创建时间"
    }

    %% 报修表
    REPORT {
        bigint id PK "报修单ID"
        string report_no UK "报修单号"
        bigint user_id FK "报修人ID"
        bigint order_id FK "关联订单ID"
        bigint umbrella_id FK "被报修雨伞ID"
        string damage_type "损坏类型"
        text description "损坏描述"
        json images "现场照片URL数组"
        string status "报修状态"
        bigint reviewer_id FK "审核管理员ID"
        text reviewer_remark "审核备注"
        datetime approved_at "审核时间"
        datetime created_at "创建时间"
        datetime updated_at "更新时间"
    }
```

---

## 图5-2：借伞时序图

```mermaid
%%{init: {'theme': 'base'}}%%
sequenceDiagram
    participant User as 用户
    participant MiniApp as 微信小程序
    participant API as 后端API
    participant DB as 数据库
    
    User->>MiniApp: 点击扫描按钮
    MiniApp->>MiniApp: 调用wx.scanCode()
    MiniApp->>MiniApp: 解析雨伞二维码
    
    MiniApp->>API: POST /api/v1/borrow/scan<br/>{umbrella_code, station_id}
    API->>DB: 查询雨伞信息(加锁)
    DB-->>API: 返回雨伞记录
    
    alt 雨伞不存在
        API-->>MiniApp: 返回错误: 雨伞不存在
        MiniApp-->>User: 提示错误信息
    else 雨伞不可借
        API-->>MiniApp: 返回错误: 雨伞已被借出/维修中
        MiniApp-->>User: 提示错误信息
    else 校验通过
        API->>DB: 查询用户信息(加锁)
        DB-->>API: 返回用户记录
        
        alt 有未还订单
            API-->>MiniApp: 返回错误: 已有未还雨伞
            MiniApp-->>User: 提示错误信息
        else 信用分过低
            API-->>MiniApp: 返回错误: 信用分低于60
            MiniApp-->>User: 提示错误信息
        else 校验通过
            API->>DB: 创建借伞订单
            DB-->>API: 返回订单记录
            
            API->>DB: 更新雨伞状态=BORROWED
            API->>DB: 更新用户借伞次数+1
            DB-->>API: 更新成功
            
            API-->>MiniApp: 返回借伞成功<br/>{order_id, order_no, ...}
            MiniApp-->>User: 提示借伞成功<br/>跳转确认页
        end
    end
```

---

## 图5-3：还伞时序图

```mermaid
%%{init: {'theme': 'base'}}%%
sequenceDiagram
    participant User as 用户
    participant MiniApp as 微信小程序
    participant API as 后端API
    participant DB as 数据库
    
    User->>MiniApp: 选择还伞站点
    MiniApp->>MiniApp: 获取用户当前位置
    MiniApp->>API: GET /api/v1/stations/nearby<br/>{lat, lng}
    API->>DB: 查询附近站点
    DB-->>API: 返回站点列表
    API-->>MiniApp: 返回附近站点
    MiniApp-->>User: 展示附近站点列表
    
    User->>MiniApp: 选择站点并确认还伞
    MiniApp->>API: POST /api/v1/return/scan<br/>{order_id, station_id}
    
    API->>DB: 查询订单(加锁)
    DB-->>API: 返回订单记录
    
    alt 订单不存在
        API-->>MiniApp: 返回错误: 订单不存在
        MiniApp-->>User: 提示错误信息
    else 订单状态异常
        API-->>MiniApp: 返回错误: 订单状态异常
        MiniApp-->>User: 提示错误信息
    else 校验通过
        API->>DB: 计算逾期时长
        DB-->>API: 返回逾期结果
        
        alt 逾期
            alt 恶意逾期(>24h)
                API->>DB: 扣除20分<br/>重置连续次数
            else 普通逾期
                API->>DB: 扣除5分<br/>重置连续次数
            end
            API->>DB: 记录信用变动日志
        else 按时归还
            API->>DB: +1分<br/>检查里程碑/连续次数
            API->>DB: 更新用户还伞次数
            API->>DB: 记录信用变动日志
        end
        
        API->>DB: 更新订单状态=RETURNED
        API->>DB: 更新雨伞状态=AVAILABLE<br/>关联还伞站点
        DB-->>API: 更新成功
        
        API-->>MiniApp: 返回还伞结果<br/>{is_overdue, credit_change, ...}
        MiniApp-->>User: 展示还伞结果弹窗<br/>含信用分变化
    end
```

---

## 图5-5：报修流程图

```mermaid
%%{init: {'theme': 'base', 'themeVariables': { 'primaryColor': '#4A90D9', 'lineColor': '#666'}}}%%
flowchart TD
    subgraph 用户端["用户端 - 提交报修"]
        START([用户发现雨伞损坏]) --> A[进入报修页面]
        A --> B[选择损坏类型<br/>伞面破损/伞骨断裂/其他]
        B --> C[填写损坏描述]
        C --> D[拍照上传现场照片]
        D --> E[选择关联雨伞<br/>可关联已还订单]
        E --> F[提交报修申请]
    end
    
    F --> G[创建报修单<br/>状态=PENDING待审核]
    G --> H{管理员审核}
    
    subgraph 管理端["管理端 - 审核处理"]
        H --> I[查看损坏照片和描述]
        I --> J{审核结果?}
        
        J -->|通过| K[更新报修单=APPROVED]
        K --> L[用户信用分+10分]
        L --> M[雨伞状态=MAINTENANCE维修中]
        M --> N[记录审核时间]
        N --> O[通知用户:审核通过<br/>+10信用分]
        
        J -->|拒绝| P[更新报修单=REJECTED]
        P --> Q[记录审核备注]
        Q --> R[通知用户:审核拒绝]
    end
    
    O --> END([结束])
    R --> END
    
    %% 统一颜色样式
    style START fill:#4A90D9,color:#fff,stroke:#2E6CB5
    style A fill:#D6E8FA,color:#333,stroke:#4A90D9
    style B fill:#D6E8FA,color:#333,stroke:#4A90D9
    style C fill:#D6E8FA,color:#333,stroke:#4A90D9
    style D fill:#D6E8FA,color:#333,stroke:#4A90D9
    style E fill:#D6E8FA,color:#333,stroke:#4A90D9
    style F fill:#D6E8FA,color:#333,stroke:#4A90D9
    
    style G fill:#E8D6F0,color:#333,stroke:#9B4DCA
    style H fill:#FFE8CC,color:#333,stroke:#D9850E
    style I fill:#FFE8CC,color:#333,stroke:#D9850E
    style J fill:#FFE8CC,color:#333,stroke:#D9850E
    
    style K fill:#D6F5E8,color:#0A7A4B,stroke:#0A7A4B
    style L fill:#D6F5E8,color:#0A7A4B,stroke:#0A7A4B
    style M fill:#D6F5E8,color:#0A7A4B,stroke:#0A7A4B
    style N fill:#D6F5E8,color:#0A7A4B,stroke:#0A7A4B
    style O fill:#D6F5E8,color:#0A7A4B,stroke:#0A7A4B
    
    style P fill:#FFE6E6,color:#C00,stroke:#C00
    style Q fill:#FFE6E6,color:#C00,stroke:#C00
    style R fill:#FFE6E6,color:#C00,stroke:#C00
    
    style END fill:#0A7A4B,color:#fff,stroke:#0A7A4B
```
```

---

## 图4-2：系统技术架构图

```plantuml
@startuml
!theme plain
hide stereotype

skinparam rectangle {
    BackgroundColor #F5F5F5
    BorderColor #333333
    FontSize 12
}

skinparam arrow {
    Color #666666
    Thickness 2
}

rectangle "微信小程序\n(wx.login / wx.scanCode)" as wechat #DAE8FC {
    rectangle "uni-app 前端框架" as frontend #D5E8D4
}

rectangle "CDN 加速" as cdn #FFF2CC

rectangle "Django REST Framework 后端" as backend #E1D5E7 {
    rectangle "用户模块" as user
    rectangle "站点模块" as station
    rectangle "雨伞模块" as umbrella
    rectangle "订单模块" as order
    rectangle "信用分模块" as credit
    rectangle "报修模块" as report
    rectangle "管理模块" as admin
    rectangle "django-cron\n定时任务" as cron
}

rectangle "MySQL 8.0\n数据库" as database #F8CECC

wechat --> cdn : HTTPS + JSON
cdn --> frontend
frontend --> backend : JWT Token
backend --> database : TCP/IP

@enduml
```

---

## 图6-1：测试环境架构图

```plantuml
@startuml
!theme plain
hide stereotype

skinparam rectangle {
    BackgroundColor #F5F5F5
    BorderColor #333333
    FontSize 12
}

skinparam node {
    BackgroundColor #E8F4F8
}

node "客户端" as client #DAE8FC {
    rectangle "微信开发者工具" as wechat_dev
    rectangle "Postman" as postman
}

node "应用服务器" as server #D5E8D4 {
    rectangle "Django 4.2" as django
    rectangle "DRF" as drf
}

node "数据库服务器" as db_server #F8CECC {
    rectangle "MySQL 8.0" as mysql
}

node "性能测试" as perf_test #FFF2CC {
    rectangle "Locust" as locust
    rectangle "requests" as requests
}

client --> server : HTTPS
server --> db_server : TCP/IP
perf_test --> server : HTTP
perf_test --> db_server : 直连

note top of client
  操作系统: Windows 11
  内存: 16GB
end note

note top of server
  CPU: 8核
  磁盘: 512GB SSD
end note

@enduml
```

> **提示**：PlantUML 需要安装 Java 环境，支持的编辑器包括：
> - Typora（需在设置中启用）
> - VSCode + PlantUML 插件
> - 在线编辑器：https://www.plantuml.com/plantuml/

---

## 使用说明

1. **复制代码**：将上述 Mermaid 代码块复制到支持 Mermaid 的编辑器中
2. **推荐编辑器**：
   - Typora（推荐）
   - VSCode + Mermaid 插件
   - GitBook
   - 在线编辑器：https://mermaid.live/
3. **图片调整**：如果需要调整样式，可以修改 `%%{init: {...}}%%` 块中的配置
4. **导出图片**：可以在支持 Mermaid 的编辑器中导出为 PNG/SVG 格式
