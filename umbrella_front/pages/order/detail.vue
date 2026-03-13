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

    <view v-if="loading" class="loading">
      <text>加载中...</text>
    </view>
  </view>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { onShow, onLoad } from '@dcloudio/uni-app'
import { getOrderDetail } from '@/api/order'
import { formatTime, formatOrderStatus, calculateDurationHours } from '@/utils/format'
import { useLoading } from '@/utils/useLoading'

const { loading, run } = useLoading()

const order = ref(null)
const orderId = ref(null)
const refreshTimer = ref(null) // 使用响应式引用管理定时器

// 使用 onLoad 获取路由参数并加载数据（只在这里加载一次）
onLoad((options) => {
  // 兼容：参数可能是 id 或 order_id
  orderId.value = options.id || options.order_id
  loadData()
})

const durationHours = computed(() => {
  if (!order.value) return 0
  return calculateDurationHours(order.value.started_at)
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

  await run(async () => {
    const data = await getOrderDetail(orderId.value)

    // 调试：打印原始时间数据
    console.log('=== 订单详情时间数据 ===')
    console.log('原始 started_at:', data.started_at)
    console.log('原始 ended_at:', data.ended_at)
    console.log('=========================')

    // 后端返回的时间已经是北京时间，直接使用
    order.value = data
  })
}

// 页面显示时不再重复加载数据，避免多次请求
// onShow 只用于从其他页面返回时的简单处理
onShow(() => {
  // 如果需要刷新已借时长，可以通过定时器自动处理
})

const goToReturn = () => {
  uni.navigateTo({ url: `/pages/return/index?order_id=${orderId.value}` })
}

onMounted(() => {
  // 不再在这里调用 loadData()，数据已在 onLoad 中加载
  // 只设置定时器，每分钟刷新一次已借时长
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

