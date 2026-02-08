<template>
  <view class="credit-score">
    <view class="score-circle" :style="{ borderColor: levelColor }">
      <text class="score-value">{{ score }}</text>
      <text class="score-label">分</text>
    </view>
    
    <view class="level-info">
      <text class="level-name" :style="{ color: levelColor }">
        {{ formatLevel(level) }}
      </text>
      
      <view class="progress-bar">
        <view 
          class="progress-fill"
          :style="{ 
            width: `${Math.min(score / 150 * 100, 100)}%`,
            background: levelColor 
          }"
        />
      </view>
      
      <text class="next-level" v-if="showDetail && score < 120">
        再得 {{ 120 - score }} 分升级为 {{ formatLevel('EXCELLENT') }}
      </text>
    </view>
  </view>
</template>

<script setup>
import { computed } from 'vue'
import { getCreditLevelColor } from '@/utils/format'

const props = defineProps({
  score: { type: Number, required: true },
  level: { type: String, required: true },
  showDetail: { type: Boolean, default: true }
})

const levelColor = computed(() => {
  return getCreditLevelColor(props.level)
})

const formatLevel = (level) => {
  const names = {
    EXCELLENT: '优秀',
    GOOD: '良好',
    NORMAL: '一般',
    WARNING: '警告',
    FROZEN: '冻结'
  }
  return names[level] || level
}
</script>

<style scoped>
.credit-score {
  display: flex;
  align-items: center;
  padding: 30rpx;
  background: #fff;
  border-radius: 16rpx;
}

.score-circle {
  width: 120rpx;
  height: 120rpx;
  border-radius: 50%;
  border: 8rpx solid;
  display: flex;
  justify-content: center;
  align-items: baseline;
}

.score-value {
  font-size: 48rpx;
  font-weight: bold;
}

.score-label {
  font-size: 24rpx;
  color: #666;
  margin-bottom: 10rpx;
}

.level-info {
  margin-left: 30rpx;
  flex: 1;
}

.level-name {
  font-size: 32rpx;
  font-weight: 500;
}

.progress-bar {
  height: 12rpx;
  background: #eee;
  border-radius: 6rpx;
  margin: 16rpx 0;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  border-radius: 6rpx;
  transition: width 0.3s;
}

.next-level {
  font-size: 24rpx;
  color: #999;
}
</style>

