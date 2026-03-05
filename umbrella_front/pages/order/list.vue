<template>
  <view class="list-container">
    <view class="tabs">
      <view 
        class="tab-item"
        :class="{ 'tab-active': currentTab === '' }"
        @click="switchTab('')"
      >
        全部
      </view>
      <view 
        class="tab-item"
        :class="{ 'tab-active': currentTab === 'RENTING' }"
        @click="switchTab('RENTING')"
      >
        借出中
      </view>
      <view 
        class="tab-item"
        :class="{ 'tab-active': currentTab === 'RETURNED' }"
        @click="switchTab('RETURNED')"
      >
        已归还
      </view>
    </view>
    
    <view v-if="orderList.length > 0" class="order-list">
      <view 
        class="order-card"
        v-for="item in orderList"
        :key="item.order_id"
        @click="goToDetail(item)"
      >
        <view class="card-header">
          <text class="order-no">{{ item.order_no }}</text>
          <text 
            class="status-tag"
            :class="item.status === 'RENTING' ? 'tag-renting' : 'tag-returned'"
          >
            {{ formatOrderStatus(item.status) }}
          </text>
        </view>
        
        <view class="card-body">
          <view class="umbrella-info">
            <text class="umbrella-code">☂️ {{ item.umbrella_code || '-' }}</text>
            <text class="order-time">借出时间：{{ item.started_at ? formatTime(item.started_at) : '-' }}</text>
          </view>
          <view class="station-route">
            <text class="route-text">{{ item.station_borrow_name || '-' }}</text>
            <text class="route-arrow">→</text>
            <text class="route-text">{{ item.station_return_name || '-' }}</text>
          </view>
        </view>
        
        <view v-if="item.status === 'RETURNED'" class="card-footer">
          <text v-if="item.is_overdue" class="overdue-tag">逾期</text>
          <text class="return-time">归还时间：{{ formatTime(item.ended_at) }}</text>
        </view>
      </view>
    </view>
    
    <view v-else class="empty-tip">
      <text class="empty-icon">📋</text>
      <text class="empty-text">暂无订单</text>
    </view>
    
    <view v-if="loadingMore" class="loading-tip">
      <text>加载中...</text>
    </view>
    
    <view v-else-if="hasMore && orderList.length > 0" class="load-more" @click="loadMore">
      <text>加载更多</text>
    </view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getOrderList } from '@/api/order'
import { formatTime, formatOrderStatus } from '@/utils/format'
import { useLoading } from '@/utils/useLoading'

const { loading, run: runWithLoading } = useLoading()

const orderList = ref([])
const currentTab = ref('')
const pageNum = ref(1)
const pageSize = 10
const loadingMore = ref(false)
const hasMore = ref(true)
const initialized = ref(false)  // 标记是否已初始化

const loadData = async (refresh = false) => {
  if (refresh) {
    pageNum.value = 1
    orderList.value = []
    hasMore.value = true
  }

  // 修复：增加空值检查，当 refresh 为 true 时强制请求
  if (!hasMore.value && !refresh) return

  // 修复：首次加载时如果没有数据也显示 loading，避免空列表显示
  const isFirstLoad = refresh && orderList.value.length === 0

  // 首次加载显示全屏 loading，加载更多只显示底部 loading
  if (isFirstLoad) {
    await runWithLoading(async () => {
      const res = await getOrderList(pageNum.value, pageSize, currentTab.value)
      // 修复：增加空值处理
      if (res && res.list && res.list.length > 0) {
        orderList.value = res.list
        hasMore.value = res.list.length >= pageSize
        if (hasMore.value) {
          pageNum.value++
        }
      } else {
        hasMore.value = false
        orderList.value = []
      }
    })
  } else {
    // 加载更多
    loadingMore.value = true
    try {
      const res = await getOrderList(pageNum.value, pageSize, currentTab.value)
      if (res.list && res.list.length > 0) {
        orderList.value = refresh ? res.list : [...orderList.value, ...res.list]
        hasMore.value = res.list.length >= pageSize
        if (hasMore.value) {
          pageNum.value++
        }
      } else {
        hasMore.value = false
      }
    } finally {
      loadingMore.value = false
    }
  }

  initialized.value = true  // 标记初始化完成
}

const loadMore = () => {
  if (!loadingMore.value && hasMore.value) {
    loadData(false)
  }
}

const switchTab = (status) => {
  currentTab.value = status
  loadData(true)
}

const goToDetail = (order) => {
  uni.navigateTo({
    url: `/pages/order/detail?order_id=${order.order_id}`
  })
}

onMounted(() => {
  loadData(true)  // 页面加载时获取全部订单
})
</script>

<style scoped>
.list-container {
  min-height: 100vh;
  background: #f5f5f5;
}

.tabs {
  display: flex;
  background: #fff;
  padding: 0 20rpx;
  position: sticky;
  top: 0;
  z-index: 100;
}

.tab-item {
  padding: 24rpx 40rpx;
  font-size: 28rpx;
  color: #666;
  border-bottom: 4rpx solid transparent;
}

.tab-active {
  color: #07c160;
  border-bottom-color: #07c160;
}

.order-list {
  padding: 20rpx;
}

.order-card {
  background: #fff;
  border-radius: 16rpx;
  padding: 24rpx;
  margin-bottom: 20rpx;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-bottom: 20rpx;
  border-bottom: 1rpx solid #f0f0f0;
  margin-bottom: 16rpx;
}

.order-no {
  font-size: 26rpx;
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

.card-body {
  padding-bottom: 16rpx;
}

.umbrella-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12rpx;
}

.umbrella-code {
  font-size: 30rpx;
  font-weight: 500;
  color: #333;
}

.order-time {
  font-size: 24rpx;
  color: #999;
}

.station-route {
  display: flex;
  align-items: center;
}

.route-text {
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

.overdue-tag {
  padding: 4rpx 12rpx;
  background: rgba(255, 77, 79, 0.1);
  color: #ff4d4f;
  border-radius: 8rpx;
  font-size: 22rpx;
}

.return-time {
  font-size: 24rpx;
  color: #999;
}
</style>

