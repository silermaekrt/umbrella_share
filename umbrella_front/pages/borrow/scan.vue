<template>
  <view class="scan-container">
    <view class="header">
      <text class="title">扫描雨伞</text>
    </view>
    
    <view class="scan-area">
      <view class="scan-box" @click="handleScan">
        <view class="scan-icon">
          <text class="icon-camera">📷</text>
        </view>
        <text class="scan-text">点击扫描雨伞二维码</text>
      </view>
    </view>
    
    <view v-if="umbrellaInfo" class="result-area">
      <view class="result-card">
        <view class="card-header">
          <text class="card-title">扫描结果</text>
          <text 
            class="status-tag"
            :class="umbrellaInfo.can_borrow ? 'tag-success' : 'tag-error'"
          >
            {{ umbrellaInfo.can_borrow ? '可借' : '不可借' }}
          </text>
        </view>
        
        <view class="info-list">
          <view class="info-row">
            <text class="info-label">雨伞编码</text>
            <text class="info-value">{{ umbrellaInfo.code }}</text>
          </view>
          <view class="info-row">
            <text class="info-label">当前状态</text>
            <text class="info-value">{{ formatUmbrellaStatus(umbrellaInfo.status) }}</text>
          </view>
          <view class="info-row">
            <text class="info-label">所在站点</text>
            <text class="info-value">{{ umbrellaInfo.station.name }}</text>
          </view>
          <view class="info-row">
            <text class="info-label">累计借出</text>
            <text class="info-value">{{ umbrellaInfo.total_rentals }} 次</text>
          </view>
        </view>
        
        <view v-if="!umbrellaInfo.can_borrow" class="reason-box">
          <text class="reason-title">不可借原因</text>
          <text class="reason-text">{{ umbrellaInfo.unavailable_reason }}</text>
        </view>
      </view>
    </view>
    
    <view class="bottom-action">
      <button 
        v-if="umbrellaInfo && umbrellaInfo.can_borrow"
        class="action-btn btn-primary"
        @click="confirmBorrow"
        :loading="loading"
      >
        确认借伞
      </button>
      <button 
        v-else-if="umbrellaInfo"
        class="action-btn btn-default"
        @click="handleScan"
      >
        重新扫描
      </button>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { scanUmbrella } from '@/api/umbrella'
import { formatUmbrellaStatus } from '@/utils/format'
import { showLoading, hideLoading, showError } from '@/utils/loading'

const loading = ref(false)
const umbrellaInfo = ref(null)
const stationId = ref(null)

const handleScan = async () => {
  try {
    const scanRes = await uni.scanCode({ type: 'qrCode' })
    if (scanRes.errMsg === 'scanCode:ok') {
      await processScanResult(scanRes.result)
    }
  } catch (error) {
    uni.showToast({ title: '扫描失败', icon: 'none' })
  }
}

const processScanResult = async (code) => {
  showLoading('查询中...')
  try {
    const res = await scanUmbrella(code)
    umbrellaInfo.value = res
    if (res.station) {
      stationId.value = res.station.station_id
    }
  } catch (error) {
    showError(error)
  } finally {
    hideLoading()
  }
}

const confirmBorrow = async () => {
  if (!umbrellaInfo.value || !umbrellaInfo.value.can_borrow) return
  
  uni.navigateTo({
    // 后端返回 code 字段，需展平为 umbrella_code 用于页面跳转
    url: `/pages/borrow/confirm?umbrella_code=${umbrellaInfo.value.code}&station_id=${stationId.value}&station_name=${umbrellaInfo.value.station.name}`
  })
}
</script>

<style scoped>
.scan-container {
  min-height: 100vh;
  background: #f5f5f5;
  padding: 30rpx;
}

.header {
  padding: 20rpx 0 30rpx;
}

.title {
  font-size: 40rpx;
  font-weight: bold;
  color: #333;
}

.scan-area {
  display: flex;
  justify-content: center;
  padding: 60rpx 0;
}

.scan-box {
  width: 400rpx;
  height: 400rpx;
  background: #fff;
  border-radius: 20rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4rpx 20rpx rgba(0, 0, 0, 0.1);
}

.scan-icon {
  width: 120rpx;
  height: 120rpx;
  background: #f5f5f5;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 20rpx;
}

.icon-camera {
  font-size: 60rpx;
}

.scan-text {
  font-size: 28rpx;
  color: #666;
}

.result-area {
  padding: 20rpx 0;
}

.result-card {
  background: #fff;
  border-radius: 16rpx;
  padding: 30rpx;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 24rpx;
}

.card-title {
  font-size: 32rpx;
  font-weight: 500;
  color: #333;
}

.status-tag {
  padding: 8rpx 24rpx;
  border-radius: 20rpx;
  font-size: 24rpx;
}

.tag-success {
  background: rgba(7, 193, 96, 0.1);
  color: #07c160;
}

.tag-error {
  background: rgba(255, 77, 79, 0.1);
  color: #ff4d4f;
}

.info-list {
  border-top: 1rpx solid #f0f0f0;
  padding-top: 20rpx;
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

.reason-box {
  margin-top: 24rpx;
  padding: 20rpx;
  background: rgba(255, 77, 79, 0.1);
  border-radius: 12rpx;
}

.reason-title {
  font-size: 26rpx;
  color: #ff4d4f;
  margin-bottom: 10rpx;
  display: block;
}

.reason-text {
  font-size: 26rpx;
  color: #666;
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

.btn-default {
  background: #f5f5f5;
  color: #666;
}
</style>

