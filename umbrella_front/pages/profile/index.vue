<template>
  <view class="profile-container">
    <view class="user-header">
      <view class="user-info">
        <image class="avatar" :src="userInfo.avatar || '/static/default-avatar.png'" />
        <view class="user-text">
          <text class="nickname">{{ userInfo.nickname || '用户' }}</text>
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
  </view>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { getProfile, getCredit } from '@/api/user'
import { formatCreditLevel, getCreditLevelColor } from '@/utils/format'
import { logout } from '@/utils/auth'
import { USER_INFO_KEY } from '@/utils/request'
import { showError } from '@/utils/loading'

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

const creditColor = computed(() => {
  return getCreditLevelColor(userInfo.value.credit_level)
})

// 格式化后的信用等级文字（用于显示）
const formattedCreditLevel = computed(() => {
  return formatCreditLevel(userInfo.value.credit_level)
})

const loadData = async () => {
  try {
    const [profile, credit] = await Promise.all([
      getProfile(),
      getCredit()
    ])
    
    userInfo.value = {
      ...profile,
      // credit_level 保持英文枚举值不变，用于计算颜色
      credit_score: credit.credit_score || profile.credit_score,
      credit_level: credit.credit_level || profile.credit_level || 'NORMAL'
    }
  } catch (error) {
    const storedUserInfo = uni.getStorageSync(USER_INFO_KEY)
    if (storedUserInfo) {
      userInfo.value = storedUserInfo
    }
    showError(error)
  }
}

// TabBar 页面列表（这些页面需要使用 switchTab）
const tabBarPages = [
  '/pages/index/index',
  '/pages/order/list',
  '/pages/profile/index'
]

const goToPage = (url) => {
  // 检查是否是 TabBar 页面
  const isTabBar = tabBarPages.some(page => url.startsWith(page))
  if (isTabBar) {
    uni.switchTab({ url })
  } else {
    uni.navigateTo({ url })
  }
}

const handleLogout = () => {
  logout(true)
}

onMounted(() => {
  loadData()
})

onShow(() => {
  loadData()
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

.avatar {
  width: 120rpx;
  height: 120rpx;
  border-radius: 50%;
  border: 4rpx solid rgba(255, 255, 255, 0.3);
  margin-right: 24rpx;
}

.user-text {
  display: flex;
  flex-direction: column;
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
</style>

