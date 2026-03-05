<template>
  <view class="login-container">
    <view class="logo-area">
      <image class="logo" src="/static/logo.png" />
      <text class="title">共享雨伞</text>
      <text class="subtitle">便捷借伞，信用出行</text>
    </view>
    
    <!-- 微信小程序新版授权方式：使用 chooseAvatar 和 input -->
    <view class="user-info-section" v-if="showUserInfoForm">
      <view class="avatar-section">
        <button class="avatar-btn" open-type="chooseAvatar" @chooseavatar="onChooseAvatar">
          <image class="avatar-preview" :src="getAvatarSrc()" />
        </button>
        <text class="avatar-label">头像</text>
      </view>
      
      <view class="nickname-section">
        <text class="nickname-label">昵称</text>
        <input
          class="nickname-input"
          type="nickname"
          placeholder="请输入昵称"
          :value="nickname"
          @input="onNicknameInput"
          @focus="onNicknameFocus"
          @blur="onNicknameBlur"
          :class="{ 'input-focused': isNicknameFocused }"
        />
      </view>
    </view>
    
    <button 
      class="login-btn" 
      @click="handleLogin"
      :loading="loading"
    >
      {{ showUserInfoForm ? '完成登录' : '微信授权登录' }}
    </button>
    
    <text class="agreement">
      登录即代表同意《服务协议》和《隐私政策》
    </text>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { wxLogin, updateUserInfo, uploadAvatar, uploadAvatarBase64, processAvatarUrl } from '@/api/user'
import { TOKEN_KEY, USER_INFO_KEY } from '@/utils/request'
import { showError } from '@/utils/loading'

const loading = ref(false)
const showUserInfoForm = ref(false)
const tempAvatarUrl = ref('')
const nickname = ref('')
const avatar = ref('')
const currentUserId = ref(null)
const isNicknameFocused = ref(false)

// 获取头像显示地址，确保返回有效值
const getAvatarSrc = () => {
  const url = avatar.value || tempAvatarUrl.value
  // 兜底：微信临时文件路径必须原样返回，避免被误拼接成 http(s)://.../wxfile://...
  if (typeof url === 'string' && url.trim().startsWith('wxfile://')) {
    return url.trim()
  }
  return processAvatarUrl(url)
}

// 检查登录状态，如果已登录则跳转到首页
onShow(() => {
  const token = uni.getStorageSync(TOKEN_KEY)
  if (token) {
    uni.switchTab({ url: '/pages/index/index' })
  }
})

// 点击授权登录
const handleLogin = async () => {
  if (loading.value) return

  // 如果需要填写信息
  if (showUserInfoForm.value) {
    await completeUserInfo()
    return
  }

  loading.value = true

  try {
    // 1. 调用微信登录
    const loginRes = await uni.login({ provider: 'weixin' })
    const jsCode = loginRes.code

    // 2. 调用后端登录接口（只传 code，不传 nickname 和 avatar）
    const res = await wxLogin(jsCode)

    // 3. 判断是否需要完善信息
    if (res.needs_info) {
      // 需要填写昵称和头像
      // 先保存 token，以便后续上传头像时使用
      uni.setStorageSync(TOKEN_KEY, res.token)
      currentUserId.value = res.user_id
      showUserInfoForm.value = true
      loading.value = false
      return
    }

    // 4. 有完整信息，直接登录成功
    saveUserInfo(res)
    uni.showToast({ title: '登录成功', icon: 'success' })
    setTimeout(() => {
      uni.reLaunch({ url: '/pages/index/index' })
    }, 1500)

  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

// 完善用户信息（包含头像上传）
const completeUserInfo = async () => {
  if (!nickname.value || nickname.value.trim() === '') {
    uni.showToast({ title: '请输入昵称', icon: 'none' })
    return
  }

  if (!avatar.value && !tempAvatarUrl.value) {
    uni.showToast({ title: '请选择头像', icon: 'none' })
    return
  }

  loading.value = true

  try {
    // 1. 如果 tempAvatarUrl 是微信临时路径，需要先上传到后端
    // 微信临时路径格式: wxfile://tmp/xxx, http://tmp/xxx, http://mmbiz.qpic.cn 等
    let finalAvatarUrl = tempAvatarUrl.value || avatar.value
    const isTempPath = tempAvatarUrl.value && (
        tempAvatarUrl.value.startsWith('wxfile://') ||
        tempAvatarUrl.value.startsWith('http://tmp') ||
        tempAvatarUrl.value.includes('.tmp') ||
        tempAvatarUrl.value.includes('mmbiz.qpic.cn')
    )
    
    if (isTempPath) {
      // 是微信临时路径，需要上传（使用 Base64 方式）
      try {
        uni.showLoading({ title: '头像上传中...', mask: true })
        console.log('上传头像，临时路径:', tempAvatarUrl.value)
        finalAvatarUrl = await uploadAvatarBase64(tempAvatarUrl.value)
        console.log('上传成功，头像URL:', finalAvatarUrl)
        uni.hideLoading()
      } catch (uploadError) {
        console.error('上传头像失败:', uploadError)
        uni.hideLoading()
        uni.showModal({
          title: '头像上传失败',
          content: '是否跳过上传头像直接继续？',
          confirmText: '跳过',
          cancelText: '重试',
          success: (res) => {
            if (res.confirm) {
              // 跳过上传，使用默认头像
              finalAvatarUrl = '/static/default-avatar.png'
              completeLoginWithoutAvatar()
            } else {
              // 用户选择重试，不再处理当前流程
            }
          }
        })
        loading.value = false
        return
      }
    } else {
      // 非临时路径，直接使用
      finalAvatarUrl = tempAvatarUrl.value || avatar.value || '/static/default-avatar.png'
    }

    console.log('准备更新用户信息，userId:', currentUserId.value, 'nickname:', nickname.value, 'avatar:', finalAvatarUrl)

    // 2. 调用更新用户信息接口（不重复登录，使用已有的 user_id）
    // 只有头像上传成功才继续登录
    try {
      await updateUserInfo(currentUserId.value, nickname.value.trim(), finalAvatarUrl)
      console.log('更新用户信息成功')
    } catch (updateError) {
      console.error('更新用户信息失败:', updateError)
      uni.showToast({ title: '保存用户信息失败', icon: 'none' })
      loading.value = false
      return
    }

    // 3. 保存用户信息
    console.log('准备保存用户信息')
    saveUserInfoAfterUpdate(finalAvatarUrl)

    uni.showToast({ title: '登录成功', icon: 'success' })
    setTimeout(() => {
      uni.reLaunch({ url: '/pages/index/index' })
    }, 1500)

  } catch (error) {
    showError(error)
  } finally {
    loading.value = false
  }
}

// 保存用户信息到本地
const saveUserInfo = (res) => {
  uni.setStorageSync(TOKEN_KEY, res.token)
  // 处理头像URL，确保使用正确的路径（处理微信临时路径和服务器URL）
  const savedAvatar = processAvatarUrl(res.avatar) || processAvatarUrl(tempAvatarUrl.value) || '/static/default-avatar.png'
  uni.setStorageSync(USER_INFO_KEY, {
    user_id: res.user_id,
    nickname: res.nickname || nickname.value,
    avatar: savedAvatar,
    credit_score: res.credit_score,
    credit_level: res.credit_level
  })
}

// 更新用户信息成功后保存（用于跳过头像上传的场景）
const saveUserInfoAfterUpdate = (finalAvatarUrl) => {
  const processedAvatar = processAvatarUrl(finalAvatarUrl)
  const storedInfo = uni.getStorageSync(USER_INFO_KEY)
  uni.setStorageSync(USER_INFO_KEY, {
    ...storedInfo,
    nickname: nickname.value,
    avatar: processedAvatar
  })
}

// 跳过头像上传完成登录（用于上传失败时）
const completeLoginWithoutAvatar = async () => {
  try {
    // 使用默认头像完成更新
    await updateUserInfo(currentUserId.value, nickname.value.trim(), '/static/default-avatar.png')
    saveUserInfoAfterUpdate('/static/default-avatar.png')

    uni.showToast({ title: '登录成功', icon: 'success' })
    setTimeout(() => {
      uni.reLaunch({ url: '/pages/index/index' })
    }, 1500)
  } catch (error) {
    showError(error)
    loading.value = false
  }
}

// 头像选择回调
const onChooseAvatar = (e) => {
  const { avatarUrl } = e.detail
  avatar.value = avatarUrl
  tempAvatarUrl.value = avatarUrl
}

// 昵称输入回调
const onNicknameInput = (e) => {
  nickname.value = e.detail.value
}

// 昵称输入框获得焦点
const onNicknameFocus = () => {
  isNicknameFocused.value = true
}

// 昵称输入框失去焦点
const onNicknameBlur = () => {
  isNicknameFocused.value = false
}
</script>

<style scoped>
.login-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 120rpx 60rpx;
  min-height: 100vh;
  background: linear-gradient(180deg, #1890ff 0%, #ffffff 100%);
}

.logo-area {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 80rpx;
}

.logo {
  width: 180rpx;
  height: 180rpx;
  border-radius: 36rpx;
}

.title {
  font-size: 48rpx;
  font-weight: bold;
  color: #333;
  margin-top: 30rpx;
}

.subtitle {
  font-size: 28rpx;
  color: #666;
  margin-top: 16rpx;
}

.user-info-section {
  width: 600rpx;
  background: #fff;
  border-radius: 16rpx;
  padding: 40rpx;
  margin-bottom: 40rpx;
  box-shadow: 0 4rpx 20rpx rgba(0, 0, 0, 0.1);
}

.avatar-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 40rpx;
}

.avatar-btn {
  width: 160rpx;
  height: 160rpx;
  padding: 0;
  background: none;
  border: none;
  line-height: normal;
}

.avatar-btn::after {
  border: none;
}

.avatar-preview {
  width: 160rpx;
  height: 160rpx;
  border-radius: 50%;
}

.avatar-label {
  font-size: 26rpx;
  color: #999;
  margin-top: 16rpx;
}

.nickname-section {
  display: flex;
  flex-direction: column;
}

.nickname-label {
  font-size: 28rpx;
  color: #333;
  margin-bottom: 16rpx;
}

.nickname-input {
  width: 100%;
  height: 88rpx;
  padding: 0 24rpx;
  background: #f5f5f5;
  border-radius: 12rpx;
  font-size: 30rpx;
  color: #333;
  border: 2rpx solid transparent;
  transition: all 0.2s ease;
}

.nickname-input::placeholder {
  color: #999;
}

.nickname-input.input-focused {
  background: #fff;
  border-color: #07c160;
  box-shadow: 0 0 0 4rpx rgba(7, 193, 96, 0.1);
}

.login-btn {
  width: 600rpx;
  height: 96rpx;
  line-height: 96rpx;
  background: #07c160;
  color: #fff;
  border-radius: 48rpx;
  font-size: 34rpx;
  font-weight: 500;
}

.agreement {
  font-size: 24rpx;
  color: #999;
  margin-top: 60rpx;
}
</style>
