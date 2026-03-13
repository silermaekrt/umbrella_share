<template>
  <view class="return-container" :scroll-y="pageScrollEnabled">
    <view class="header">
      <text class="title">选择还伞站点</text>
    </view>
    
    <!-- 最近站点信息 -->
    <view v-if="nearestStation" class="nearest-info">
      <view class="nearest-card">
        <view class="nearest-header">
          <text class="nearest-icon">📍</text>
          <text class="nearest-label">距离最近</text>
        </view>
        <view class="nearest-content">
          <text class="nearest-name">{{ nearestStation.name }}</text>
          <view class="nearest-meta">
            <text class="meta-item">{{ formatDistance(nearestStation.distance) }}</text>
            <text class="meta-divider">|</text>
            <text class="meta-item">站点内已有: {{ nearestStation.available_umbrellas }} 把</text>
          </view>
        </view>
      </view>
    </view>
    
    <!-- 已选站点信息 -->
    <view v-if="selectedStation" class="selected-info">
      <view class="selected-card">
        <view class="selected-header">
          <text class="selected-label">已选站点</text>
        </view>
        <view class="selected-content">
          <text class="selected-name">{{ selectedStation.name }}</text>
          <view class="selected-meta">
            <text class="meta-item">{{ formatDistance(selectedStation.distance) }}</text>
            <text class="meta-divider">|</text>
            <text class="meta-item">站点内已有: {{ selectedStation.available_umbrellas }} 把</text>
          </view>
        </view>
      </view>
    </view>
    
    <view class="station-card">
      <view class="section-title">
        <text class="title-text">附近站点</text>
      </view>
      
      <view
        class="station-item"
        v-for="item in nearbyStations"
        :key="item.station_id"
        @click="selectStation(item)"
        :class="{ 'station-selected': selectedStation && selectedStation.station_id === item.station_id }"
      >
        <view class="station-info">
          <text class="station-name">{{ item.name }}</text>
          <text class="station-address">{{ item.address }}</text>
        </view>
        <view class="station-meta">
          <text class="station-distance">{{ formatDistance(item.distance) }}</text>
          <text class="station-available">站点内已有: {{ item.available_umbrellas }}</text>
        </view>
        <view v-if="selectedStation && selectedStation.station_id === item.station_id" class="check-icon">
          <text>✓</text>
        </view>
      </view>
      
      <view v-if="nearbyStations.length === 0" class="empty-tip">
        <text>暂无可用站点</text>
      </view>
    </view>
    
    <!-- 其他站点 -->
    <view v-if="otherStations.length > 0" class="other-stations">
      <view class="section-title">
        <text class="title-text">其他站点</text>
      </view>
      
      <view class="other-list">
        <view 
          class="other-item"
          v-for="item in otherStations"
          :key="item.station_id"
          @click="selectStation(item)"
        >
          <view class="other-info">
            <text class="other-name">{{ item.name }}</text>
            <view class="other-meta">
              <text class="other-distance">{{ formatDistance(item.distance) }}</text>
              <text class="other-umbrellas">站点内已有: {{ item.available_umbrellas }}</text>
            </view>
          </view>
          <view class="other-arrow">
            <text>›</text>
          </view>
        </view>
      </view>
    </view>
    
    <view class="bottom-action">
      <button 
        class="action-btn"
        :class="{ 'btn-primary': selectedStation, 'btn-disabled': !selectedStation }"
        @click="handleReturn"
        :loading="loading"
        :disabled="!selectedStation || loading"
      >
        确认还伞
      </button>
    </view>
    
    <view v-if="showResult" class="result-popup">
      <view class="popup-mask" @click="closeResult"></view>
      <view class="popup-content">
        <view class="popup-header">
          <text class="popup-title">还伞成功</text>
        </view>
        <view class="popup-body">
          <view class="result-row">
            <text class="result-label">归还站点</text>
            <text class="result-value">{{ returnResult.station_return_name }}</text>
          </view>
          <view class="result-row">
            <text class="result-label">归还时间</text>
            <text class="result-value">{{ formatTime(returnResult.ended_at) }}</text>
          </view>
          <view class="result-row">
            <text class="result-label">用时</text>
            <text class="result-value">{{ returnResult.duration_hours }} 小时</text>
          </view>
          <view class="result-row">
            <text class="result-label">是否逾期</text>
            <text class="result-value" :class="{ 'text-warning': returnResult.is_overdue }">
              {{ returnResult.is_overdue ? '是' : '否' }}
            </text>
          </view>
          <view class="result-row result-credit">
            <text class="result-label">信用分变化</text>
            <text class="result-value" :class="returnResult.credit_change >= 0 ? 'text-success' : 'text-warning'">
              {{ returnResult.credit_change >= 0 ? '+' : '' }}{{ returnResult.credit_change }} 分
            </text>
          </view>
          <view class="result-row">
            <text class="result-label">当前信用分</text>
            <text class="result-value">{{ returnResult.credit_score_after }} 分</text>
          </view>
        </view>
        <view class="popup-footer">
          <button class="btn-complete" @click="completeReturn">完成</button>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { returnUmbrella } from '@/api/return'
import { getNearbyStations } from '@/api/station'
import { formatDistance, formatTime } from '@/utils/format'
import { useLoading } from '@/utils/useLoading'

const { loading, run: runWithLoading, runWithoutLoading } = useLoading({ autoLoading: false })

const nearbyStations = ref([])
const otherStations = ref([])
const selectedStation = ref(null)
const showResult = ref(false)
const returnResult = ref(null)
const orderId = ref(null)
const pageScrollEnabled = ref(true)

// 监听弹窗显示状态，控制页面滚动
const updateScrollEnabled = (enabled) => {
  pageScrollEnabled.value = enabled
  if (typeof uni.pageScrollTo === 'function') {
    // 微信小程序使用 pageScrollTo 禁用滚动
    uni.pageScrollTo({
      scrollTop: 0,
      duration: 0
    })
  }
}

// 距离最近的站点
const nearestStation = computed(() => {
  const allStations = [...nearbyStations.value, ...otherStations.value]
  console.log('所有站点:', allStations)
  // 修复：增加空值检查
  if (!allStations || allStations.length === 0) return null
  // 修复：过滤掉 distance 为 null 或 undefined 的站点
  const validStations = allStations.filter(s => s.distance !== null && s.distance !== undefined)
  if (validStations.length === 0) return null
  const result = validStations.reduce((nearest, current) => {
    return (current.distance < nearest.distance) ? current : nearest
  }, validStations[0])
  console.log('最近站点:', result)
  return result
})

const loadData = async () => {
  // 从 URL 参数获取 order_id
  const pages = getCurrentPages()
  const currentPage = pages[pages.length - 1]
  orderId.value = currentPage.options.order_id

  // 验证 order_id 是否有效
  if (!orderId.value) {
    uni.showModal({
      title: '错误',
      content: '订单信息不存在，请从订单列表进入还伞页面',
      showCancel: false,
      confirmText: '返回订单',
      success: (res) => {
        if (res.confirm) {
          uni.navigateBack({ fail: () => {
            uni.switchTab({ url: '/pages/order/list' })
          }})
        }
      }
    })
    return
  }

  await runWithoutLoading(async () => {
    // 获取用户位置（修复：添加位置权限错误处理）
    let location
    try {
      location = await uni.getLocation({ type: 'gcj02' })
    } catch (locationError) {
      const errMsg = locationError?.errMsg || ''
      if (errMsg.includes('auth deny') || errMsg.includes('permission')) {
        uni.showModal({
          title: '需要位置权限',
          content: '请在设置中开启位置权限，以获取附近的还伞站点',
          confirmText: '去设置',
          cancelText: '返回',
          success: (res) => {
            if (res.confirm) {
              uni.openSetting()
            } else {
              uni.navigateBack()
            }
          }
        })
        return
      }
      // 其他错误使用默认位置或提示用户
      uni.showToast({ title: '获取位置失败，请检查权限', icon: 'none' })
      return
    }

    // 截断到 6 位小数，避免后端精度验证失败
    const lat = parseFloat(location.latitude.toFixed(6))
    const lng = parseFloat(location.longitude.toFixed(6))
    console.log('用户位置:', lat, lng)

    // 获取附近站点（先尝试3公里内）
    const stations = await getNearbyStations(lat, lng, 3000, 1, 20)
    console.log('附近站点:', stations)

    nearbyStations.value = stations.list || []

    // 如果3公里内没有站点，获取更远范围的站点（20公里内）
    if (nearbyStations.value.length === 0) {
      console.log('3公里内无站点，尝试获取更远范围...')
      const farStations = await getNearbyStations(lat, lng, 20000, 1, 20)
      console.log('20公里内站点:', farStations)
      nearbyStations.value = farStations.list || []
    }

    // 如果还是没有找到站点，显示提示
    if (nearbyStations.value.length === 0) {
      uni.showToast({
        title: '暂无可用还伞站点',
        icon: 'none',
        duration: 3000
      })
    }
  })
}

const selectStation = (station) => {
  selectedStation.value = station
}

const handleReturn = async () => {
  if (!orderId.value || !selectedStation.value) return

  try {
    await runWithLoading(async () => {
      const result = await returnUmbrella(orderId.value, selectedStation.value.station_id)
      // 设置还伞结果，用于弹窗显示（优先使用后端返回的站点名称）
      returnResult.value = {
        station_return_name: result.station_return_name || selectedStation.value.name,
        ended_at: result.ended_at,
        duration_hours: result.overdue_hours > 0 ? result.overdue_hours : 0,
        is_overdue: result.is_overdue,
        credit_change: result.credit_change,
        credit_score_after: result.credit_score_after
      }
    }, '还伞中...')

    // 显示结果弹窗
    showResult.value = true
    updateScrollEnabled(false)
  } catch (error) {
    // 错误已在 request.js 中统一处理
  }
}

const closeResult = () => {
  showResult.value = false
  updateScrollEnabled(true)
}

const completeReturn = () => {
  showResult.value = false
  updateScrollEnabled(true)
  uni.reLaunch({ url: '/pages/order/list' })
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.return-container {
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

.nearest-info {
  margin-bottom: 20rpx;
}

.nearest-card {
  background: #fff;
  border-radius: 16rpx;
  padding: 24rpx;
  border-left: 8rpx solid #07c160;
}

.nearest-header {
  display: flex;
  align-items: center;
  margin-bottom: 16rpx;
}

.nearest-icon {
  font-size: 28rpx;
  margin-right: 10rpx;
}

.nearest-label {
  font-size: 24rpx;
  color: #07c160;
  font-weight: 500;
}

.nearest-content {
  padding-left: 38rpx;
}

.nearest-name {
  font-size: 32rpx;
  font-weight: 500;
  color: #333;
  display: block;
  margin-bottom: 12rpx;
}

.nearest-meta {
  display: flex;
  align-items: center;
}

.meta-item {
  font-size: 26rpx;
  color: #666;
}

.meta-divider {
  margin: 0 16rpx;
  color: #ddd;
}

.station-card {
  background: #fff;
  border-radius: 16rpx;
  padding: 30rpx;
}

.station-item {
  display: flex;
  align-items: center;
  padding: 20rpx;
  margin-bottom: 16rpx;
  background: #f9f9f9;
  border-radius: 12rpx;
  border: 2rpx solid transparent;
}

.station-selected {
  border-color: #07c160;
  background: rgba(7, 193, 96, 0.05);
}

.station-info {
  flex: 1;
}

.station-name {
  font-size: 28rpx;
  font-weight: 500;
  color: #333;
  display: block;
}

.station-address {
  font-size: 24rpx;
  color: #999;
  margin-top: 6rpx;
  display: block;
}

.station-meta {
  text-align: right;
  margin-right: 20rpx;
}

.station-distance {
  font-size: 24rpx;
  color: #666;
  display: block;
}

.station-available {
  font-size: 24rpx;
  color: #07c160;
  margin-top: 6rpx;
  display: block;
}

.check-icon {
  width: 48rpx;
  height: 48rpx;
  background: #07c160;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-size: 28rpx;
}

.empty-tip {
  text-align: center;
  padding: 40rpx;
  color: #999;
}

.result-popup {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 1000;
  display: flex;
  align-items: center;
  justify-content: center;
}

.popup-mask {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
}

.popup-content {
  position: relative;
  width: 600rpx;
  background: #fff;
  border-radius: 20rpx;
  overflow: hidden;
}

.popup-header {
  padding: 30rpx;
  text-align: center;
  border-bottom: 1rpx solid #f0f0f0;
}

.popup-title {
  font-size: 36rpx;
  font-weight: bold;
  color: #333;
}

.popup-body {
  padding: 30rpx;
}

.result-row {
  display: flex;
  justify-content: space-between;
  padding: 16rpx 0;
}

.result-label {
  font-size: 28rpx;
  color: #999;
}

.result-value {
  font-size: 28rpx;
  color: #333;
}

.result-credit {
  padding: 20rpx;
  background: #f9f9f9;
  border-radius: 12rpx;
  margin-top: 10rpx;
}

.text-success {
  color: #07c160;
}

.text-warning {
  color: #ff4d4f;
}

.popup-footer {
  padding: 30rpx;
  border-top: 1rpx solid #f0f0f0;
}

.btn-complete {
  width: 100%;
  height: 88rpx;
  line-height: 88rpx;
  background: #07c160;
  color: #fff;
  border-radius: 44rpx;
  font-size: 32rpx;
}
</style>

