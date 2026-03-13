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

    <!-- 站点列表收起/展开区域 -->
    <view class="station-panel" :class="{ expanded: isStationListExpanded }">
      <!-- 三角箭头和提示 -->
      <view class="panel-header" @click="toggleStationList">
        <text class="panel-title">{{ isStationListExpanded ? '收起站点' : '附近站点' }}</text>
        <text class="panel-count" v-if="stationList.length > 0">{{ stationList.length }}个</text>
        <text class="panel-arrow" :class="{ rotated: isStationListExpanded }">▼</text>
      </view>

      <!-- 站点列表内容 -->
      <view class="station-list" v-if="stationList.length > 0 && isStationListExpanded">
        <scroll-view scroll-x class="scroll-box" :show-scrollbar="false">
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
import { formatDistance } from '@/utils/format'
import { checkBorrowEligibility } from '@/utils/borrow'

const latitude = ref(39.904200)
const longitude = ref(116.407414)
const markers = ref([])
const stationList = ref([])
const hasOrder = ref(false)
const currentOrder = ref(null)
const userCredit = ref({ credit_score: 80, credit_level: 'NORMAL' })
const isRefreshing = ref(false)
const isStationListExpanded = ref(false) // 站点列表收起状态

// 切换站点列表展开/收起
const toggleStationList = () => {
  isStationListExpanded.value = !isStationListExpanded.value
}

const loadData = async () => {
  try {
    // 获取用户实时位置
    console.log('开始获取位置...')

    // 先检查并请求位置权限
    let location
    try {
      location = await uni.getLocation({ type: 'gcj02' })
    } catch (locationError) {
      // 位置权限被拒绝或失败
      const errMsg = locationError?.errMsg || ''
      if (errMsg.includes('auth deny') || errMsg.includes('permission')) {
        // 用户拒绝授权，提示手动开启
        uni.showModal({
          title: '需要位置权限',
          content: '请在设置中开启位置权限，以获取附近的站点信息',
          confirmText: '去设置',
          cancelText: '取消',
          success: (res) => {
            if (res.confirm) {
              uni.openSetting()
            }
          }
        })
        return
      }
      // 其他错误尝试使用默认位置
      console.log('位置获取失败，使用默认位置:', locationError)
      location = {
        latitude: latitude.value,
        longitude: longitude.value
      }
    }

    console.log('位置获取成功:', location)
    // 截断到 6 位小数，避免后端精度验证失败
    latitude.value = parseFloat(location.latitude.toFixed(6))
    longitude.value = parseFloat(location.longitude.toFixed(6))
    console.log(`当前坐标: ${latitude.value}, ${longitude.value}`)

    // 更新地图中心到用户位置
    const mapCtx = uni.createMapContext('map')
    if (mapCtx) {
      // 微信小程序中 moveToLocation 不支持传入坐标参数，会自动移动到用户当前位置
      // 真机环境下正常工作，开发者工具中可忽略此错误
      try {
        mapCtx.moveToLocation()
      } catch (e) {
        console.warn('moveToLocation 调用失败:', e)
      }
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

    // 检查订单是否存在且 token 有效（通过验证返回数据结构）
    // 如果 error.isTokenExpired 为 true，说明 token 已过期
    if (orderRes && orderRes.order_id) {
      hasOrder.value = true
      currentOrder.value = orderRes
    } else {
      hasOrder.value = false
      currentOrder.value = null
    }
  } catch (error) {
    // 如果是 401 Token 过期错误，会自动处理跳转，无需额外提示
    if (error && error.isTokenExpired) {
      console.log('Token 已过期，等待用户重新登录')
    } else {
      // 定位失败时显示详细错误
      console.error('获取订单失败:', error)
      uni.showModal({
        title: '获取订单失败',
        content: `错误信息: ${error.errMsg || error.message || '未知错误'}`,
        showCancel: false,
        confirmText: '知道了'
      })
    }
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

const handleAction = () => {
  if (hasOrder.value) {
    if (currentOrder.value && currentOrder.value.order_id) {
      uni.navigateTo({ url: `/pages/return/index?order_id=${currentOrder.value.order_id}` })
    } else {
      uni.showToast({ title: '订单信息获取失败', icon: 'none' })
    }
  } else {
    checkBorrowEligibility({
      userCreditRef: userCredit,
      options: {
        showLoading: true,
        navigateToScan: true
      }
    })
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

/* 站点面板容器 */
.station-panel {
  position: absolute;
  bottom: 140rpx;
  left: 0;
  right: 0;
  background: #fff;
  border-radius: 24rpx 24rpx 0 0;
  box-shadow: 0 -4rpx 20rpx rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
  overflow: hidden;
}

/* 收起状态 */
.station-panel:not(.expanded) {
  padding-bottom: 0;
}

/* 面板头部 */
.panel-header {
  display: flex;
  align-items: center;
  padding: 24rpx 32rpx;
  background: linear-gradient(135deg, #1890ff 0%, #096dd9 100%);
  color: #fff;
}

.panel-title {
  font-size: 30rpx;
  font-weight: bold;
}

.panel-count {
  font-size: 24rpx;
  opacity: 0.9;
  margin-left: 12rpx;
  background: rgba(255, 255, 255, 0.2);
  padding: 4rpx 12rpx;
  border-radius: 20rpx;
}

.panel-arrow {
  margin-left: auto;
  font-size: 24rpx;
  transition: transform 0.3s ease;
}

.panel-arrow.rotated {
  transform: rotate(180deg);
}

/* 站点列表区域 */
.station-list {
  padding: 20rpx 0;
  max-height: 240rpx;
  overflow: hidden;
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
</style>
