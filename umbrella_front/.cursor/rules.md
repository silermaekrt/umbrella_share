# 共享雨伞小程序 - 代码规范

> **版本**: V1.0 | **最后更新**: 2026-02-07
>
> **用途**: Cursor AI 代码生成规范约束

---

## 一、JavaScript/TypeScript 规范

### 1.1 命名规范

```javascript
// 常量 - UPPER_SNAKE_CASE（大写下划线）
const MAX_RETRY_COUNT = 3
const API_BASE_URL = 'https://api.example.com'

// 变量/函数 - camelCase（小驼峰）
const userInfo = {}
const getUserProfile = () => {}

// 类/组件 - PascalCase（大驼峰）
class UserService {}
const UserCard = {}

// 文件命名
user.js              // 普通模块
userProfileApi.js    // API模块
formatDate.js        // 工具函数
```

### 1.2 箭头函数

```javascript
// ✅ 优先使用箭头函数
const handleLogin = (params) => {
  return api.login(params)
}

const userList = list.map(item => ({
  id: item.userId,
  name: item.nickName
}))

// ❌ 避免使用普通function
function handleLogin(params) {
  return api.login(params)
}
```

### 1.3 解构赋值

```javascript
// ✅ 优先使用解构
const { code, data, msg } = response
const { userId, userName } = userInfo

// ❌ 避免多层嵌套
const responseData = response.data.result.data
```

### 1.4 async/await

```javascript
// ✅ 统一使用 async/await
async function fetchData() {
  try {
    const res = await request.get('/api/data')
    return res.data
  } catch (err) {
    console.error(err)
    throw err
  }
}
```

---

## 二、Vue3 组件规范

### 2.1 语法糖

```vue
<!-- ✅ 使用 <script setup> 语法糖 -->
<script setup>
import { ref, computed, onMounted } from 'vue'

const count = ref(0)
const doubleCount = computed(() => count.value * 2)

onMounted(() => {
  console.log('mounted')
})
</script>

<!-- ❌ 避免使用 Options API -->
<script>
export default {
  data() {
    return { count: 0 }
  },
  computed: {
    doubleCount() {
      return this.count * 2
    }
  }
}
</script>
```

### 2.2 Props 定义

```vue
<script setup>
// ✅ 对象声明，包含 type 和 required
const props = defineProps({
  userId: {
    type: [Number, String],
    required: true
  },
  userName: {
    type: String,
    default: ''
  },
  isActive: {
    type: Boolean,
    default: false
  }
})
</script>

// ❌ 简单数组声明
defineProps(['userId', 'userName'])
```

### 2.3 Emits 定义

```vue
<script setup>
// ✅ 数组声明
const emit = defineEmits(['update', 'delete', 'click'])

// 带参数
const emit = defineEmits({
  change: (payload) => {
    return typeof payload === 'object'
  }
})
</script>
```

### 2.4 样式 scoped

```vue
<template>
  <view class="user-card">
    <text class="user-name">{{ name }}</text>
  </view>
</template>

<style scoped>
.user-card {
  padding: 20rpx;
  border-radius: 12rpx;
}

.user-name {
  font-size: 32rpx;
  color: #333;
}

/* ✅ 样式必须使用 scoped */
</style>

<!-- ❌ 没有 scoped -->
<style>
.user-card {
  padding: 20rpx;
}
</style>
```

### 2.5 事件命名

```javascript
// ✅ kebab-case（短横线）
@update:model-value
@user-click
@order-confirm

// ❌ camelCase
@userClick
@orderConfirm
```

---

## 三、API 规范

### 3.1 请求格式

```javascript
// ✅ 请求方法大写
export const getUserInfo = (params) => {
  return request({
    url: '/api/v1/user/profile',
    method: 'GET',
    params  // GET请求使用 params
  })
}

export const updateUser = (data) => {
  return request({
    url: '/api/v1/user/update',
    method: 'POST',
    data    // POST请求使用 data
  })
}

// ❌ 方法小写
method: 'get'
method: 'post'
```

### 3.2 路径规范

```javascript
// ✅ /api/v1/模块/功能
'/api/v1/user/profile'
'/api/v1/stations/nearby'
'/api/v1/orders/current'

// ❌ 缺少版本号
'/api/user/profile'
'/user/profile'
```

### 3.3 响应处理

```javascript
// ✅ 统一在 API 层处理
export const getUser = (id) => {
  return request({
    url: `/api/v1/users/${id}`,
    method: 'GET'
  }).then(res => {
    // 可以在 API 层做简单转换
    return {
      ...res,
      userId: res.user_id  // 字段转换
    }
  })
}

// ❌ 不要在页面中处理 code 判断
async function loadData() {
  const res = await api.getData()
  if (res.code === 200) {  // ❌ 不应该在页面处理
    this.list = res.data
  }
}
```

---

## 四、文件命名规范

```text
## API 文件
api/user.js           // 用户模块
api/station.js        // 站点模块
api/order.js          // 订单模块

## 工具文件
utils/auth.js         // 认证相关
utils/format.js       // 格式化函数
utils/request.js      // 请求封装
utils/constants.js    // 常量定义

## 页面文件
pages/login/login.vue           // 登录页
pages/index/index.vue           // 首页
pages/order/list.vue            // 订单列表
pages/borrow/check.vue          // 借伞校验页

## 组件文件
components/Button/Button.vue    // 按钮组件
components/Card/Card.vue        // 卡片组件
components/UserCard/UserCard.vue// 用户卡片
```

---

## 五、uniapp 特定规范

### 5.1 页面跳转

```javascript
// ✅ 登录后跳转首页（关闭所有页面）
uni.reLaunch({ url: '/pages/index/index' })

// ✅ 普通页面跳转（可返回）
uni.navigateTo({ url: '/pages/order/detail?id=1' })

// ✅ TabBar 页面
uni.switchTab({ url: '/pages/profile/index' })

// ❌ 混用或用错
uni.navigateTo({ url: '/pages/index/index' })  // TabBar页面不应该用navigateTo
```

### 5.2 存储操作

```javascript
// ✅ 统一使用同步方法
const token = uni.getStorageSync('token')
uni.setStorageSync('token', newToken)
uni.removeStorageSync('token')

// ❌ 混用异步
await uni.setStorage('token', value)  // 不一致
```

### 5.3 错误提示

```javascript
// ✅ 使用 uni.showToast
uni.showToast({
  title: '操作成功',
  icon: 'success'
})

uni.showToast({
  title: '请先登录',
  icon: 'none'
})

// ❌ 使用 console.log 或 alert
console.log('error')  // 用户看不到
alert('error')       // 不推荐
```

### 5.4 加载状态

```javascript
// ✅ 统一使用 uni.showLoading / hideLoading
async function loadData() {
  uni.showLoading({ title: '加载中...' })
  try {
    const data = await api.getList()
    return data
  } finally {
    uni.hideLoading()
  }
}
```

---

## 六、目录结构规范

```
├── api/                    # API 模块
│   ├── user.js
│   ├── station.js
│   └── order.js
├── utils/                  # 工具函数
│   ├── request.js          # 请求封装
│   ├── auth.js             # 认证
│   ├── constants.js       # 常量
│   └── format.js           # 格式化
├── components/             # 公共组件
│   ├── Button/
│   ├── Card/
│   └── UserCard/
├── pages/                  # 页面
│   ├── login/
│   ├── index/
│   ├── order/
│   └── profile/
├── static/                 # 静态资源
├── App.vue
├── main.js
├── manifest.json
└── pages.json
```

---

## 七、状态值规范

### 7.1 枚举常量

```javascript
// ✅ 统一使用常量
import { ORDER_STATUS, CREDIT_LEVEL } from '@/utils/constants'

if (order.status === ORDER_STATUS.RENTING) {
  // 进行中
}

// ❌ 避免硬编码
if (order.status === 'RENTING') {
  // 不知道这个值从哪里来的
}
```

### 7.2 错误码处理

```javascript
import { ERROR_CODE } from '@/utils/constants'

// ✅ 统一错误处理
switch (code) {
  case ERROR_CODE.NOT_LOGIN:
    handleNotLogin()
    break
  case ERROR_CODE.PARAMS_ERROR:
    uni.showToast({ title: '参数错误', icon: 'none' })
    break
  default:
    uni.showToast({ title: msg || '请求失败', icon: 'none' })
}
```

---

## 八、注释规范

### 8.1 JSDoc 注释

```javascript
/**
 * 获取用户信息
 * @param {number} userId - 用户ID
 * @returns {Promise<Object>} 用户信息对象
 */
export const getUserInfo = (userId) => {
  return request({
    url: `/api/v1/users/${userId}`,
    method: 'GET'
  })
}
```

### 8.2 复杂逻辑注释

```javascript
// ✅ 复杂逻辑需要注释
// 如果信用分低于60，禁止借伞
if (creditScore < CREDIT_THRESHOLD.MIN_BORROW) {
  return { canBorrow: false, reason: '信用分过低' }
}

// ❌ 简单赋值不需要注释
const count = 10  // 赋值为10 ❌
```

### 8.3 TODO 注释

```javascript
// TODO: 后续需要优化 [用户名] [日期]
// FIXME: 有bug需要修复 [用户名] [日期]
```

---

## 九、组件导入顺序

```javascript
<script setup>
// 1. Vue 核心
import { ref, computed, watch, onMounted } from 'vue'

// 2. 外部库
import dayjs from 'dayjs'
import { debounce } from 'lodash'

// 3. API
import { userApi } from '@/api/user'
import { orderApi } from '@/api/order'

// 4. 工具
import { formatTime } from '@/utils/format'
import { CREDIT_LEVEL } from '@/utils/constants'

// 5. 组件
import UserCard from '@/components/UserCard/UserCard.vue'
</script>
```

---

## 十、检查清单

### 代码生成后检查

```markdown
- [ ] 命名是否规范（camelCase / UPPER_SNAKE_CASE）
- [ ] 是否使用 <script setup>
- [ ] 样式是否 scoped
- [ ] API 方法是否大写（GET/POST）
- [ ] 错误处理是否使用 uni.showToast
- [ ] 页面跳转是否正确（reLaunch / navigateTo / switchTab）
- [ ] 存储是否使用 sync 方法
- [ ] 是否正确导入常量
- [ ] 注释是否必要
- [ ] 代码是否简洁
```

---

> 规范版本：V1.0
>
> 最后更新：2026-02-07

