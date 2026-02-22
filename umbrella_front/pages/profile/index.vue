<template>
  <view class="profile-container">
    <view class="user-header">
      <view class="user-info">
        <!-- 头像区域 -->
        <view class="avatar-wrapper" @click="openEditModal">
          <image class="avatar" :src="avatarUrl" />
        </view>
        <!-- 昵称区域 -->
        <view class="user-text">
          <view class="nickname-row">
            <text class="nickname">{{ userInfo.nickname || '用户' }}</text>
            <!-- 编辑笔图标 -->
            <view class="edit-pen-badge nickname-pen" @click="openEditModal">
              <text class="edit-pen-icon">✏️</text>
            </view>
          </view>
          <text class="user-id" v-if="userInfo.id">ID: {{ userInfo.id }}</text>
        </view>
      </view>
    </view>
    
    <view class="credit-section">
      <view class="credit-card">
        <view class="credit-header">
          <text class="credit-title">信用分</text>
          <text class="credit-value" :style="{ color: creditColor }">{{ userInfo.credit_score }}</text>
          <text class="credit-unit">分</text>
        </view>
        <view class="credit-level" :style="{ color: creditColor }">
          {{ formattedCreditLevel }}
        </view>
        <view class="credit-progress">
          <view class="progress-bar">
            <view 
              class="progress-fill"
              :style="{ 
                width: `${Math.min(userInfo.credit_score / 150 * 100, 100)}%`,
                background: creditColor 
              }"
            />
          </view>
          <view class="progress-labels">
            <text>0</text>
            <text>60</text>
            <text>80</text>
            <text>100</text>
            <text>120</text>
            <text>150</text>
          </view>
        </view>
      </view>
    </view>
    
    <view class="stats-section">
      <view class="stats-card">
        <view class="stat-item">
          <text class="stat-value">{{ userInfo.total_rentals || 0 }}</text>
          <text class="stat-label">借伞次数</text>
        </view>
        <view class="stat-item">
          <text class="stat-value">{{ userInfo.total_returns || 0 }}</text>
          <text class="stat-label">还伞次数</text>
        </view>
        <view class="stat-item">
          <text class="stat-value">{{ userInfo.consecutive_returns || 0 }}</text>
          <text class="stat-label">连续归还</text>
        </view>
      </view>
    </view>
    
    <view class="menu-section">
      <view class="menu-card">
        <view class="menu-item" @click="goToPage('/pages/order/list')">
          <text class="menu-icon">📋</text>
          <text class="menu-text">全部订单</text>
          <text class="menu-arrow">›</text>
        </view>
        <view class="menu-item" @click="goToPage('/pages/credit/log')">
          <text class="menu-icon">📊</text>
          <text class="menu-text">信用分记录</text>
          <text class="menu-arrow">›</text>
        </view>
        <view class="menu-item" @click="goToPage('/pages/report/form')">
          <text class="menu-icon">📝</text>
          <text class="menu-text">申请报修</text>
          <text class="menu-badge">+10分</text>
          <text class="menu-arrow">›</text>
        </view>
        <view class="menu-item" @click="goToPage('/pages/help/index')">
          <text class="menu-icon">❓</text>
          <text class="menu-text">使用帮助</text>
          <text class="menu-arrow">›</text>
        </view>
        <view class="menu-item" @click="goToPage('/pages/about/index')">
          <text class="menu-icon">ℹ️</text>
          <text class="menu-text">关于我们</text>
          <text class="menu-arrow">›</text>
        </view>
      </view>
    </view>
    
    <view class="logout-section">
      <button class="logout-btn" @click="handleLogout">
        退出登录
      </button>
    </view>

    <!-- 编辑弹窗 -->
    <view class="edit-modal" v-if="showEditModal">
      <view class="modal-mask" @click="closeEditModal"></view>
      <view class="modal-content">
        <view class="modal-header">
          <text class="modal-title">编辑资料</text>
          <text class="modal-close" @click="closeEditModal">✕</text>
        </view>
        <view class="modal-body">
          <!-- 头像编辑 -->
          <view class="avatar-edit-section">
            <button class="avatar-edit-wrapper" open-type="chooseAvatar" @chooseavatar="onChooseAvatar">
              <image class="avatar-edit" :src="editAvatarUrl" />
              <view class="avatar-edit-badge">
                <text>更换头像</text>
              </view>
            </button>
          </view>
          <!-- 昵称编辑 -->
          <view class="nickname-edit-section">
            <text class="edit-label">昵称</text>
            <input
              class="nickname-input"
              v-model="editForm.nickname"
              placeholder="请输入昵称"
              maxlength="50"
            />
            <text class="char-count">{{ editForm.nickname.length }}/50</text>
          </view>
        </view>
        <view class="modal-footer">
          <button class="cancel-btn" @click="closeEditModal">取消</button>
          <button class="save-btn" @click="handleSave">保存</button>
        </view>
      </view>
    </view>
  </view>
</template>
<script setup>
import { ref, computed, onMounted } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { getProfile, uploadAvatar, updateUserInfo } from '@/api/user'
import { formatCreditLevel, getCreditLevelColor } from '@/utils/format'
import { logout } from '@/utils/auth'
import { USER_INFO_KEY } from '@/utils/request'
import { useLoading } from '@/utils/useLoading'

const { loading, run: runWithLoading, runWithoutLoading } = useLoading({ autoLoading: false })

const userInfo = ref({
  id: null,
  nickname: '',
  avatar: '',
  credit_score: 80,
  credit_level: 'NORMAL',  // 保持原始英文值
  total_rentals: 0,
  total_returns: 0,
  consecutive_returns: 0
})

// 编辑弹窗显示状态
const showEditModal = ref(false)

// 编辑表单数据
const editForm = ref({
  nickname: '',
  avatar: '',
  avatarFilePath: '' // 临时文件路径，用于上传
})

const creditColor = computed(() => {
  return getCreditLevelColor(userInfo.value.credit_level)
})

// 格式化后的信用等级文字（用于显示）
const formattedCreditLevel = computed(() => {
  return formatCreditLevel(userInfo.value.credit_level)
})

// 处理头像URL，确保始终返回有效的字符串（解决小程序image组件src不合法的问题）
const avatarUrl = computed(() => {
  const url = userInfo.value.avatar
  // 如果是有效的网络URL或本地路径，直接返回
  // 支持：http://, https://, / (本地静态资源), wxfile:// (微信临时文件)
  if (url && (url.startsWith('http://') || url.startsWith('https://') || url.startsWith('/') || url.startsWith('wxfile://'))) {
    return url
  }
  // 否则返回默认头像
  return '/static/default-avatar.png'
})

// 处理编辑表单中的头像URL
const editAvatarUrl = computed(() => {
  const url = editForm.value.avatar || userInfo.value.avatar
  // 支持多种路径格式
  if (url && (url.startsWith('http://') || url.startsWith('https://') || url.startsWith('/') || url.startsWith('wxfile://'))) {
    return url
  }
  return '/static/default-avatar.png'
})

const loadData = async (forceRefresh = false) => {
  const loadFn = async () => {
    // 先调用 getProfile 获取基本信息（已包含 credit_score 和 credit_level）
    const profile = await getProfile()

    userInfo.value = {
      ...profile,
      // 确保有 id 字段，后端返回的是 user_id
      id: profile.user_id || profile.id,
      credit_score: profile.credit_score || 80,
      credit_level: profile.credit_level || 'NORMAL'
    }
  }

  try {
    if (forceRefresh) {
      // 强制刷新时显示 loading
      await runWithLoading(loadFn)
    } else {
      // 非强制刷新时静默加载
      await runWithoutLoading(loadFn)
    }
  } catch (error) {
    // 如果是强制刷新或网络错误，显示错误提示
    // 否则静默使用缓存数据
    if (forceRefresh) {
      const storedUserInfo = uni.getStorageSync(USER_INFO_KEY)
      if (storedUserInfo) {
        userInfo.value = storedUserInfo
      }
      // 这里 runWithLoading 已经显示了错误，不需要再次调用
    } else {
      // 非强制刷新时，使用缓存数据
      const storedUserInfo = uni.getStorageSync(USER_INFO_KEY)
      if (storedUserInfo) {
        userInfo.value = storedUserInfo
      }
    }
  }
}

// TabBar 页面列表（这些页面需要使用 switchTab）
const tabBarPages = [
  '/pages/index/index',
  '/pages/order/list',
  '/pages/profile/index'
]

// 记录来源页面，用于判断是否需要强制刷新
const fromPage = ref('')

const goToPage = (url) => {
  // 检查是否是 TabBar 页面
  const isTabBar = tabBarPages.some(page => url.startsWith(page))
  if (isTabBar) {
    uni.switchTab({ url })
  } else {
    fromPage.value = url  // 记录来源页面
    uni.navigateTo({ url })
  }
}

const handleLogout = () => {
  logout(true)
}

// 选择头像（使用微信新版 chooseAvatar）
const onChooseAvatar = (e) => {
  const { avatarUrl } = e.detail
  if (!avatarUrl) return

  // 微信返回的是临时路径，需要上传到后端
  editForm.value.avatarFilePath = avatarUrl
  editForm.value.avatar = avatarUrl
  console.log('选择的头像临时路径:', avatarUrl)
}

// 打开编辑弹窗
const openEditModal = () => {
  editForm.value.nickname = userInfo.value.nickname || ''
  editForm.value.avatar = userInfo.value.avatar || ''
  editForm.value.avatarFilePath = ''
  showEditModal.value = true
}

// 关闭编辑弹窗
const closeEditModal = () => {
  showEditModal.value = false
}

// 保存修改（核心逻辑）
const handleSave = async () => {
  // 验证昵称不为空
  if (!editForm.value.nickname.trim()) {
    uni.showToast({ title: '请输入昵称', icon: 'none' })
    return
  }

  await runWithLoading(async () => {
    let finalAvatarUrl = editForm.value.avatar

    // 如果更换了头像，先上传
    if (editForm.value.avatarFilePath) {
      console.log('开始上传头像...')
      finalAvatarUrl = await uploadAvatar(editForm.value.avatarFilePath)
      console.log('上传成功，头像URL:', finalAvatarUrl)
    }

    // 重要：后端要求 avatar 不能为空，如果没换头像要传原来的
    if (!finalAvatarUrl) {
      console.log('未更换头像，使用原头像URL:', userInfo.value.avatar)
      finalAvatarUrl = userInfo.value.avatar
    }

    // 调用更新接口
    console.log('准备更新用户信息:', {
      userId: userInfo.value.id,
      nickname: editForm.value.nickname,
      avatar: finalAvatarUrl
    })
    await updateUserInfo(userInfo.value.id, editForm.value.nickname, finalAvatarUrl)

    // 更新本地数据
    userInfo.value.nickname = editForm.value.nickname
    userInfo.value.avatar = finalAvatarUrl

    // 更新本地缓存
    uni.setStorageSync(USER_INFO_KEY, userInfo.value)

    uni.showToast({ title: '修改成功', icon: 'success' })
    closeEditModal()
  }, '保存中...')
}

onMounted(() => {
  loadData()
})

onShow(() => {
  // 从其他页面返回时强制刷新数据，确保显示最新信息
  loadData(true)
})
</script>
<style scoped>
.profile-container {
  min-height: 100vh;
  background: #f5f5f5;
  padding-bottom: 100rpx;
}

.user-header {
  background: linear-gradient(135deg, #1890ff 0%, #096dd9 100%);
  padding: 40rpx 30rpx 100rpx;
}

.user-info {
  display: flex;
  align-items: center;
}

.user-text {
  display: flex;
  flex-direction: column;
}

/* 头像容器 */
.avatar-wrapper {
  position: relative;
}

.avatar-wrapper .avatar {
  width: 120rpx;
  height: 120rpx;
  border-radius: 50%;
  border: 4rpx solid rgba(255, 255, 255, 0.3);
  margin-right: 24rpx;
}

/* 编辑笔图标 */
.edit-pen-badge {
  position: absolute;
  right: -8rpx;
  bottom: -8rpx;
  width: 40rpx;
  height: 40rpx;
  background: #1890ff;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 2rpx solid #fff;
  box-shadow: 0 2rpx 6rpx rgba(0, 0, 0, 0.15);
}

.edit-pen-badge.nickname-pen {
  position: static;
  width: 36rpx;
  height: 36rpx;
  margin-left: 8rpx;
}

.edit-pen-icon {
  font-size: 20rpx;
  color: #fff;
}

/* 昵称行 */
.nickname-row {
  display: flex;
  align-items: center;
  gap: 16rpx;
}

.nickname {
  font-size: 36rpx;
  font-weight: bold;
  color: #fff;
}

.user-id {
  font-size: 24rpx;
  color: rgba(255, 255, 255, 0.7);
  margin-top: 8rpx;
}

.credit-section {
  padding: 0 30rpx;
  margin-top: -60rpx;
}

.credit-card {
  background: #fff;
  border-radius: 16rpx;
  padding: 30rpx;
  box-shadow: 0 4rpx 20rpx rgba(0, 0, 0, 0.1);
}

.credit-header {
  display: flex;
  align-items: baseline;
  justify-content: center;
  margin-bottom: 10rpx;
}

.credit-title {
  font-size: 28rpx;
  color: #999;
  margin-right: 16rpx;
}

.credit-value {
  font-size: 60rpx;
  font-weight: bold;
}

.credit-unit {
  font-size: 24rpx;
  color: #999;
  margin-left: 8rpx;
}

.credit-level {
  text-align: center;
  font-size: 32rpx;
  font-weight: 500;
  margin-bottom: 24rpx;
}

.credit-progress {
  padding: 0 20rpx;
}

.progress-bar {
  height: 12rpx;
  background: #eee;
  border-radius: 6rpx;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  border-radius: 6rpx;
  transition: width 0.3s;
}

.progress-labels {
  display: flex;
  justify-content: space-between;
  margin-top: 10rpx;
}

.progress-labels text {
  font-size: 20rpx;
  color: #999;
}

.stats-section {
  padding: 20rpx 30rpx;
}

.stats-card {
  background: #fff;
  border-radius: 16rpx;
  padding: 30rpx;
  display: flex;
  justify-content: space-around;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.stat-value {
  font-size: 40rpx;
  font-weight: bold;
  color: #333;
}

.stat-label {
  font-size: 24rpx;
  color: #999;
  margin-top: 8rpx;
}

.menu-section {
  padding: 20rpx 30rpx;
}

.menu-card {
  background: #fff;
  border-radius: 16rpx;
  overflow: hidden;
}

.menu-item {
  display: flex;
  align-items: center;
  padding: 28rpx 30rpx;
  border-bottom: 1rpx solid #f0f0f0;
}

.menu-item:last-child {
  border-bottom: none;
}

.menu-icon {
  font-size: 40rpx;
  margin-right: 20rpx;
}

.menu-text {
  flex: 1;
  font-size: 30rpx;
  color: #333;
}

.menu-badge {
  font-size: 22rpx;
  color: #07c160;
  background: #e8f8ee;
  padding: 4rpx 12rpx;
  border-radius: 16rpx;
  margin-right: 10rpx;
}

.menu-arrow {
  font-size: 32rpx;
  color: #ccc;
}

.logout-section {
  padding: 40rpx 30rpx;
}

.logout-btn {
  width: 100%;
  height: 96rpx;
  line-height: 96rpx;
  background: #fff;
  color: #ff4d4f;
  border-radius: 48rpx;
  font-size: 34rpx;
}

/* ==================== 编辑弹窗样式 ==================== */

/* 弹窗容器 */
.edit-modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 999;
}

.modal-mask {
  position: absolute;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.5);
}

.modal-content {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  background: #fff;
  border-radius: 24rpx 24rpx 0 0;
  padding: 30rpx;
}

/* 弹窗头部 */
.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-bottom: 20rpx;
  border-bottom: 1rpx solid #f0f0f0;
}

.modal-title {
  font-size: 32rpx;
  font-weight: bold;
  color: #333;
}

.modal-close {
  font-size: 40rpx;
  color: #999;
  padding: 10rpx;
}

/* 头像编辑区域 */
.avatar-edit-section {
  display: flex;
  justify-content: center;
  padding: 40rpx 0;
}

.avatar-edit-wrapper {
  position: relative;
  background: none;
  border: none;
  padding: 0;
  line-height: normal;
}

.avatar-edit-wrapper::after {
  border: none;
}

.avatar-edit {
  width: 160rpx;
  height: 160rpx;
  border-radius: 50%;
  border: 4rpx solid #f0f0f0;
}

.avatar-edit-badge {
  position: absolute;
  bottom: 0;
  left: 50%;
  transform: translateX(-50%);
  background: #1890ff;
  color: #fff;
  font-size: 22rpx;
  padding: 6rpx 16rpx;
  border-radius: 20rpx;
  white-space: nowrap;
}

/* 昵称编辑区域 */
.nickname-edit-section {
  padding: 20rpx 0;
}

.edit-label {
  font-size: 28rpx;
  color: #333;
  margin-bottom: 16rpx;
  display: block;
}

.nickname-input {
  width: 100%;
  height: 88rpx;
  background: #f5f5f5;
  border-radius: 12rpx;
  padding: 0 24rpx;
  font-size: 30rpx;
}

.char-count {
  font-size: 24rpx;
  color: #999;
  text-align: right;
  margin-top: 8rpx;
  display: block;
}

/* 底部按钮 */
.modal-footer {
  display: flex;
  gap: 20rpx;
  margin-top: 40rpx;
}

.cancel-btn,
.save-btn {
  flex: 1;
  height: 88rpx;
  line-height: 88rpx;
  border-radius: 12rpx;
  font-size: 32rpx;
}

.cancel-btn {
  background: #f5f5f5;
  color: #666;
}

.save-btn {
  background: #1890ff;
  color: #fff;
}
</style>



