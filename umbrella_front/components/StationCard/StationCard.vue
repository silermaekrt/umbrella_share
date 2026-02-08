<template>
  <view 
    class="station-card" 
    :class="{ 'card-disabled': station.status === 'DISABLED' }"
    @click="handleClick"
  >
    <view class="card-header">
      <text class="station-name">{{ station.name }}</text>
      <view class="level-tag">{{ station.level }}</view>
    </view>
    
    <view class="card-body">
      <view class="address-row">
        <text class="icon">📍</text>
        <text class="address">{{ station.address }}</text>
      </view>
      <view class="contact-row">
        <text class="icon">📞</text>
        <text class="contact">{{ station.contact }}</text>
      </view>
    </view>
    
    <view class="card-footer">
      <view class="distance-row">
        <text class="icon">🚶</text>
        <text class="distance">{{ formatDistance(station.distance) }}</text>
      </view>
      <view class="available-row">
        <text class="available-count" :class="{ 'low-stock': station.available_umbrellas <= 3 }">
          可借: {{ station.available_umbrellas }}
        </text>
      </view>
    </view>
  </view>
</template>

<script setup>
import { formatDistance } from '@/utils/format'

const props = defineProps({
  station: {
    type: Object,
    required: true
  }
})

const emit = defineEmits(['click', 'borrow'])

const handleClick = () => {
  if (props.station.status !== 'DISABLED') {
    emit('click', props.station)
  }
}
</script>

<style scoped>
.station-card {
  background: #fff;
  border-radius: 16rpx;
  padding: 24rpx;
  margin-bottom: 20rpx;
  box-shadow: 0 2rpx 10rpx rgba(0, 0, 0, 0.05);
}

.card-disabled {
  opacity: 0.6;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16rpx;
}

.station-name {
  font-size: 32rpx;
  font-weight: 500;
  color: #333;
}

.level-tag {
  padding: 4rpx 16rpx;
  background: linear-gradient(135deg, #1890ff 0%, #096dd9 100%);
  color: #fff;
  border-radius: 8rpx;
  font-size: 24rpx;
}

.card-body {
  margin-bottom: 16rpx;
}

.address-row,
.contact-row {
  display: flex;
  align-items: center;
  margin-bottom: 8rpx;
}

.icon {
  font-size: 24rpx;
  margin-right: 8rpx;
}

.address {
  font-size: 26rpx;
  color: #666;
  flex: 1;
}

.contact {
  font-size: 26rpx;
  color: #999;
}

.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 16rpx;
  border-top: 1rpx solid #f0f0f0;
}

.distance-row {
  display: flex;
  align-items: center;
}

.distance {
  font-size: 26rpx;
  color: #666;
}

.available-count {
  font-size: 26rpx;
  color: #07c160;
  font-weight: 500;
}

.low-stock {
  color: #ff4d4f;
}
</style>

