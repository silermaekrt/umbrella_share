## 文档X：共享雨伞API-文件上传模块
> **版本**：V5.1 | **最后更新**：2026-02-12
>
> **基础URL**：https://api.umbrella.example.com
>
> **关联错误码范围**：6000-6999（文件上传模块）、9000-9999（系统通用）
>
> **参考文档**：共享雨伞API-总览&公共规范

---

### 模块说明

本模块提供统一的文件上传接口，包括**用户头像上传**和**报修图片上传**两个场景。

|**核心特点**：|
|- ✅ **零新增表**：直接利用现有 `users.avatar` 和 `reports.images` 字段|
|- ✅ **逻辑闭环**：前端上传 → 后端返回URL → 存入已有表 → 读取时使用|
|- ✅ **图片处理**：自动压缩、生成缩略图（按需）|
|- ✅ **灵活存储**：本地存储或对象存储（OSS）|

|**⚠️ 重要**：存入后端的URL必须是可访问的静态资源URL|

---

### 存储策略（利用现有表）

|| 文件类型 | 存储字段 | 存入的URL格式 | 说明 |
||---------|----------|---------------|------|
|| 用户头像 | `users.avatar` | `https://api.example.com/media/avatars/{user_id}/{filename}` | 必须是后端静态资源URL |
|| 报修图片 | `reports.images` (JSON数组) | `https://api.example.com/media/reports/{YYYY/MM}/{filename}` | 必须是后端静态资源URL |

|**现有表结构（无需修改）**：|
|```sql
-- users 表已有 avatar 字段（无需修改）
-- ALTER TABLE users ADD COLUMN avatar VARCHAR(255) COMMENT '头像URL';

-- reports 表已有 images 字段（无需修改）
-- ALTER TABLE reports ADD COLUMN images JSON COMMENT '现场照片URL数组';
```

---

### 接口清单（与现有代码1:1对齐）

|| 序号 | 接口名称 | 接口路径 | 请求方式 | 说明 | 现有状态 |
||------|----------|----------|----------|------|----------|
|| 1 | 微信登录（带头像） | `/api/v1/user/wx_login` | POST | 登录时上传头像存入 users.avatar | ✅ 已存在 |
|| 2 | 上传报修图片 | `/api/v1/reports/images/upload/` | POST | 上传报修现场照片 | ✅ 已存在 |
|| 3 | 创建报修申请 | `/api/v1/reports/` | POST | 提交报修时传入 images 数组 | ✅ 已存在 |
|| 4 | 更换用户头像 | `/api/v1/user/avatar` | PUT | 单独更换头像（可选新增） | ⏳ 待实现 |

---

### 存储目录结构

```
项目根目录/
├── media/                          # Django MEDIA 目录
│   └── uploads/
│       ├── avatars/                # 用户头像
│       │   ├── 10001/
│       │   │   ├── avatar_10001_20260208_400.jpg  # 高清图
│       │   │   └── avatar_10001_20260208_200.jpg  # 缩略图（可选）
│       │   └── 10002/
│       └── reports/                # 报修图片
│           └── 2026/
│               └── 02/
│                   ├── abc123def4.jpg
│                   └── def456ghi8.png
```

---

### 一、核心问题说明：微信临时URL不能直接存入数据库

#### ❌ 错误做法：直接存储微信临时URL

```javascript
// 前端代码（错误！）
const onChooseAvatar = (e) => {
  const { avatarUrl } = e.detail  // 微信临时URL，如 https://tmp/wxavatarxxx.jpg
  avatar.value = avatarUrl
  
  // 直接存入数据库（错误！）
  wxLogin(jsCode, nickname, avatarUrl)
}
```

|**问题**：|
|- 微信临时URL通常只有几天有效期|
|- 可能无法从服务器端下载（跨域限制）|
|- 过期后用户头像显示不出来|

#### ✅ 正确做法：前端上传文件，后端返回静态资源URL

```javascript
// 前端代码（正确！）
import { upload } from '@/utils/request'

const onChooseAvatar = async (e) => {
  const { avatarUrl } = e.detail  // 微信临时URL
  
  // 1. 上传文件到后端
  const serverUrl = await upload('/user/wx_login', avatarUrl, 'file', {
    js_code: jsCode,
    nickname: nickname
  })
  
  // serverUrl 已经是可访问的静态资源URL
  // 登录成功后会自动存入 users.avatar
}
```

---

### 二、文件上传完整流程图

#### 2.1 头像上传流程（登录场景）

```mermaid
sequenceDiagram
    participant User as 用户
    participant Mini as 微信小程序
    participant Backend as 后端服务器
    participant DB as MySQL数据库

    User->>Mini: 选择头像
    Mini->>Mini: 获取临时路径
    Mini->>Backend: POST /api/v1/user/wx_login<br/>file=临时文件
    Backend->>Backend: 1. 验证文件<br/>2. 保存到media目录<br/>3. 生成静态URL
    Backend->>DB: 更新 users.avatar = 静态URL
    Backend->>Mini: 返回登录结果+头像URL
    Mini->>Mini: 保存用户信息
    Mini-->>User: 显示头像
```

#### 2.2 报修图片上传流程

```mermaid
sequenceDiagram
    participant User as 用户
    participant Mini as 微信小程序
    participant Backend as 后端服务器
    participant DB as MySQL数据库

    User->>Mini: 选择报修照片
    Mini->>Mini: 获取临时路径
    loop 多图上传
        Mini->>Backend: POST /api/v1/reports/images/upload/<br/>image=临时文件
        Backend->>Backend: 1. 验证图片<br/>2. 保存到media目录<br/>3. 生成URL
        Backend-->>Mini: {"code": 200, "data": {url}}
    end
    
    Mini->>Mini: 收集所有URL
    User->>Mini: 提交报修表单
    Mini->>Backend: POST /api/v1/reports/<br/>{order_id, umbrella_code, damage_type, description, images: [urls]}
    Backend->>DB: 创建Report<br/>images = [urls]
    Backend-->>Mini: 报修单创建成功
    Mini-->>User: 提交成功提示
```

---

### 三、接口详细文档

#### 3.1 微信登录（支持头像上传）

|| 项目 | 内容 |
||-----|------|
|| **接口名称** | 微信登录/注册 |
|| **接口路径** | `/api/v1/user/wx_login` |
|| **请求方式** | POST |
|| **接口描述** | 微信登录/注册，上传头像并保存到 users.avatar |
|| **权限** | 前端可调用 |
|| **登录态** | 无需登录（此接口用于登录） |

|**请求体（multipart/form-data）**|
|| 参数名 | 类型 | 是否必传 | 说明 |
||-------|------|---------|------|
|| js_code | STRING | 是 | 微信登录凭证 |
|| nickname | STRING | 否 | 用户昵称 |
|| file | FILE | 否 | 头像图片文件（≤2MB），支持微信临时路径 |

|**请求示例（cURL）**|
|```bash
# 不带头像的登录
curl -X POST "https://api.umbrella.example.com/api/v1/user/wx_login" \
  -F "js_code=微信code" \
  -F "nickname=用户昵称"

# 带头像的登录
curl -X POST "https://api.umbrella.example.com/api/v1/user/wx_login" \
  -F "js_code=微信code" \
  -F "nickname=用户昵称" \
  -F "file=@avatar.jpg;type=image/jpeg"
```

|**成功响应示例（200）**|
|```json
{
  "code": 200,
  "msg": "登录成功",
  "data": {
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "user_info": {
      "id": 10001,
      "nickname": "用户昵称",
      "avatar": "https://api.example.com/media/avatars/10001/avatar_xxx.jpg",
      "credit_score": 80,
      "credit_level": "NORMAL"
    }
  }
}
```

|**响应参数说明**|
|| 参数名 | 类型 | 说明 |
||-------|------|------|
|| token | STRING | JWT Token |
|| user_info.avatar | STRING | 静态资源URL（存入 users.avatar） |

---

#### 3.2 上传报修图片

|| 项目 | 内容 |
||-----|------|
|| **接口名称** | 上传报修图片 |
|| **接口路径** | `/api/v1/reports/images/upload/` |
|| **请求方式** | POST |
|| **接口描述** | 上传报修现场照片，后端返回静态资源URL |
|| **权限** | 需携带Token |
|| **登录态** | 需登录 |

|**请求头**|
|| 参数名 | 类型 | 是否必传 | 说明 |
||-------|------|---------|------|
|| Authorization | VARCHAR(255) | 是 | Bearer Token |

|**请求体（multipart/form-data）**|
|| 参数名 | 类型 | 是否必传 | 说明 |
||-------|------|---------|------|
|| image | FILE | 是 | 图片文件（≤5MB），支持 JPG/PNG |

|**请求示例（cURL）**|
|```bash
curl -X POST "https://api.umbrella.example.com/api/v1/reports/images/upload/" \
  -H "Authorization: Bearer {token}" \
  -F "image=@damage_photo.jpg;type=image/jpeg"
```

|**成功响应示例（200）**|
|```json
{
  "code": 200,
  "msg": "图片上传成功",
  "data": {
    "url": "https://api.example.com/media/reports/2026/02/abc123def4.jpg"
  }
}
```

|**异常响应**|
|```json
{
  "code": 9001,
  "msg": "请选择要上传的图片"
}
```

---

#### 3.3 创建报修申请（提交 images 数组）

|| 项目 | 内容 |
||-----|------|
|| **接口名称** | 创建报修申请 |
|| **接口路径** | `/api/v1/reports/` |
|| **请求方式** | POST |
|| **接口描述** | 提交报修申请，images 为静态资源URL数组 |
|| **权限** | 需携带Token |
|| **登录态** | 需登录 |

|**请求体（JSON）**|
|| 参数名 | 类型 | 是否必传 | 说明 |
||-------|------|---------|------|
|| order_id | INTEGER | 否 | 关联订单ID |
|| umbrella_code | STRING | 是 | 雨伞编码 |
|| damage_type | STRING | 是 | 损坏类型 |
|| description | STRING | 是 | 损坏描述（≤500字） |
|| images | ARRAY | 否 | 图片URL数组（最多3个） |

|**请求示例**|
|```json
{
  "order_id": 1001,
  "umbrella_code": "UMB-001-001",
  "damage_type": "UMBRELLA_SURFACE",
  "description": "伞面有破洞",
  "images": [
    "https://api.example.com/media/reports/2026/02/abc123def4.jpg",
    "https://api.example.com/media/reports/2026/02/def456ghi8.png"
  ]
}
```

|**成功响应示例（201）**|
|```json
{
  "code": 200,
  "msg": "提交成功",
  "data": {
    "report_id": 1001,
    "report_no": "RPT202602120001",
    "status": "PENDING",
    "created_at": "2026-02-12 10:30:00",
    "tip": "报修审核通过后，将获得 +10 信用分奖励"
  }
}
```

---

### 四、现有代码对接指南（与V1.0代码完全兼容）

#### 4.1 后端现有代码结构

|**现有文件**：`umbrella_project/apps/user/views.py`|
|```python
class WxLoginView(APIView):
    """微信登录/注册"""
    permission_classes = [AllowAny]

    def post(self, request):
        # 1. 实例化序列化器校验参数
        serializer = WxLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # 2. 调用services函数
        result = wx_login(
            js_code=serializer.validated_data['js_code'],
            nickname=serializer.validated_data.get('nickname'),
            avatar=serializer.validated_data.get('avatar')  # 支持文件上传
        )

        # 3. 返回标准成功响应
        return success_response(data=result)
```

|**现有文件**：`umbrella_project/apps/report/views.py` - UploadReportImageView|
|```python
class UploadReportImageView(APIView):
    """上传报修图片"""

    authentication_classes = [WeChatMiniProgramAuth]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        if 'image' not in request.FILES:
            return Response({
                'code': 9001,
                'msg': '请选择要上传的图片'
            }, status=status.HTTP_400_BAD_REQUEST)

        image_file = request.FILES['image']
        
        # 验证图片
        is_valid, error_message = validate_image_file(image_file)
        if not is_valid:
            return Response({
                'code': 9001,
                'msg': error_message
            }, status=status.HTTP_400_BAD_REQUEST)

        # 生成文件路径
        date_str = datetime.now().strftime('%Y/%m')
        upload_dir = os.path.join(settings.MEDIA_ROOT, 'reports', date_str)
        os.makedirs(upload_dir, exist_ok=True)

        # 生成唯一文件名
        file_ext = os.path.splitext(image_file.name)[1].lower()
        file_name = f'{uuid.uuid4().hex[:8]}{file_ext}'
        file_path = os.path.join(upload_dir, file_name)

        # 保存文件
        with open(file_path, 'wb+') as destination:
            for chunk in image_file.chunks():
                destination.write(chunk)

        # 返回文件URL
        relative_url = os.path.join(settings.MEDIA_URL, 'reports', date_str, file_name)
        relative_url = relative_url.replace('\\', '/')
        file_url = request.build_absolute_uri(relative_url)

        return Response({
            'code': 200,
            'data': {
                'url': file_url
            }
        })
```

#### 4.2 前端现有代码结构

|**现有文件**：`umbrella_front/utils/request.js`|
|```javascript
/**
 * 统一文件上传函数
 * @param {string} url - 上传接口路径
 * @param {string} filePath - 文件临时路径
 * @param {string} name - 文件对应的 key
 * @param {Object} formData - 额外的 formData 数据
 * @param {boolean} needAuth - 是否需要登录认证
 * @returns {Promise<string>} 返回图片 URL
 */
export const upload = (url, filePath, name = 'file', formData = {}, needAuth = true) => {
    return new Promise((resolve, reject) => {
        const token = needAuth ? uni.getStorageSync(TOKEN_KEY) : null

        uni.uploadFile({
            url: BASE_URL + url,
            filePath: filePath,
            name: name,
            formData: formData,
            header: {
                'Authorization': token ? `Bearer ${token}` : ''
            },
            success: (res) => {
                if (res.statusCode === 200) {
                    try {
                        const data = JSON.parse(res.data)
                        if (data.code === 200) {
                            resolve(data.data.url)
                        } else {
                            uni.showToast({ title: data.msg || '上传失败', icon: 'none' })
                            reject(new Error(data.msg || '上传失败'))
                        }
                    } catch (e) {
                        reject(new Error('解析响应失败'))
                    }
                } else {
                    reject(new Error(`上传失败，状态码：${res.statusCode}`))
                }
            },
            fail: (err) => {
                reject(err)
            }
        })
    })
}
```

|**现有文件**：`umbrella_front/api/user.js`|
|```javascript
export const wxLogin = (jsCode, nickname, avatar) => {
  return post('/user/wx_login', {
    js_code: jsCode,
    nickname: nickname || '',
    avatar: avatar || ''  // 支持文件上传，会自动处理
  })
}
```

#### 4.3 兼容性说明

|**现有功能** | **兼容性** | **说明** |
|-------------|-----------|----------|
| wxLogin 接口 | ✅ 完全兼容 | 已支持 avatar 参数，可接收文件上传 |
| 报修图片上传 | ✅ 完全兼容 | UploadReportImageView 已存在 |
| 报修提交 | ✅ 完全兼容 | ReportCreateSerializer 已支持 images 数组 |
| 前端 upload | ✅ 完全兼容 | 现有函数可直接使用 |

---

### 五、前端对接完整示例

#### 5.1 头像上传（登录场景）

```javascript
// pages/login/login.vue

import { upload } from '@/utils/request'
import { wxLogin } from '@/api/user'

/**
 * 微信登录时上传头像
 * @param {string} jsCode - 微信登录凭证
 * @param {string} nickname - 用户昵称
 * @param {string} avatarUrl - 微信选择的临时头像路径
 * @returns {Promise<object>} 登录结果
 */
async function loginWithAvatar(jsCode, nickname, avatarUrl) {
  try {
    uni.showLoading({ title: '登录中...' })
    
    // 如果有头像，先上传
    let avatar = ''
    if (avatarUrl) {
      const uploadRes = await upload('/user/wx_login', avatarUrl, 'file', {
        js_code: jsCode,
        nickname: nickname
      })
      avatar = uploadRes  // upload 返回的是静态URL
    } else {
      // 没有头像，直接登录
      const loginRes = await wxLogin(jsCode, nickname, '')
      uni.hideLoading()
      return loginRes
    }
    
    // 使用上传后的URL登录
    const loginRes = await wxLogin(jsCode, nickname, avatar)
    
    // 保存用户信息
    uni.setStorageSync(USER_INFO_KEY, {
      ...loginRes.user_info,
      avatar: loginRes.user_info.avatar
    })
    
    uni.hideLoading()
    return loginRes
    
  } catch (error) {
    uni.hideLoading()
    uni.showToast({ title: error.message || '登录失败', icon: 'none' })
    throw error
  }
}

// 微信选择头像事件
const onChooseAvatar = async (e) => {
  const { avatarUrl } = e.detail
  
  try {
    uni.showLoading({ title: '上传中...' })
    
    // 上传头像，直接调用 wxLogin（内部会处理文件上传）
    const res = await loginWithAvatar(jsCode.value, nickname.value, avatarUrl)
    
    uni.showToast({ title: '登录成功', icon: 'success' })
    uni.reLaunch({ url: '/pages/index/index' })
    
  } catch (error) {
    console.error('登录失败:', error)
  } finally {
    uni.hideLoading()
  }
}
```

#### 5.2 报修图片上传

```javascript
// pages/report/form.vue

<script setup>
import { ref } from 'vue'
import { upload } from '@/utils/request'
import { submitReport } from '@/api/report'

const form = ref({
  images: []  // 存储后端返回的静态资源URL数组
})

/**
 * 选择并上传单张图片
 */
const chooseAndUploadImage = async () => {
  if (form.value.images.length >= 3) {
    uni.showToast({ title: '最多上传3张照片', icon: 'none' })
    return
  }
  
  uni.chooseImage({
    count: 1,
    success: async (res) => {
      const tempFilePath = res.tempFilePaths[0]
      
      try {
        uni.showLoading({ title: '上传中...' })
        
        // 上传图片，使用现有的 upload 函数
        const imageUrl = await upload(
          '/reports/images/upload/',  // 与后端路由一致
          tempFilePath,
          'image'  // 与后端 UploadReportImageView 的字段名一致
        )
        
        // 保存静态资源URL到表单
        form.value.images.push(imageUrl)
        
      } catch (error) {
        uni.showToast({ title: '上传失败', icon: 'none' })
      } finally {
        uni.hideLoading()
      }
    }
  })
}

/**
 * 删除图片
 */
const removeImage = (index) => {
  uni.showModal({
    title: '确认删除',
    content: '是否删除该照片？',
    success: (res) => {
      if (res.confirm) {
        form.value.images.splice(index, 1)
      }
    }
  })
}

/**
 * 提交报修
 */
const handleSubmit = async () => {
  if (form.value.images.length === 0) {
    uni.showToast({ title: '请上传现场照片', icon: 'none' })
    return
  }
  
  try {
    uni.showLoading({ title: '提交中...' })
    
    // 提交报修，images 数组是静态资源URL，直接存入 reports.images
    await submitReport({
      order_id: selectedOrder.value.order_id,
      umbrella_code: selectedOrder.value.umbrella_code,
      damage_type: form.value.damage_type,
      description: form.value.description,
      images: form.value.images  // 已经是静态资源URL数组
    })
    
    uni.showToast({ title: '提交成功', icon: 'success' })
    setTimeout(() => {
      uni.switchTab({ url: '/pages/profile/index' })
    }, 1500)
    
  } catch (error) {
    uni.showToast({ title: error.message || '提交失败', icon: 'none' })
  } finally {
    uni.hideLoading()
  }
}
</script>
```

---

### 六、错误码汇总

|| 错误码 | 说明 | 处理建议 |
||--------|------|---------|
|| 200 | 成功 | 正常使用返回的URL |
|| 9001 | 参数错误 | 检查请求参数是否正确 |
|| 6001 | 文件大小超出限制 | 前端提示用户压缩图片 |
|| 6002 | 不支持的文件格式 | 前端提示用户转换格式 |
|| 6004 | 图片处理失败 | 提示用户重试 |
|| 9004 | 无权限访问 | 检查Token有效性 |

---

### 七、配置说明

#### 7.1 Django settings.py 配置

```python
# 现有配置（无需修改）
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media/')

# 文件上传配置（可选增强）
FILE_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024  # 5MB
DATA_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024  # 10MB
```

#### 7.2 Django urls.py 配置（静态文件服务）

```python
# 现有配置（开发环境）
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # ... 现有路由
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

---

### 八、附录一：数据流完整示例

#### 头像数据流
```
微信选择头像 → 上传接口返回静态URL → 调用wxLogin存入数据库 → 后续读取使用

用户选择头像（微信临时路径）
        │
        ▼
wx.chooseImage() → 获取临时路径
        │
        ▼
POST /api/v1/user/wx_login (带 file 参数)
        │
        ▼
后端处理：
  1. 接收文件
  2. 验证格式和大小
  3. 保存到 media/avatars/{user_id}/
  4. 生成静态URL: https://api.example.com/media/avatars/xxx.jpg
        │
        ▼
返回登录结果（包含 avatar URL）
        │
        ▼
users.avatar = "https://api.example.com/media/avatars/xxx.jpg"
        │
        ▼
后续请求从 users.avatar 读取 → 正常显示 ✓
```

#### 报修图片数据流
```
上传图片 → 返回静态URL数组 → 存入 reports.images → 查询报修时读取

用户选择照片（本地临时路径）
        │
        ▼
uni.chooseImage() → 获取临时路径
        │
        ▼
POST /api/v1/reports/images/upload/ (带 image 参数)
        │
        ▼
后端处理：
  1. 接收图片
  2. 验证格式（JPG/PNG）和大小（≤5MB）
  3. 保存到 media/reports/YYYY/MM/
  4. 生成静态URL: https://api.example.com/media/reports/2026/02/xxx.jpg
        │
        ▼
返回 URL
        │
        ▼
form.images = ["https://api.example.com/media/reports/2026/02/xxx.jpg"]
        │
        ▼
POST /api/v1/reports/ (带 images 数组)
        │
        ▼
reports.images = JSON数组
        │
        ▼
GET /api/v1/reports/{id} ← 返回 images 数组
        │
        ▼
前端渲染图片列表 → 正常显示 ✓
```

---

### 九、附录二：常见问题FAQ

**Q1: 微信 chooseAvatar 返回的路径，服务器能下载吗？**

**答案：可以**，微信小程序框架会自动处理。

微信小程序的 `chooseAvatar` 返回的路径虽然是临时路径，但：
- 在小程序端可以正常读取
- 通过 `uni.uploadFile` 上传时，框架会把文件内容发送给服务器
- 服务器收到的是文件内容，不是URL

```javascript
// 小程序端
wx.chooseImage({
  success: (res) => {
    const tempFilePath = res.tempFilePaths[0]  // 临时路径，但可以上传
    uni.uploadFile({
      url: 'https://api.example.com/upload',
      filePath: tempFilePath,  // 框架自动处理上传
      success: (res) => {}
    })
  }
})
```

**Q2: 存入 `users.avatar` 的URL应该是什么格式？**

**答案**：必须是**后端静态资源URL**，格式为：
```
https://your-domain.com/media/avatars/{user_id}/{filename}
```

|**示例**：|
|```
✅ 正确：https://api.example.com/media/avatars/10001/avatar_xxx.jpg
✅ 正确：https://cdn.example.com/media/avatars/10001/avatar_xxx.jpg
❌ 错误：https://tmp/wxavatarxxx.jpg
❌ 错误：file:///data/tmp/xxx.jpg
```

**Q3: 报修图片存入 `reports.images` 后，如何查询？**

```sql
-- 查询某报修单的所有图片
SELECT images FROM report WHERE id = 1001;

-- 返回格式（JSON数组）
-- ["https://api.example.com/media/reports/2026/02/img_0.jpg", "https://api.example.com/media/reports/2026/02/img_1.jpg"]
```

**Q4: 图片上传失败如何处理？**

```javascript
// 报修表单中，图片上传失败不影响其他数据
try {
  const url = await upload('/reports/images/upload/', filePath, 'image')
  form.value.images.push(url)
} catch (error) {
  uni.showToast({ title: '该图片上传失败，请重试', icon: 'none' })
  // 不阻断提交流程，用户可重新上传
}
```

**Q5: 如何限制报修图片数量？**

```javascript
// 前端限制
const MAX_IMAGES = 3
if (form.value.images.length >= MAX_IMAGES) {
  uni.showToast({ title: '最多上传3张照片', icon: 'none' })
  return
}

// 后端限制（在 ReportCreateSerializer 中已配置）
// images = serializers.ListField(max_length=3)
```

---

### 十、上线检查清单

#### 10.1 上线前检查

|- [ ] 后端已重启，代码已生效|
|- [ ] 数据库字段已确认存在（users.avatar, reports.images）|
|- [ ] MEDIA_ROOT 和 MEDIA_URL 配置正确|
|- [ ] 静态文件目录有写权限|
|- [ ] 微信小程序 AppID 已配置为合法域名|
|- [ ] 已添加上传接口到 downloadFile 合法域名|

|**微信公众平台配置**：|
|```text
request 合法域名：
  - https://api.umbrella.example.com

uploadFile 合法域名：
  - https://api.umbrella.example.com

downloadFile 合法域名：
  - https://api.umbrella.example.com
```

#### 10.2 回滚方案

如果上线后出现问题，可执行以下回滚操作：

|**问题** | **回滚操作** |
|---------|-------------|
| 上传接口异常 | 注释掉 views.py 中的文件处理逻辑，恢复原 wxLogin 行为 |
| 数据库字段缺失 | 执行迁移：python manage.py migrate |
| 静态文件无法访问 | 检查 MEDIA_ROOT 路径和目录权限 |

#### 10.3 监控指标

|- [ ] 文件上传成功率（目标 > 99%）|
|- [ ] 平均上传时间（目标 < 2s）|
|- [ ] 文件大小分布（监控异常大文件）|
|- [ ] 上传失败原因分布（定位问题）|

---

### 附录：版本变更记录

#### V5.1 (2026-02-12)
|- ✅ **接口路径与现有代码1:1对齐**：wxLogin、UploadReportImageView|
|- ✅ **新增完整文件上传流程图**：头像上传、报修图片上传|
|- ✅ **补充后端完整代码示例**：views.py 现有代码|
|- ✅ **补充前端完整对接示例**：基于现有 upload 函数|
|- ✅ **新增兼容性说明**：明确哪些功能已存在、哪些需新增|
|- ✅ **新增上线检查清单**：确保不影响现有功能|
|- ✅ **新增回滚方案**：快速恢复服务|

#### V5.0 (2026-02-11)
|- ✅ 新增文件上传模块文档|
|- ✅ **零新增表设计**：直接利用 `users.avatar` 和 `reports.images`|
|- ✅ **明确URL格式规范**：存入数据库的必须是后端静态资源URL|
|- ✅ 新增用户头像上传接口|
|- ✅ 新增报修图片上传接口|
|- ✅ 新增批量上传报修图片接口|
|- ✅ 新增逻辑闭环流程图|
|- ✅ 新增完整前端对接示例|
|- ✅ 新增FAQ解答微信临时URL处理问题|
|- ✅ 支持本地存储和对象存储两种方案|
