<template>
  <view class="index-container">
    <map
      id="map"
      class="map-area"
      :latitude="latitude"
      :longitude="longitude"
      :markers="markers"
      :enable-zoom="true"
      :enable-scroll="true"
      show-location
      @markertap="onMarkerTap"
    />

    <view class="station-list" v-if="stationList.length > 0">
      <scroll-view scroll-x class="scroll-box" :show-scrollbar="false" enhanced>
        <view
          class="station-card"
          v-for="item in stationList"
          :key="item.station_id"
          @click="goToStation(item)"
        >
          <text class="station-name">{{ item.name }}</text>
          <text class="station-distance">{{ formatDistance(item.distance) }}</text>
          <text class="station-umbrellas">可借: {{ item.available_umbrellas }}</text>
        </view>
      </scroll-view>
    </view>

    <view class="bottom-action">
      <button
        class="action-btn"
        :class="[hasOrder ? 'return-btn' : 'borrow-btn']"
        @click="handleAction"
      >
        {{ hasOrder ? '去还伞' : '去借伞' }}
      </button>
    </view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { onShow, onPullDownRefresh } from '@dcloudio/uni-app'
import { getNearbyStations } from '@/api/station'
import { getCurrentOrder } from '@/api/order'
import { checkBorrow } from '@/api/borrow'
import { formatDistance, formatCreditInfo } from '@/utils/format'
import { showLoading, hideLoading, showError } from '@/utils/loading'

const latitude = ref(39.904200)
const longitude = ref(116.407414)
const markers = ref([])
const stationList = ref([])
const hasOrder = ref(false)
const currentOrder = ref(null)
const userCredit = ref({ credit_score: 80, credit_level: 'NORMAL' })
const isRefreshing = ref(false)

const loadData = async () => {
  try {
    // 获取用户实时位置
    console.log('开始获取位置...')
    const location = await uni.getLocation({ type: 'wgs84' })
    console.log('位置获取成功:', location)
    latitude.value = location.latitude
    longitude.value = location.longitude
    console.log(`当前坐标: ${latitude.value}, ${longitude.value}`)

    // 更新地图中心到用户位置
    const mapCtx = uni.createMapContext('map')
    if (mapCtx) {
      mapCtx.moveToLocation()
    }

    const stationRes = await getNearbyStations(
      latitude.value,
      longitude.value,
      20000,
      1,
      10
    )
    stationList.value = stationRes.list
    markers.value = stationRes.list.map((item) => ({
      id: item.station_id,
      latitude: item.latitude,
      longitude: item.longitude,
      // 根据站点状态选择图标：有伞用绿色，无伞用灰色
      iconPath: item.available_umbrellas > 0
        ? '/static/marker-available.png'
        : '/static/marker-empty.png',
      width: 36,
      height: 36,
      callout: {
        content: `${item.name}\n可借: ${item.available_umbrellas}`,
        padding: 10,
        borderRadius: 8,
        display: 'ALWAYS'
      }
    }))

    const orderRes = await getCurrentOrder()
    console.log('=== getCurrentOrder API 返回 ===')
    console.log('orderRes:', orderRes)
    console.log('orderRes 类型:', typeof orderRes)
    console.log('orderRes.order_id:', orderRes && orderRes.order_id)
    console.log('==============================')
    // 只有当 orderRes 有有效的 order_id 时才算有订单
    hasOrder.value = !!(orderRes && orderRes.order_id)
    currentOrder.value = orderRes
  } catch (error) {
    // 定位失败时显示详细错误
    console.error('定位失败:', error)
    uni.showModal({
      title: '定位失败',
      content: `错误信息: ${error.errMsg || error.message || '未知错误'}\n\n请检查：\n1. 微信开发者工具是否开启位置模拟\n2. 手机是否授予位置权限`,
      showCancel: false,
      confirmText: '知道了'
    })
  }
}

// 下拉刷新处理
const handlePullDownRefresh = async () => {
  isRefreshing.value = true
  try {
    await loadData()
  } finally {
    isRefreshing.value = false
    uni.stopPullDownRefresh()
  }
}

// 页面显示时刷新数据
onShow(() => {
  loadData()
})

// 下拉刷新生命周期钩子
onPullDownRefresh(() => {
  handlePullDownRefresh()
})

const handleAction = async () => {
  if (hasOrder.value) {
    if (currentOrder.value && currentOrder.value.order_id) {
      uni.navigateTo({ url: `/pages/return/index?order_id=${currentOrder.value.order_id}` })
    } else {
      uni.showToast({ title: '订单信息获取失败', icon: 'none' })
    }
  } else {
    // 统一使用 loading 工具
    showLoading('检查中...')
    try {
      const checkResult = await checkBorrow()

      // 适配后端返回的 user_credit 字段（后端返回 score/level，前端期望 credit_score/credit_level）
      if (checkResult.user_credit) {
        userCredit.value = formatCreditInfo(checkResult.user_credit)
      }

      if (checkResult.can_borrow) {
        hideLoading()
        uni.navigateTo({ url: '/pages/borrow/scan' })
      } else {
        hideLoading()
        // 显示不可借原因弹窗
        const reasons = checkResult.reasons || []
        uni.showModal({
          title: '暂不可借伞',
          content: reasons.length > 0 ? reasons.join('\n') : '暂时无法借伞，请稍后重试',
          showCancel: false,
          confirmText: '知道了'
        })
      }
    } catch (error) {
      hideLoading()
      showError(error)
    }
  }
}

const goToStation = (item) => {
  uni.navigateTo({
    url: `/pages/station/detail?station_id=${item.station_id}`
  })
}

const onMarkerTap = (e) => {
  const markerId = e.detail.markerId
  const station = stationList.value.find(s => s.station_id === markerId)
  if (station) {
    goToStation(station)
  }
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.index-container {
  display: flex;
  flex-direction: column;
  height: 100vh;
}

.map-area {
  width: 100%;
  flex: 1;
  min-height: 0;
}

.station-list {
  background: #fff;
  padding: 20rpx 0;
  flex-shrink: 0;
}

.scroll-box {
  white-space: nowrap;
  padding: 0 20rpx;
  -webkit-overflow-scrolling: touch;
}

.station-card {
  display: inline-block;
  width: 240rpx;
  padding: 24rpx;
  margin-right: 20rpx;
  background: #f8f8f8;
  border-radius: 16rpx;
  vertical-align: top;
  transition: all 0.2s ease;
  border: 2rpx solid transparent;
}

.station-card:active {
  background: #f0f0f0;
  transform: scale(0.96);
}

.station-name {
  display: block;
  font-size: 28rpx;
  font-weight: bold;
  color: #333;
  margin-bottom: 10rpx;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.station-distance {
  display: block;
  font-size: 24rpx;
  color: #666;
  margin-bottom: 6rpx;
}

.station-umbrellas {
  display: block;
  font-size: 24rpx;
  color: #07c160;
}

.bottom-action {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  padding: 30rpx;
  padding-bottom: calc(30rpx + env(safe-area-inset-bottom));
  background: #fff;
  box-shadow: 0 -2rpx 10rpx rgba(0, 0, 0, 0.1);
}

.action-btn {
  width: 100%;
  height: 96rpx;
  line-height: 96rpx;
  border-radius: 48rpx;
  font-size: 34rpx;
  font-weight: 500;
  transition: all 0.3s ease;
}

.borrow-btn {
  background: #07c160;
  color: #fff;
}

.return-btn {
  background: #1890ff;
  color: #fff;
}
</style>
