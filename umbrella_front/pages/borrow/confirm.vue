<template>
  <view class="confirm-container">
    <view class="header">
      <text class="title">确认借伞</text>
    </view>
    
    <view class="info-card">
      <view class="card-title">雨伞信息</view>
      <view class="info-row">
        <text class="info-label">雨伞编码</text>
        <text class="info-value">{{ umbrellaCode }}</text>
      </view>
      <view class="info-row">
        <text class="info-label">当前状态</text>
        <text class="info-value status-normal">✓ 正常</text>
      </view>
    </view>
    
    <view class="info-card">
      <view class="card-title">借伞站点</view>
      <view class="info-row">
        <text class="info-label">站点名称</text>
        <text class="info-value">{{ stationName }}</text>
      </view>
    </view>
    
    <view class="info-card">
      <view class="card-title">用户信息</view>
      <view class="info-row">
        <text class="info-label">信用分</text>
        <text class="info-value" :style="{ color: creditColor }">
          {{ userCredit.credit_score }} 分
        </text>
      </view>
      <view class="info-row">
        <text class="info-label">信用等级</text>
        <text class="info-value">{{ formatCreditLevel(userCredit.credit_level) }}</text>
      </view>
    </view>
    
    <view class="tips-box">
      <text class="tips-title">借伞须知</text>
      <view class="tips-list">
        <text class="tips-item">1. 请在24小时内归还</text>
        <text class="tips-item">2. 按时归还可累积信用分</text>
        <text class="tips-item">3. 逾期将影响信用等级</text>
      </view>
    </view>
    
    <view class="bottom-action">
      <button 
        class="action-btn btn-primary"
        @click="handleConfirm"
        :loading="loading"
      >
        确认借伞
      </button>
    </view>
  </view>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { createBorrowOrder } from '@/api/borrow'
import { getCredit } from '@/api/user'
import { formatCreditLevel, getCreditLevelColor } from '@/utils/format'
import { showError } from '@/utils/loading'

const loading = ref(false)
const umbrellaCode = ref('')
const stationId = ref(null)
const stationName = ref('')
const userCredit = ref({ credit_score: 80, credit_level: 'NORMAL' })

const creditColor = computed(() => {
  return getCreditLevelColor(userCredit.value.credit_level)
})

onMounted(() => {
  const pages = getCurrentPages()
  const currentPage = pages[pages.length - 1]
  const options = currentPage.options
  
  umbrellaCode.value = options.umbrella_code || ''
  stationId.value = options.station_id ? Number(options.station_id) : null
  stationName.value = options.station_name || ''
  
  loadCredit()
})

const loadCredit = async () => {
  try {
    const credit = await getCredit()
    userCredit.value = credit
  } catch (error) {
    console.error('获取信用信息失败', error)
  }
}

const handleConfirm = async () => {
  // 修复：增加参数校验
  if (!umbrellaCode.value) {
    uni.showToast({ title: '雨伞编码错误', icon: 'none' })
    return
  }
  if (!stationId.value) {
    uni.showToast({ title: '站点信息错误', icon: 'none' })
    return
  }

  loading.value = true
  try {
    const order = await createBorrowOrder(umbrellaCode.value, stationId.value)
    
    uni.showToast({ title: '借伞成功', icon: 'success' })
    
    setTimeout(() => {
      uni.reLaunch({
        url: '/pages/index/index'
      })
    }, 1500)
    
  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.confirm-container {
  min-height: 100vh;
  background: #f5f5f5;
  padding: 30rpx;
  padding-bottom: 200rpx;
}

.header {
  padding: 20rpx 0 30rpx;
}

.title {
  font-size: 40rpx;
  font-weight: bold;
  color: #333;
}

.info-card {
  background: #fff;
  border-radius: 16rpx;
  padding: 30rpx;
  margin-bottom: 20rpx;
}

.card-title {
  font-size: 30rpx;
  font-weight: 500;
  color: #333;
  margin-bottom: 20rpx;
  padding-bottom: 16rpx;
  border-bottom: 1rpx solid #f0f0f0;
}

.info-row {
  display: flex;
  justify-content: space-between;
  padding: 16rpx 0;
}

.info-label {
  font-size: 28rpx;
  color: #999;
}

.info-value {
  font-size: 28rpx;
  color: #333;
}

.status-normal {
  color: #07c160;
}

.tips-box {
  background: rgba(24, 144, 255, 0.1);
  border-radius: 16rpx;
  padding: 24rpx;
  margin-bottom: 20rpx;
}

.tips-title {
  font-size: 28rpx;
  font-weight: 500;
  color: #1890ff;
  margin-bottom: 16rpx;
  display: block;
}

.tips-list {
  display: flex;
  flex-direction: column;
}

.tips-item {
  font-size: 26rpx;
  color: #666;
  margin-top: 8rpx;
}

.tips-item:first-child {
  margin-top: 0;
}

.bottom-action {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  padding: 30rpx;
  background: #fff;
}

.action-btn {
  width: 100%;
  height: 96rpx;
  line-height: 96rpx;
  border-radius: 48rpx;
  font-size: 34rpx;
  font-weight: 500;
}

.btn-primary {
  background: #07c160;
  color: #fff;
}
</style>

