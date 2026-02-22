<template>
  <view class="help-container">
    <view class="help-section">
      <view class="section-title">借伞流程</view>
      <view class="help-card">
        <view class="help-step">
          <view class="step-number">1</view>
          <view class="step-content">
            <text class="step-title">检查资格</text>
            <text class="step-desc">进入首页，点击"去借伞"按钮，系统会自动检查您的借伞资格</text>
          </view>
        </view>
        <view class="help-step">
          <view class="step-number">2</view>
          <view class="step-content">
            <text class="step-title">扫描雨伞</text>
            <text class="step-desc">在借伞站点扫描雨伞上的二维码，确认雨伞信息</text>
          </view>
        </view>
        <view class="help-step">
          <view class="step-number">3</view>
          <view class="step-content">
            <text class="step-title">确认借伞</text>
            <text class="step-desc">确认借伞信息后，点击确认完成借伞</text>
          </view>
        </view>
        <view class="help-step">
          <view class="step-number">4</view>
          <view class="step-content">
            <text class="step-title">取伞使用</text>
            <text class="step-desc">借伞成功后，请在24小时内归还</text>
          </view>
        </view>
      </view>
    </view>
    
    <view class="help-section">
      <view class="section-title">还伞流程</view>
      <view class="help-card">
        <view class="help-step">
          <view class="step-number">1</view>
          <view class="step-content">
            <text class="step-title">选择站点</text>
            <text class="step-desc">在任意正常运营的站点还伞，可通过地图或列表选择</text>
          </view>
        </view>
        <view class="help-step">
          <view class="step-number">2</view>
          <view class="step-content">
            <text class="step-title">确认还伞</text>
            <text class="step-desc">确认还伞站点后，点击确认完成还伞</text>
          </view>
        </view>
        <view class="help-step">
          <view class="step-number">3</view>
          <view class="step-content">
            <text class="step-title">检查结果</text>
            <text class="step-desc">还伞成功后，可查看信用分变化和还伞详情</text>
          </view>
        </view>
      </view>
    </view>
    
    <view class="help-section">
      <view class="section-title">信用分规则</view>
      <view class="help-card">
        <view class="rule-item">
          <text class="rule-icon">✓</text>
          <text class="rule-text">按时归还（≤24小时）: <text class="rule-value">+1 分</text></text>
        </view>
        <view class="rule-item">
          <text class="rule-icon">✓</text>
          <text class="rule-text">归还里程碑（第3/6/9次）: <text class="rule-value">+3 分</text></text>
        </view>
        <view class="rule-item">
          <text class="rule-icon">✓</text>
          <text class="rule-text">连续10次按时归还: <text class="rule-value">+5 分</text></text>
        </view>
        <view class="rule-item">
          <text class="rule-icon error">✗</text>
          <text class="rule-text">逾期≤24小时归还: <text class="rule-value error">-5 分</text></text>
        </view>
        <view class="rule-item">
          <text class="rule-icon error">✗</text>
          <text class="rule-text">逾期>24小时归还: <text class="rule-value error">-20 分</text></text>
        </view>
        <view class="rule-item">
          <text class="rule-icon error">✗</text>
          <text class="rule-text">超7天未还（买断）: <text class="rule-value error">-50 分</text></text>
        </view>
      </view>
    </view>
    
    <view class="help-section">
      <view class="section-title">信用等级</view>
      <view class="level-grid">
        <view class="level-item excellent">
          <text class="level-name">优秀</text>
          <text class="level-range">120-150分</text>
          <text class="level-desc">可借2把</text>
        </view>
        <view class="level-item good">
          <text class="level-name">良好</text>
          <text class="level-range">100-119分</text>
          <text class="level-desc">正常借伞</text>
        </view>
        <view class="level-item normal">
          <text class="level-name">一般</text>
          <text class="level-range">80-99分</text>
          <text class="level-desc">正常借伞</text>
        </view>
        <view class="level-item warning">
          <text class="level-name">警告</text>
          <text class="level-range">60-79分</text>
          <text class="level-desc">限制借伞</text>
        </view>
        <view class="level-item frozen">
          <text class="level-name">冻结</text>
          <text class="level-range">0-59分</text>
          <text class="level-desc">禁止借伞</text>
        </view>
      </view>
    </view>
    
    <view class="help-section">
      <view class="section-title">常见问题</view>
      <view class="faq-list">
        <view class="faq-item">
          <view class="faq-question" @click="toggleFaq(1)">
            <text class="faq-icon">Q</text>
            <text class="faq-text">雨伞丢失怎么办？</text>
            <text class="faq-arrow" :class="{ 'arrow-up': expandedFaq === 1 }">›</text>
          </view>
          <view v-if="expandedFaq === 1" class="faq-answer">
            <text>如雨伞丢失，请及时联系客服处理。超过7天未归还将自动买断，扣除50信用分。</text>
          </view>
        </view>
        
        <view class="faq-item">
          <view class="faq-question" @click="toggleFaq(2)">
            <text class="faq-icon">Q</text>
            <text class="faq-text">可以跨站点还伞吗？</text>
            <text class="faq-arrow" :class="{ 'arrow-up': expandedFaq === 2 }">›</text>
          </view>
          <view v-if="expandedFaq === 2" class="faq-answer">
            <text>可以。您可以在任意正常运营的站点归还雨伞，不限于借伞站点。</text>
          </view>
        </view>
        
        <view class="faq-item">
          <view class="faq-question" @click="toggleFaq(3)">
            <text class="faq-icon">Q</text>
            <text class="faq-text">信用分有什么作用？</text>
            <text class="faq-arrow" :class="{ 'arrow-up': expandedFaq === 3 }">›</text>
          </view>
          <view v-if="expandedFaq === 3" class="faq-answer">
            <text>信用分决定您的信用等级，影响借伞数量和权限。分数越高，可享受的权益越多。</text>
          </view>
        </view>
        
        <view class="faq-item">
          <view class="faq-question" @click="toggleFaq(4)">
            <text class="faq-icon">Q</text>
            <text class="faq-text">如何提升信用分？</text>
            <text class="faq-arrow" :class="{ 'arrow-up': expandedFaq === 4 }">›</text>
          </view>
          <view v-if="expandedFaq === 4" class="faq-answer">
            <text>按时归还雨伞可累积信用分，连续按时归还还有额外奖励。按时归还越多，信用提升越快。</text>
          </view>
        </view>
      </view>
    </view>
    
    <view class="contact-section">
      <text class="contact-title">如有其他问题，请联系客服</text>
      <button class="contact-btn">联系客服</button>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'

const expandedFaq = ref(null)

const toggleFaq = (index) => {
  if (expandedFaq.value === index) {
    expandedFaq.value = null
  } else {
    expandedFaq.value = index
  }
}
</script>

<style scoped>
.help-container {
  min-height: 100vh;
  background: #f5f5f5;
  padding: 20rpx;
  padding-bottom: 100rpx;
}

.help-section {
  margin-bottom: 30rpx;
}

.section-title {
  font-size: 32rpx;
  font-weight: bold;
  color: #333;
  margin-bottom: 20rpx;
  padding-left: 10rpx;
}

.help-card {
  background: #fff;
  border-radius: 16rpx;
  padding: 20rpx;
}

.help-step {
  display: flex;
  align-items: flex-start;
  padding: 20rpx 0;
  border-bottom: 1rpx solid #f0f0f0;
}

.help-step:last-child {
  border-bottom: none;
}

.step-number {
  width: 56rpx;
  height: 56rpx;
  background: linear-gradient(135deg, #07c160 0%, #059149 100%);
  color: #fff;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28rpx;
  font-weight: bold;
  margin-right: 20rpx;
  flex-shrink: 0;
}

.step-content {
  flex: 1;
}

.step-title {
  font-size: 28rpx;
  font-weight: 500;
  color: #333;
  margin-bottom: 8rpx;
  display: block;
}

.step-desc {
  font-size: 26rpx;
  color: #666;
  line-height: 1.5;
}

.rule-item {
  display: flex;
  align-items: center;
  padding: 16rpx 0;
  border-bottom: 1rpx solid #f0f0f0;
}

.rule-item:last-child {
  border-bottom: none;
}

.rule-icon {
  width: 40rpx;
  height: 40rpx;
  background: rgba(7, 193, 96, 0.1);
  color: #07c160;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24rpx;
  margin-right: 16rpx;
}

.rule-icon.error {
  background: rgba(255, 77, 79, 0.1);
  color: #ff4d4f;
}

.rule-text {
  font-size: 26rpx;
  color: #666;
  flex: 1;
}

.rule-value {
  color: #07c160;
  font-weight: 500;
}

.rule-value.error {
  color: #ff4d4f;
}

.level-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20rpx;
}

.level-item {
  background: #fff;
  border-radius: 16rpx;
  padding: 24rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.level-name {
  font-size: 32rpx;
  font-weight: 500;
  margin-bottom: 8rpx;
}

.level-item.excellent .level-name { color: #FFD700; }
.level-item.good .level-name { color: #52c41a; }
.level-item.normal .level-name { color: #1890ff; }
.level-item.warning .level-name { color: #faad14; }
.level-item.frozen .level-name { color: #ff4d4f; }

.level-range {
  font-size: 24rpx;
  color: #999;
  margin-bottom: 8rpx;
}

.level-desc {
  font-size: 24rpx;
  color: #666;
}

.faq-list {
  background: #fff;
  border-radius: 16rpx;
  overflow: hidden;
}

.faq-item {
  border-bottom: 1rpx solid #f0f0f0;
}

.faq-item:last-child {
  border-bottom: none;
}

.faq-question {
  display: flex;
  align-items: center;
  padding: 28rpx 24rpx;
}

.faq-icon {
  width: 48rpx;
  height: 48rpx;
  background: #1890ff;
  color: #fff;
  border-radius: 8rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 26rpx;
  font-weight: bold;
  margin-right: 16rpx;
}

.faq-text {
  flex: 1;
  font-size: 28rpx;
  color: #333;
}

.faq-arrow {
  font-size: 32rpx;
  color: #ccc;
  transition: transform 0.3s;
}

.faq-arrow.arrow-up {
  transform: rotate(90deg);
}

.faq-answer {
  padding: 0 24rpx 24rpx 88rpx;
  font-size: 26rpx;
  color: #666;
  line-height: 1.6;
}

.contact-section {
  background: #fff;
  border-radius: 16rpx;
  padding: 40rpx;
  text-align: center;
  margin-top: 20rpx;
}

.contact-title {
  font-size: 26rpx;
  color: #999;
  margin-bottom: 24rpx;
  display: block;
}

.contact-btn {
  width: 300rpx;
  height: 80rpx;
  line-height: 80rpx;
  background: #07c160;
  color: #fff;
  border-radius: 40rpx;
  font-size: 30rpx;
}
</style>

