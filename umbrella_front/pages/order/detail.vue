<template>
  <view class="detail-container">
    <view v-if="order" class="order-detail">
      <view class="status-header" :class="order.status === 'RENTING' ? 'header-renting' : 'header-returned'">
        <text class="status-text">{{ formatOrderStatus(order.status) }}</text>
      </view>
      
      <view class="section-card">
        <view class="section-title">雨伞信息</view>
        <view class="info-row">
          <text class="info-label">雨伞编码</text>
          <text class="info-value">{{ order.umbrella?.code || '-' }}</text>
        </view>
        <view class="info-row">
          <text class="info-label">累计借出</text>
          <text class="info-value">{{ order.umbrella?.total_rentals || 0 }} 次</text>
        </view>
      </view>
      
      <view class="section-card">
        <view class="section-title">借伞信息</view>
        <view class="info-row">
          <text class="info-label">借伞站点</text>
          <text class="info-value">{{ order.borrow_station.name }}</text>
        </view>
        <view class="info-row">
          <text class="info-label">借伞时间</text>
          <text class="info-value">{{ formatTime(order.started_at) }}</text>
        </view>
        <view v-if="order.status === 'RENTING'" class="info-row">
          <text class="info-label">已借时长</text>
          <text class="info-value highlight">{{ durationHours }} 小时</text>
        </view>
      </view>
      
      <view v-if="order.status === 'RETURNED'" class="section-card">
        <view class="section-title">还伞信息</view>
        <view class="info-row">
          <text class="info-label">还伞站点</text>
          <text class="info-value">{{ order.return_station.name }}</text>
        </view>
        <view class="info-row">
          <text class="info-label">还伞时间</text>
          <text class="info-value">{{ formatTime(order.ended_at) }}</text>
        </view>
        <view class="info-row">
          <text class="info-label">使用时长</text>
          <text class="info-value">{{ order.duration_hours }} 小时</text>
        </view>
      </view>
      
      <view v-if="order.status === 'RETURNED'" class="section-card">
        <view class="section-title">信用变化</view>
        <view class="credit-change">
          <view class="change-row">
            <text class="change-label">是否逾期</text>
            <text class="change-value" :class="{ 'text-warning': order.is_overdue }">
              {{ order.is_overdue ? '是' : '否' }}
            </text>
          </view>
          <view v-if="order.is_overdue" class="change-row">
            <text class="change-label">逾期时长</text>
            <text class="change-value">{{ order.overdue_hours }} 小时</text>
          </view>
          <view class="change-row">
            <text class="change-label">本次变化</text>
            <text class="change-value" :class="getCreditChange >= 0 ? 'text-success' : 'text-warning'">
              {{ getCreditChange >= 0 ? '+' : '' }}{{ getCreditChange }} 分
            </text>
          </view>
        </view>
      </view>
      
      <view v-if="order.status === 'RENTING'" class="action-section">
        <button class="action-btn" @click="goToReturn">
          去还伞
        </button>
      </view>
    </view>
    
    <view v-else class="loading">
      <text>加载中...</text>
    </view>
  </view>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { onShow, onLoad } from '@dcloudio/uni-app'
import { getOrderDetail } from '@/api/order'
import { formatTime, formatOrderStatus } from '@/utils/format'
import { showError } from '@/utils/loading'

const order = ref(null)
const orderId = ref(null)
const refreshTimer = ref(null) // 使用响应式引用管理定时器

// 使用 onLoad 获取路由参数（比 onMounted 更早执行）
onLoad((options) => {
  orderId.value = options.order_id
})

const durationHours = computed(() => {
  if (!order.value) return 0
  // started_at 已经在 loadData 中修正为正确的北京时间
  const timeStr = order.value.started_at
  const start = new Date(timeStr.replace(' ', 'T')).getTime()
  const now = Date.now()
  return ((now - start) / (1000 * 60 * 60)).toFixed(1)
})

const getCreditChange = computed(() => {
  if (!order.value) return 0
  if (order.value.is_overdue) {
    return order.value.overdue_hours > 24 ? -20 : -5
  }
  return 1
})

const loadData = async () => {
  if (!orderId.value) {
    console.error('orderId 为空，无法获取订单详情')
    return
  }
  try {
    const data = await getOrderDetail(orderId.value)
    
    // 调试：打印原始时间数据
    console.log('=== 订单详情时间数据 ===')
    console.log('原始 started_at:', data.started_at)
    console.log('原始 ended_at:', data.ended_at)
    console.log('=========================')
    
    // 兼容处理：检测时间是否少了 8 小时（后端某些接口返回的是 UTC 时间）
    // 如果时间显示在 8:00-12:00 之间，很可能是少了 8 小时
    const fixTimeIfNeeded = (timeStr, fieldName) => {
      if (!timeStr || !timeStr.includes(' ')) return timeStr
      
      const timePart = timeStr.split(' ')[1]
      const hour = parseInt(timePart.split(':')[0], 10)
      
      // 如果小时在 0-8 之间，说明后端返回的是 UTC 时间，需要加 8 小时
      if (hour >= 0 && hour <= 8) {
        console.warn(`检测到 ${fieldName} 时间格式异常（少了8小时），自动修正`)
        const datePart = timeStr.split(' ')[0]
        const [year, month, day] = datePart.split('-').map(Number)
        const [h, min, s] = timePart.split(':').map(Number)
        
        const correctDate = new Date(year, month - 1, day, h + 8, min, s)
        
        const newYear = correctDate.getFullYear()
        const newMonth = String(correctDate.getMonth() + 1).padStart(2, '0')
        const newDay = String(correctDate.getDate()).padStart(2, '0')
        const newHour = String(correctDate.getHours()).padStart(2, '0')
        const newMin = String(correctDate.getMinutes()).padStart(2, '0')
        const newSec = String(correctDate.getSeconds()).padStart(2, '0')
        
        const fixedTime = `${newYear}-${newMonth}-${newDay} ${newHour}:${newMin}:${newSec}`
        console.log(`${fieldName} 修正后:`, fixedTime)
        return fixedTime
      }
      return timeStr
    }
    
    data.started_at = fixTimeIfNeeded(data.started_at, 'started_at')
    data.ended_at = fixTimeIfNeeded(data.ended_at, 'ended_at')
    
    order.value = data
  } catch (error) {
    showError(error)
  }
}

// 页面显示时刷新数据
onShow(() => {
  loadData()
})

const goToReturn = () => {
  uni.navigateTo({ url: `/pages/return/index?order_id=${orderId.value}` })
}

onMounted(() => {
  loadData()

  // 设置定时器，每分钟刷新一次已借时长
  refreshTimer.value = setInterval(() => {
    if (order.value && order.value.status === 'RENTING') {
      // 触发响应式更新
      order.value = { ...order.value }
    }
  }, 60000) // 60秒刷新一次
})

onUnmounted(() => {
  // 清除定时器
  if (refreshTimer.value) {
    clearInterval(refreshTimer.value)
    refreshTimer.value = null
  }
})
</script>

<style scoped>
.detail-container {
  min-height: 100vh;
  background: #f5f5f5;
}

.status-header {
  padding: 40rpx 30rpx;
  display: flex;
  align-items: center;
}

.header-renting {
  background: linear-gradient(135deg, #1890ff 0%, #096dd9 100%);
}

.header-returned {
  background: linear-gradient(135deg, #07c160 0%, #059149 100%);
}

.status-text {
  font-size: 40rpx;
  font-weight: bold;
  color: #fff;
}

.section-card {
  background: #fff;
  margin: 20rpx;
  border-radius: 16rpx;
  padding: 30rpx;
}

.section-title {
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

.highlight {
  color: #1890ff;
  font-weight: 500;
}

.credit-change {
  padding: 10rpx 0;
}

.change-row {
  display: flex;
  justify-content: space-between;
  padding: 12rpx 0;
}

.change-label {
  font-size: 28rpx;
  color: #999;
}

.change-value {
  font-size: 28rpx;
  color: #333;
}

.text-success {
  color: #07c160;
}

.text-warning {
  color: #ff4d4f;
}

.action-section {
  padding: 30rpx;
  margin-top: 20rpx;
}

.action-btn {
  width: 100%;
  height: 96rpx;
  line-height: 96rpx;
  background: #07c160;
  color: #fff;
  border-radius: 48rpx;
  font-size: 34rpx;
  font-weight: 500;
}

.loading {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 100rpx;
  color: #999;
}
</style>

