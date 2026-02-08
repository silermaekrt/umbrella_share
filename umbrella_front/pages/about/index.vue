<template>
  <view class="about-container">
    <view class="logo-section">
      <image class="app-logo" src="/static/logo.png" />
      <text class="app-name">共享雨伞</text>
      <text class="app-version">版本 1.0.0</text>
    </view>
    
    <view class="about-section">
      <view class="section-title">关于我们</view>
      <view class="about-content">
        <text class="about-text">
          共享雨伞是一款便捷的城市雨伞租赁服务应用，致力于为用户提供随时随地的雨伞借用服务。
          我们通过智能物联网技术，实现雨伞的智能化管理和借还操作，让您的出行更加便捷。
        </text>
      </view>
    </view>
    
    <view class="features-section">
      <view class="section-title">产品特点</view>
      <view class="feature-list">
        <view class="feature-item">
          <view class="feature-icon">🔒</view>
          <view class="feature-text">
            <text class="feature-title">信用免押</text>
            <text class="feature-desc">基于信用体系，免押金借伞</text>
          </view>
        </view>
        <view class="feature-item">
          <view class="feature-icon">⚡</view>
          <view class="feature-text">
            <text class="feature-title">快速借还</text>
            <text class="feature-desc">扫码即借，随处可还</text>
          </view>
        </view>
        <view class="feature-item">
          <view class="feature-icon">📍</view>
          <view class="feature-text">
            <text class="feature-title">智能推荐</text>
            <text class="feature-desc">附近站点一键导航</text>
          </view>
        </view>
        <view class="feature-item">
          <view class="feature-icon">⭐</view>
          <view class="feature-text">
            <text class="feature-title">信用积累</text>
            <text class="feature-desc">按时归还，信用越用越好</text>
          </view>
        </view>
      </view>
    </view>
    
    <view class="contact-section">
      <view class="section-title">联系我们</view>
      <view class="contact-list">
        <view class="contact-item">
          <text class="contact-icon">📧</text>
          <text class="contact-text">service@umbrella.com</text>
        </view>
        <view class="contact-item">
          <text class="contact-icon">📞</text>
          <text class="contact-text">400-123-4567</text>
        </view>
        <view class="contact-item">
          <text class="contact-icon">🌐</text>
          <text class="contact-text">www.umbrella.com</text>
        </view>
      </view>
    </view>
    
    <view class="protocol-section">
      <view class="protocol-links">
        <text class="protocol-link" @click="openProtocol('service')">服务协议</text>
        <text class="protocol-divider">|</text>
        <text class="protocol-link" @click="openProtocol('privacy')">隐私政策</text>
      </view>
      <text class="copyright">© 2024 共享雨伞 版权所有</text>
    </view>
  </view>
</template>

<script setup>
const openProtocol = (type) => {
  if (type === 'service') {
    uni.showModal({
      title: '服务协议',
      content: '服务协议内容...',
      showCancel: false
    })
  } else {
    uni.showModal({
      title: '隐私政策',
      content: '隐私政策内容...',
      showCancel: false
    })
  }
}
</script>

<style scoped>
.about-container {
  min-height: 100vh;
  background: #f5f5f5;
  padding: 40rpx 30rpx;
}

.logo-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 60rpx 0;
}

.app-logo {
  width: 160rpx;
  height: 160rpx;
  border-radius: 36rpx;
  margin-bottom: 24rpx;
}

.app-name {
  font-size: 40rpx;
  font-weight: bold;
  color: #333;
  margin-bottom: 12rpx;
}

.app-version {
  font-size: 26rpx;
  color: #999;
}

.about-section,
.features-section,
.contact-section {
  background: #fff;
  border-radius: 16rpx;
  padding: 30rpx;
  margin-bottom: 30rpx;
}

.section-title {
  font-size: 32rpx;
  font-weight: bold;
  color: #333;
  margin-bottom: 24rpx;
}

.about-text {
  font-size: 28rpx;
  color: #666;
  line-height: 1.8;
}

.feature-list {
  display: flex;
  flex-direction: column;
}

.feature-item {
  display: flex;
  align-items: center;
  padding: 20rpx 0;
  border-bottom: 1rpx solid #f0f0f0;
}

.feature-item:last-child {
  border-bottom: none;
}

.feature-icon {
  width: 80rpx;
  height: 80rpx;
  background: rgba(7, 193, 96, 0.1);
  border-radius: 16rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 40rpx;
  margin-right: 24rpx;
}

.feature-text {
  flex: 1;
}

.feature-title {
  font-size: 28rpx;
  font-weight: 500;
  color: #333;
  margin-bottom: 8rpx;
  display: block;
}

.feature-desc {
  font-size: 24rpx;
  color: #999;
}

.contact-list {
  display: flex;
  flex-direction: column;
}

.contact-item {
  display: flex;
  align-items: center;
  padding: 20rpx 0;
}

.contact-icon {
  font-size: 32rpx;
  margin-right: 16rpx;
}

.contact-text {
  font-size: 28rpx;
  color: #666;
}

.protocol-section {
  text-align: center;
  padding: 40rpx 0;
}

.protocol-links {
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 20rpx;
}

.protocol-link {
  font-size: 26rpx;
  color: #1890ff;
}

.protocol-divider {
  margin: 0 20rpx;
  color: #ccc;
}

.copyright {
  font-size: 24rpx;
  color: #999;
}
</style>

