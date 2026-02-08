<template>
  <view class="order-card" @click="handleClick">
    <view class="card-header">
      <text class="order-no">{{ order.order_no }}</text>
      <view 
        class="status-tag"
        :class="getStatusClass"
      >
        {{ formatOrderStatus(order.status) }}
      </view>
    </view>
    
    <view class="card-body">
      <view class="umbrella-row">
        <text class="umbrella-icon">☂️</text>
        <text class="umbrella-code">{{ order.umbrella_code }}</text>
        <text class="order-time">{{ formatTime(order.started_at) }}</text>
      </view>
      
      <view class="route-row">
        <text class="route-station">{{ order.station_borrow_name }}</text>
        <text class="route-arrow">→</text>
        <text class="route-station">{{ order.station_return_name || '待还' }}</text>
      </view>
    </view>
    
    <view v-if="order.status === 'RETURNED'" class="card-footer">
      <view class="return-info">
        <text v-if="order.is_overdue" class="overdue-tag">逾期</text>
        <text class="return-time">{{ formatTime(order.ended_at) }}</text>
      </view>
      <view v-if="order.is_overdue" class="credit-deduct">
        <text class="credit-deduct-text">信用分{{ getOverdueDeduct }}</text>
      </view>
    </view>
    
    <view v-else class="card-footer renting">
      <text class="renting-text">借出中</text>
      <text class="renting-time">{{ formatTime(order.started_at) }}</text>
    </view>
  </view>
</template>

<script setup>
import { computed } from 'vue'
import { formatTime } from '@/utils/format'
import { formatOrderStatus } from '@/utils/format'

const props = defineProps({
  order: {
    type: Object,
    required: true
  }
})

const emit = defineEmits(['click'])

const getStatusClass = computed(() => {
  if (props.order.status === 'RENTING') return 'tag-renting'
  if (props.order.is_overdue) return 'tag-overdue'
  return 'tag-returned'
})

/**
 * 获取逾期扣分（订单列表可能不返回 overdue_hours）
 */
const getOverdueDeduct = computed(() => {
  const hours = props.order.overdue_hours || 0
  return hours > 24 ? -20 : -5
})

const handleClick = () => {
  emit('click', props.order)
}
</script>

<style scoped>
.order-card {
  background: #fff;
  border-radius: 16rpx;
  padding: 24rpx;
  margin-bottom: 20rpx;
  box-shadow: 0 2rpx 10rpx rgba(0, 0, 0, 0.05);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16rpx;
}

.order-no {
  font-size: 24rpx;
  color: #999;
}

.status-tag {
  padding: 6rpx 20rpx;
  border-radius: 20rpx;
  font-size: 24rpx;
}

.tag-renting {
  background: rgba(24, 144, 255, 0.1);
  color: #1890ff;
}

.tag-returned {
  background: rgba(7, 193, 96, 0.1);
  color: #07c160;
}

.tag-overdue {
  background: rgba(255, 77, 79, 0.1);
  color: #ff4d4f;
}

.card-body {
  margin-bottom: 16rpx;
}

.umbrella-row {
  display: flex;
  align-items: center;
  margin-bottom: 12rpx;
}

.umbrella-icon {
  font-size: 28rpx;
  margin-right: 8rpx;
}

.umbrella-code {
  font-size: 30rpx;
  font-weight: 500;
  color: #333;
  flex: 1;
}

.order-time {
  font-size: 24rpx;
  color: #999;
}

.route-row {
  display: flex;
  align-items: center;
}

.route-station {
  font-size: 26rpx;
  color: #666;
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.route-arrow {
  margin: 0 16rpx;
  color: #999;
}

.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 16rpx;
  border-top: 1rpx solid #f0f0f0;
}

.return-info {
  display: flex;
  align-items: center;
}

.overdue-tag {
  padding: 4rpx 12rpx;
  background: rgba(255, 77, 79, 0.1);
  color: #ff4d4f;
  border-radius: 8rpx;
  font-size: 22rpx;
  margin-right: 12rpx;
}

.return-time {
  font-size: 24rpx;
  color: #999;
}

.credit-deduct {
  padding: 4rpx 12rpx;
  background: rgba(255, 77, 79, 0.1);
  border-radius: 8rpx;
}

.credit-deduct-text {
  font-size: 22rpx;
  color: #ff4d4f;
}

.card-footer.renting {
  justify-content: flex-start;
}

.renting-text {
  padding: 4rpx 12rpx;
  background: rgba(24, 144, 255, 0.1);
  color: #1890ff;
  border-radius: 8rpx;
  font-size: 22rpx;
  margin-right: 12rpx;
}

.renting-time {
  font-size: 24rpx;
  color: #999;
}
</style>

