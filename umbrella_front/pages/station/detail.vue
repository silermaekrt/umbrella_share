<template>
  <view class="detail-container">
    <view v-if="station" class="station-detail">
      <view class="header-section">
        <view class="station-name-row">
          <text class="station-name">{{ station.name }}</text>
          <view class="level-tag">{{ station.level }}级站点</view>
        </view>
        <view class="station-address">
          <text class="icon">📍</text>
          <text>{{ station.address }}</text>
        </view>
        <view class="station-contact">
          <text class="icon">📞</text>
          <text>{{ station.contact }}</text>
        </view>
      </view>
      
      <view class="stats-section">
        <view class="stat-item">
          <text class="stat-value">{{ station.total_umbrellas }}</text>
          <text class="stat-label">总雨伞</text>
        </view>
        <view class="stat-item">
          <text class="stat-value available">{{ station.available_umbrellas }}</text>
          <text class="stat-label">可借</text>
        </view>
        <view class="stat-item">
          <text class="stat-value borrowed">{{ station.borrowed_umbrellas }}</text>
          <text class="stat-label">已借</text>
        </view>
        <view class="stat-item">
          <text class="stat-value lost">{{ station.lost_umbrellas }}</text>
          <text class="stat-label">丢失</text>
        </view>
      </view>
      
      <view class="map-section">
        <map
          class="station-map"
          :latitude="station.latitude"
          :longitude="station.longitude"
          :markers="markers"
          :enable-zoom="true"
          :enable-scroll="true"
          show-location
        />
      </view>
      
      <view v-if="umbrellas.length > 0" class="umbrellas-section">
        <view class="section-header">
          <text class="section-title">可用雨伞</text>
          <text class="section-subtitle">共 {{ umbrellas.length }} 把</text>
        </view>
        
        <view 
          class="umbrella-item"
          v-for="item in umbrellas"
          :key="item.umbrella_id"
          @click="selectUmbrella(item)"
        >
          <view class="umbrella-info">
            <text class="umbrella-code">☂️ {{ item.code }}</text>
            <text class="umbrella-rentals">已借 {{ item.total_rentals }} 次</text>
          </view>
          <view class="umbrella-action">
            <text class="action-text">选择借伞</text>
            <text class="action-icon">›</text>
          </view>
        </view>
      </view>
      
      <view v-else class="empty-section">
        <text class="empty-icon">☂️</text>
        <text class="empty-text">暂无可用雨伞</text>
      </view>
      
      <view class="bottom-action">
        <button 
          class="action-btn"
          :class="[hasOrder ? 'return-btn' : 'borrow-btn']"
          :disabled="!hasOrder && station.available_umbrellas === 0"
          @click="handleAction"
        >
          {{ hasOrder ? '去还伞' : '去借伞' }}
        </button>
      </view>
    </view>
    
    <view v-else class="loading">
      <text>加载中...</text>
    </view>
  </view>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { getStationDetail, getStationUmbrellas } from '@/api/station'
import { getCurrentOrder } from '@/api/order'
import { checkBorrowEligibility } from '@/utils/borrow'
import { useLoading } from '@/utils/useLoading'

const { loading, run } = useLoading()

const stationId = ref(null)
const station = ref(null)
const umbrellas = ref([])
const hasOrder = ref(false)
const currentOrder = ref(null)

const markers = computed(() => {
  if (!station.value) return []
  return [{
    id: station.value.station_id,
    latitude: station.value.latitude,
    longitude: station.value.longitude,
    iconPath: '/static/marker.png',
    width: 40,
    height: 40
  }]
})

const loadData = async () => {
  await run(async () => {
    const [detail, umbrellaList, orderRes] = await Promise.all([
      getStationDetail(stationId.value),
      getStationUmbrellas(stationId.value, 1, 50),
      getCurrentOrder()
    ])

    station.value = detail
    umbrellas.value = umbrellaList.list || []

    // 检查是否有未还订单
    if (orderRes && orderRes.order_id) {
      hasOrder.value = true
      currentOrder.value = orderRes
    } else {
      hasOrder.value = false
      currentOrder.value = null
    }

    uni.setNavigationBarTitle({
      title: detail.name
    })
  })
}

const selectUmbrella = (item) => {
  // 先检查借伞资格，与首页逻辑保持一致
  checkBorrowEligibility({
    onCanBorrow: () => {
      uni.navigateTo({
        url: `/pages/borrow/confirm?umbrella_code=${item.code}&station_id=${stationId.value}&station_name=${station.value.name}`
      })
    },
    options: {
      showLoading: true,
      navigateToScan: false
    }
  })
}

const handleAction = () => {
  if (hasOrder.value) {
    // 有未还订单，跳转到还伞页面
    if (currentOrder.value && currentOrder.value.order_id) {
      uni.navigateTo({ url: `/pages/return/index?order_id=${currentOrder.value.order_id}` })
    } else {
      uni.showToast({ title: '订单信息获取失败', icon: 'none' })
    }
  } else {
    // 没有未还订单，跳转到借伞页面
    checkBorrowEligibility({
      options: {
        showLoading: true,
        navigateToScan: true
      }
    })
  }
}

onMounted(() => {
  const pages = getCurrentPages()
  const currentPage = pages[pages.length - 1]
  stationId.value = currentPage.options.station_id
  loadData()
})
</script>

<style scoped>
.detail-container {
  min-height: 100vh;
  background: #f5f5f5;
  padding-bottom: 200rpx;
}

.header-section {
  background: #fff;
  padding: 30rpx;
  margin-bottom: 20rpx;
}

.station-name-row {
  display: flex;
  align-items: center;
  margin-bottom: 20rpx;
}

.station-name {
  font-size: 40rpx;
  font-weight: bold;
  color: #333;
  margin-right: 20rpx;
}

.level-tag {
  padding: 6rpx 20rpx;
  background: linear-gradient(135deg, #1890ff 0%, #096dd9 100%);
  color: #fff;
  border-radius: 20rpx;
  font-size: 24rpx;
}

.station-address,
.station-contact {
  display: flex;
  align-items: center;
  margin-top: 16rpx;
  font-size: 28rpx;
  color: #666;
}

.icon {
  margin-right: 10rpx;
}

.stats-section {
  display: flex;
  background: #fff;
  padding: 30rpx 0;
  margin-bottom: 20rpx;
}

.stat-item {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  border-right: 1rpx solid #f0f0f0;
}

.stat-item:last-child {
  border-right: none;
}

.stat-value {
  font-size: 40rpx;
  font-weight: bold;
  color: #333;
}

.stat-value.available {
  color: #07c160;
}

.stat-value.borrowed {
  color: #1890ff;
}

.stat-value.lost {
  color: #ff4d4f;
}

.stat-label {
  font-size: 24rpx;
  color: #999;
  margin-top: 8rpx;
}

.map-section {
  margin-bottom: 20rpx;
}

.station-map {
  width: 100%;
  height: 400rpx;
}

.umbrellas-section {
  background: #fff;
  padding: 30rpx;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20rpx;
}

.section-title {
  font-size: 32rpx;
  font-weight: 500;
  color: #333;
}

.section-subtitle {
  font-size: 24rpx;
  color: #999;
}

.umbrella-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 24rpx;
  background: #f9f9f9;
  border-radius: 12rpx;
  margin-bottom: 16rpx;
}

.umbrella-info {
  display: flex;
  flex-direction: column;
}

.umbrella-code {
  font-size: 30rpx;
  font-weight: 500;
  color: #333;
  margin-bottom: 8rpx;
}

.umbrella-rentals {
  font-size: 24rpx;
  color: #999;
}

.umbrella-action {
  display: flex;
  align-items: center;
  color: #07c160;
}

.action-text {
  font-size: 26rpx;
  margin-right: 8rpx;
}

.action-icon {
  font-size: 32rpx;
}

.loading {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 100rpx;
  color: #999;
}
</style>

