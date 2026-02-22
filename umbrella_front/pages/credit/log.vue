<template>
  <view class="credit-log-container">
    <!-- 顶部统计 -->
    <view class="header-card">
      <view class="credit-info">
        <text class="label">当前信用分</text>
        <text class="score" :style="{ color: scoreColor }">{{ creditScore }}</text>
        <text class="unit">分</text>
      </view>
      <view class="level-info">
        <text class="level">{{ formattedLevel }}</text>
      </view>
    </view>

    <!-- 筛选标签 -->
    <view class="filter-section">
      <scroll-view class="filter-scroll" scroll-x>
        <view
          class="filter-tag"
          :class="{ active: activeFilter === '' }"
          @click="changeFilter('')"
        >
          全部
        </view>
        <view
          v-for="filter in filterList"
          :key="filter.type"
          class="filter-tag"
          :class="{ active: activeFilter === filter.type }"
          @click="changeFilter(filter.type)"
        >
          {{ filter.label }}
        </view>
      </scroll-view>
    </view>

    <!-- 记录列表 -->
    <view class="log-list">
      <view
        v-for="log in logList"
        :key="log.id"
        class="log-item"
        @click="handleLogClick(log)"
      >
        <view class="log-main">
          <view class="log-time">{{ formatTime(log.created_at) }}</view>
          <view class="log-content">
            <text class="log-type">{{ formatCreditChangeType(log.change_type) }}</text>
            <text
              class="log-amount"
              :class="log.change_amount > 0 ? 'plus' : 'minus'"
            >
              {{ log.change_amount > 0 ? '+' : '' }}{{ log.change_amount }}
            </text>
          </view>
        </view>
        <view class="log-detail">
          <text class="log-score">变动后：{{ log.after_score }}分</text>
          <view v-if="log.related_id" class="log-related">
            <text>关联{{ formatRelatedType(log.related_type) }}：</text>
            <text class="related-no">{{ getRelatedNo(log) }}</text>
            <text class="arrow">›</text>
          </view>
        </view>
      </view>

      <!-- 加载状态 -->
      <view v-if="loading" class="loading-tip">
        <text>加载中...</text>
      </view>

      <!-- 无数据 -->
      <view v-if="!loading && logList.length === 0" class="empty-tip">
        <text>暂无信用分变动记录</text>
      </view>

      <!-- 加载更多 -->
      <view v-if="!loading && hasMore" class="load-more" @click="loadMore">
        <text>加载更多</text>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { getCreditLogs } from '@/api/credit'
import { getCredit } from '@/api/user'
import { showLoading, hideLoading, showError } from '@/utils/loading'
import { formatTime, formatCreditScore, formatCreditLevel } from '@/utils/format'
import { formatCreditChangeType, formatRelatedType } from '@/utils/format'
import { CREDIT_FILTER_LIST } from '@/utils/constants'

const filterList = CREDIT_FILTER_LIST

const logList = ref([])
const loading = ref(false)
const hasMore = ref(true)
const page = ref(1)
const pageSize = 20
const activeFilter = ref('')

const creditScore = ref(80)
const creditLevel = ref('NORMAL')

const formattedLevel = computed(() => {
    return formatCreditLevel(creditLevel.value)
})

const scoreColor = computed(() => {
    // 使用 formatCreditScore 根据分数计算颜色
    return formatCreditScore(creditScore.value)
})

// 加载用户信用分
const loadCreditScore = async () => {
    try {
        const res = await getCredit()
        creditScore.value = res.credit_score || res.score || 80
        creditLevel.value = res.credit_level || res.level || 'NORMAL'
    } catch (error) {
        console.error('获取信用分失败:', error)
    }
}

// 加载信用分记录
const loadLogs = async (reset = false) => {
    if (reset) {
        page.value = 1
        logList.value = []
        hasMore.value = true
    }

    if (!hasMore.value) return

    loading.value = true
    try {
        showLoading()
        const params = {
            page_num: page.value,
            page_size: pageSize,
            change_type: activeFilter.value
        }
        const res = await getCreditLogs(params)

        const newLogs = res.logs || []
        if (newLogs.length < pageSize) {
            hasMore.value = false
        }

        logList.value = [...logList.value, ...newLogs]
        page.value++

        // 更新信用分信息（取第一条记录的 after_score）
        if (logList.value.length > 0) {
            creditScore.value = logList.value[0].after_score
        }
    } catch (error) {
        showError(error)
    } finally {
        loading.value = false
        hideLoading()
    }
}

// 切换筛选
const changeFilter = (type) => {
    activeFilter.value = type
    loadLogs(true)
}

// 加载更多
const loadMore = () => {
    if (!loading.value && hasMore.value) {
        loadLogs()
    }
}

// 点击记录
const handleLogClick = (log) => {
    if (!log.related_id) return

    if (log.related_type === 'REPORT') {
        uni.navigateTo({ url: `/pages/report/detail?id=${log.related_id}` })
    } else if (log.related_type === 'ORDER') {
        uni.navigateTo({ url: `/pages/order/detail?id=${log.related_id}` })
    }
}

// 获取关联单号
const getRelatedNo = (log) => {
    if (log.related_type === 'REPORT' && log.report_no) {
        return log.report_no
    } else if (log.related_type === 'ORDER' && log.order_no) {
        return log.order_no
    }
    return log.related_id || ''
}

onShow(() => {
    loadCreditScore()
    loadLogs(true)
})
</script>

<style scoped>
.credit-log-container {
    min-height: 100vh;
    background: #f5f5f5;
}

.header-card {
    background: linear-gradient(135deg, #1890ff 0%, #096dd9 100%);
    padding: 40rpx 30rpx;
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.credit-info {
    display: flex;
    align-items: baseline;
}

.label {
    font-size: 28rpx;
    color: rgba(255, 255, 255, 0.8);
    margin-right: 16rpx;
}

.score {
    font-size: 72rpx;
    font-weight: bold;
}

.unit {
    font-size: 28rpx;
    color: rgba(255, 255, 255, 0.8);
    margin-left: 8rpx;
}

.level-info {
    padding: 12rpx 24rpx;
    background: rgba(255, 255, 255, 0.2);
    border-radius: 30rpx;
}

.level {
    font-size: 28rpx;
    color: #fff;
}

.filter-section {
    padding: 20rpx 30rpx;
    background: #fff;
}

.filter-scroll {
    white-space: nowrap;
}

.filter-tag {
    display: inline-block;
    padding: 16rpx 28rpx;
    margin-right: 20rpx;
    background: #f5f5f5;
    border-radius: 30rpx;
    font-size: 26rpx;
    color: #666;
}

.filter-tag.active {
    background: #e6f7ff;
    color: #1890ff;
}

.log-list {
    padding: 20rpx;
}

.log-item {
    background: #fff;
    border-radius: 16rpx;
    padding: 30rpx;
    margin-bottom: 20rpx;
}

.log-main {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 16rpx;
}

.log-time {
    font-size: 26rpx;
    color: #999;
}

.log-content {
    display: flex;
    align-items: center;
}

.log-type {
    font-size: 30rpx;
    color: #333;
    margin-right: 20rpx;
}

.log-amount {
    font-size: 34rpx;
    font-weight: bold;
}

.log-amount.plus {
    color: #07c160;
}

.log-amount.minus {
    color: #ff4d4f;
}

.log-detail {
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.log-score {
    font-size: 26rpx;
    color: #999;
}

.log-related {
    display: flex;
    align-items: center;
    font-size: 26rpx;
    color: #1890ff;
}

.related-no {
    max-width: 200rpx;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.arrow {
    margin-left: 8rpx;
}

.loading-tip,
.empty-tip,
.load-more {
    text-align: center;
    padding: 30rpx;
    color: #999;
    font-size: 28rpx;
}

.load-more {
    color: #1890ff;
}
</style>


