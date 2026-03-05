<template>
  <view class="report-container">
    <!-- 关联订单 -->
    <view class="section-card">
      <view class="section-title">关联订单 <text class="required">*</text></view>
      <view class="order-select" @click="openOrderPicker" :class="{ loading: ordersLoading }">
        <view class="order-info" v-if="selectedOrder">
          <text class="order-no">{{ selectedOrder.order_no }}</text>
          <text class="umbrella-code">雨伞：{{ selectedOrder.umbrella_code }}</text>
        </view>
        <view class="order-placeholder" v-else-if="ordersLoading">
          <view class="skeleton-text skeleton-order"></view>
        </view>
        <view class="order-placeholder" v-else>
          <text>请选择要报修的订单</text>
        </view>
        <text class="arrow">›</text>
      </view>
    </view>

    <!-- 损坏类型 -->
    <view class="section-card" :id="'damage-type-section'">
      <view class="section-title">损坏类型 <text class="required">*</text></view>
      <view class="damage-types">
        <view
          v-for="type in damageTypeList"
          :key="type.value"
          class="damage-type-item"
          :class="{ active: form.damage_type === type.value }"
          @click="form.damage_type = type.value"
        >
          <text>{{ type.label }}</text>
        </view>
      </view>
    </view>

    <!-- 损坏描述 -->
    <view class="section-card" :id="'description-section'">
      <view class="section-title">损坏描述 <text class="required">*</text></view>
      <textarea
        ref="descriptionTextarea"
        class="description-input"
        v-model="form.description"
        placeholder="请详细描述损坏情况..."
        :maxlength="REPORT_FORM_LIMITS.MAX_DESCRIPTION_LENGTH"
        :focus="focusDescription"
      />
      <view class="char-count">{{ form.description.length }}/{{ REPORT_FORM_LIMITS.MAX_DESCRIPTION_LENGTH }}</view>
    </view>

    <!-- 上传照片 -->
    <view class="section-card">
      <view class="section-title">现场照片 <text class="required">*</text><text class="tip">（最多{{ REPORT_FORM_LIMITS.MAX_IMAGES }}张）</text></view>
      <view class="image-list">
        <view
          v-for="(img, index) in validImages"
          :key="index"
          class="image-item"
        >
          <image
            :src="img"
            mode="aspectFill"
            @error="handleImageError(img, form.images.indexOf(img))"
          />
          <view class="delete-btn" @click="removeImage(form.images.indexOf(img))">×</view>
        </view>
        <view
          v-if="validImages.length < REPORT_FORM_LIMITS.MAX_IMAGES"
          class="add-image"
          @click="chooseImage"
        >
          <text class="plus">+</text>
          <text class="text">上传照片</text>
        </view>
      </view>
    </view>

    <!-- 提交按钮 -->
    <view class="submit-section">
      <button
        class="submit-btn"
        :disabled="!isFormValid || submitting"
        @click="handleSubmit"
      >
        {{ submitting ? '提交中...' : '提交报修申请' }}
      </button>
      <view class="reward-tip">
        <text>📌 报修审核通过后，将获得 +{{ REPORT_FORM_LIMITS.CREDIT_BONUS }} 信用分奖励</text>
      </view>
    </view>

    <!-- 订单选择器 -->
    <view v-if="showOrderPicker" class="order-picker-overlay" @click.self="closeOrderPicker">
        <view class="order-picker">
            <view class="picker-header">
                <text @click="closeOrderPicker">取消</text>
                <text class="title">选择订单</text>
                <text @click="confirmOrder">确定</text>
            </view>
            <!-- 骨架屏加载状态 -->
            <view v-if="ordersLoading && availableOrders.length === 0" class="picker-list">
                <view v-for="i in 3" :key="i" class="skeleton-item">
                    <view class="skeleton-line skeleton-title"></view>
                    <view class="skeleton-line skeleton-sub"></view>
                </view>
            </view>
            <!-- 空状态 -->
            <scroll-view v-else-if="availableOrders.length === 0" class="picker-list" scroll-y>
                <view class="empty-tip">
                    <text class="empty-icon">📭</text>
                    <text class="empty-text">暂无已归还订单</text>
                    <text class="empty-desc">快去借一把伞来使用吧</text>
                    <view class="empty-btn" @click="goToBorrow">
                        <text>去借伞</text>
                    </view>
                </view>
            </scroll-view>
            <!-- 订单列表 -->
            <scroll-view v-else class="picker-list" scroll-y>
                <view
                    v-for="order in availableOrders"
                    :key="order.order_id"
                    class="picker-item"
                    :class="{ active: tempSelectedOrder?.order_id === order.order_id }"
                    @click="selectOrder(order)"
                >
                    <view class="item-content">
                        <text class="order-no">{{ order.order_no }}</text>
                        <text class="umbrella-code">雨伞：{{ order.umbrella_code }}</text>
                        <text class="end-time">归还时间：{{ formatOrderTime(order.ended_at) }}</text>
                    </view>
                    <text class="check-icon" v-if="tempSelectedOrder?.order_id === order.order_id">✓</text>
                </view>
            </scroll-view>
        </view>
    </view>
  </view>
</template>

<script setup>
import { ref, computed } from 'vue'
import { onShow, onLoad } from '@dcloudio/uni-app'
import { getAvailableOrders, uploadReportImage, submitReport } from '@/api/report'
import { showLoading, hideLoading, showError, parseError } from '@/utils/loading'
import { formatTime } from '@/utils/format'
import { DAMAGE_TYPE_LIST, REPORT_FORM_LIMITS } from '@/utils/constants'

const damageTypeList = DAMAGE_TYPE_LIST

// 统一错误处理函数
const handleError = (error) => {
    const parsed = parseError(error)

    // 401 未登录，跳转登录页
    if (parsed.type === 'unauthorized') {
        uni.showModal({
            title: '提示',
            content: '登录已过期，请重新登录',
            confirmText: '去登录',
            success: (res) => {
                if (res.confirm) {
                    uni.redirectTo({ url: '/pages/login/login' })
                }
            }
        })
        return
    }

    // 其他错误，显示提示
    showError(parsed, { parsed: true })
}

const showOrderPicker = ref(false)
const ordersLoading = ref(false)  // 订单加载状态
const ordersLoaded = ref(false)   // 订单是否已加载过
const availableOrders = ref([])
const selectedOrder = ref(null)
const tempSelectedOrder = ref(null)
const submitting = ref(false)
const isClicking = ref(false)     // 点击状态
const focusDescription = ref(false)  // 描述框聚焦状态
const descriptionTextarea = ref(null)

// 显示/隐藏订单选择器
const showPicker = () => {
    showOrderPicker.value = true
}
const hidePicker = () => {
    showOrderPicker.value = false
}

// 表单数据
const form = ref({
    order_id: null,
    umbrella_code: '',
    damage_type: '',
    description: '',
    images: []
})

// 过滤出有效的图片数组（确保 src 是非空字符串）
const validImages = computed(() => {
    return form.value.images.filter(img => {
        if (!img || typeof img !== 'string') return false
        const trimmed = img.trim()
        return trimmed.length > 0
    })
})

const ORDERS_CACHE_KEY = 'report_available_orders'
const ORDERS_CACHE_TIME_KEY = 'report_available_orders_time'
const ORDERS_CACHE_DURATION = 5 * 60 * 1000 // 缓存5分钟

// 加载可用订单列表（定义在前，被 ensureOrdersLoaded 调用）
const loadAvailableOrders = async (force = false) => {
    if (ordersLoading.value) return

    // 尝试从缓存读取
    if (!force) {
        const cachedData = uni.getStorageSync(ORDERS_CACHE_KEY)
        const cachedTime = uni.getStorageSync(ORDERS_CACHE_TIME_KEY)
        const now = Date.now()

        // 如果有缓存且未过期（5分钟内），直接使用缓存
        if (cachedData && cachedTime && (now - cachedTime < ORDERS_CACHE_DURATION)) {
            availableOrders.value = cachedData
            ordersLoaded.value = true
            return
        }
    }

    ordersLoading.value = true
    showLoading('加载中...')
    try {
        const res = await getAvailableOrders()
        const orders = res || []
        availableOrders.value = orders
        ordersLoaded.value = true

        // 存入缓存
        uni.setStorageSync(ORDERS_CACHE_KEY, orders)
        uni.setStorageSync(ORDERS_CACHE_TIME_KEY, Date.now())
    } catch (error) {
        handleError(error)
    } finally {
        hideLoading()
        ordersLoading.value = false
    }
}

// 提取通用检查逻辑：确保订单已加载
const ensureOrdersLoaded = async (force = false) => {
    // 如果有缓存数据且未强制刷新，则无需等待加载
    if (availableOrders.value.length > 0 && !force) return

    // 如果正在加载中，也无需重复触发
    if (ordersLoading.value) return

    await loadAvailableOrders(force)
}

// 格式化时间，兼容带秒和不带秒的格式
const formatOrderTime = (time) => {
    if (!time) return ''
    const formatStr = time.includes(':') && time.split(':').length === 2
        ? 'YYYY-MM-DD HH:mm'
        : 'YYYY-MM-DD HH:mm:ss'
    return formatTime(time, formatStr)
}

const isFormValid = computed(() => {
    return selectedOrder.value
        && form.value.damage_type
        && form.value.description?.trim()
        && validImages.value.length > 0
})

// 选择图片 - 使用统一的 Loading 状态管理
const chooseImage = () => {
    const remainingCount = REPORT_FORM_LIMITS.MAX_IMAGES - validImages.value.length
    if (remainingCount <= 0) {
        showError(`最多只能上传${REPORT_FORM_LIMITS.MAX_IMAGES}张照片`)
        return
    }

    uni.chooseImage({
        count: remainingCount,
        success: async (res) => {
            // 保存原有图片，用于失败时回滚
            const previousImages = [...form.value.images]
            const newImages = [...form.value.images]
            // 保存临时路径用于显示缩略图
            const tempPaths = [...res.tempFilePaths]

            try {
                showLoading('上传中...')
                for (let i = 0; i < res.tempFilePaths.length; i++) {
                    const tempFilePath = res.tempFilePaths[i]
                    // 先显示本地临时缩略图
                    newImages.push(tempFilePath)
                    // 同时更新表单（用于显示本地预览）
                    form.value.images = [...newImages]

                    try {
                        // 上传图片到服务器
                        const url = await uploadReportImage(tempFilePath)
                        // 上传成功后，用服务器返回的 URL 替换临时路径
                        const idx = newImages.indexOf(tempFilePath)
                        if (idx !== -1) {
                            newImages[idx] = url
                        }
                    } catch (uploadError) {
                        // 上传失败时移除该图片
                        const idx = newImages.indexOf(tempFilePath)
                        if (idx !== -1) {
                            newImages.splice(idx, 1)
                        }
                        throw uploadError
                    }
                }
                // 全部上传成功后再更新
                form.value.images = newImages
            } catch (error) {
                // 失败时回滚到原有图片
                form.value.images = previousImages
                showError(`图片上传失败：${error.message || error.msg || '请重试'}`)
            } finally {
                hideLoading()
            }
        }
    })
}

// 删除图片
const removeImage = (index) => {
    uni.showModal({
        title: '确认删除',
        content: '是否删除该图片？',
        success: (res) => {
            if (res.confirm) {
                form.value.images.splice(index, 1)
            }
        }
    })
}

// 图片加载失败处理 - 使用 Toast 提示而非弹窗，提升用户体验
const handleImageError = (img, index) => {
    // 直接显示提示并提供删除选项，避免频繁弹窗
    uni.showActionSheet({
        itemList: ['删除该图片', '重新选择'],
        success: (res) => {
            if (res.tapIndex === 0) {
                // 删除图片
                form.value.images.splice(index, 1)
            } else if (res.tapIndex === 1) {
                // 移除当前图片并重新选择
                form.value.images.splice(index, 1)
                chooseImage()
            }
        },
        fail: () => {
            // 用户取消，不做任何处理
        }
    })
}

// 关闭订单选择器
const closeOrderPicker = () => {
    hidePicker()
    tempSelectedOrder.value = selectedOrder.value
}

// 去借伞
const goToBorrow = () => {
    closeOrderPicker()
    uni.switchTab({ url: '/pages/index/index' })
}

// 打开订单选择器 - 添加点击反馈和强制刷新
const openOrderPicker = async () => {
    // 防止重复点击
    if (isClicking.value) return
    isClicking.value = true

    // 强制刷新订单列表，确保获取最新数据（用户可能刚还完伞）
    await loadAvailableOrders(true)
    showPicker()

    // 延迟重置点击状态（Loading 由 loadAvailableOrders 内部控制）
    setTimeout(() => {
        isClicking.value = false
    }, 500)
}

// 选择订单（点击直接选中并关闭）
const selectOrder = (order) => {
    tempSelectedOrder.value = order
    selectedOrder.value = order
    form.value.order_id = order.order_id
    form.value.umbrella_code = order.umbrella_code
    hidePicker()
}

// 确认选择订单（保留兼容）
const confirmOrder = () => {
    if (tempSelectedOrder.value) {
        selectedOrder.value = tempSelectedOrder.value
        form.value.order_id = tempSelectedOrder.value.order_id
        form.value.umbrella_code = tempSelectedOrder.value.umbrella_code
    }
    hidePicker()
}

// 提交报修 - 统一 Loading 状态管理
const handleSubmit = async () => {
    if (!isFormValid.value) {
        // 按优先级验证并提示
        if (!selectedOrder.value) {
            uni.vibrateShort({ type: 'medium' })
            uni.showToast({ title: '请选择关联订单', icon: 'none' })
        } else if (!form.value.damage_type) {
            uni.vibrateShort({ type: 'medium' })
            uni.showToast({ title: '请选择损坏类型', icon: 'none' })
        } else if (!form.value.description?.trim()) {
            uni.vibrateShort({ type: 'medium' })
            focusDescription.value = true
            uni.showToast({ title: '请填写损坏描述', icon: 'none' })
        } else if (validImages.value.length === 0) {
            uni.vibrateShort({ type: 'medium' })
            uni.showToast({ title: '请上传现场照片', icon: 'none' })
        }
        return
    }

    submitting.value = true
    try {
        await submitReport(form.value)
        
        // 提交成功提示
        uni.showToast({
            title: '提交成功',
            icon: 'success',
            duration: 1500
        })
        
        // 延迟跳转，让用户看到成功提示
        setTimeout(() => {
            uni.switchTab({ url: '/pages/profile/index' })
        }, 1500)
    } catch (error) {
        handleError(error)
    } finally {
        submitting.value = false
    }
}

// 重置表单
const resetForm = () => {
    selectedOrder.value = null
    tempSelectedOrder.value = null
    form.value = {
        order_id: null,
        umbrella_code: '',
        damage_type: '',
        description: '',
        images: []
    }
}

onShow(() => {
    // 进入页面时，强制刷新数据（确保获取最新订单）
    // 因为用户可能刚还完伞，需要立即看到新订单
    loadAvailableOrders(true)
})

onLoad((options) => {
    // 支持从外部页面传入预填的订单信息
    if (options.orderId && options.umbrellaCode) {
        selectedOrder.value = {
            order_id: options.orderId,
            umbrella_code: options.umbrellaCode,
            order_no: options.orderNo || ''
        }
        form.value.order_id = options.orderId
        form.value.umbrella_code = options.umbrellaCode
    }
})
</script>

<style scoped>
/* 使用项目常量颜色值 */
.submit-btn {
    width: 100%;
    height: 96rpx;
    line-height: 96rpx;
    background: #07c160;
    color: #fff;
    border-radius: 48rpx;
    font-size: 34rpx;
}

.submit-btn[disabled] {
    background: #ccc;
}

.reward-tip {
    text-align: center;
    margin-top: 20rpx;
    font-size: 24rpx;
    color: #07c160;
}

.check-icon {
    color: #07c160;
    font-size: 36rpx;
}

.report-container {
    min-height: 100vh;
    background: #f5f5f5;
    padding: 20rpx;
    padding-bottom: 200rpx;
    /* 确保内容不会被其他层级遮挡 */
    position: relative;
    z-index: 1;
}

.section-card {
    background: #fff;
    border-radius: 16rpx;
    padding: 30rpx;
    margin-bottom: 20rpx;
}

.section-title {
    font-size: 30rpx;
    font-weight: 500;
    color: #333;
    margin-bottom: 20rpx;
}

.required {
    color: #ff4d4f;
}

.tip {
    font-size: 24rpx;
    color: #999;
    margin-left: 10rpx;
}

.order-select {
    display: flex;
    align-items: center;
    padding: 20rpx;
    background: #f8f8f8;
    border-radius: 12rpx;
    transition: background 0.2s;
}

.order-select.loading {
    opacity: 0.7;
}

.order-info {
    flex: 1;
    display: flex;
    flex-direction: column;
}

.order-no {
    font-size: 28rpx;
    color: #333;
    font-weight: 500;
}

.umbrella-code {
    font-size: 24rpx;
    color: #666;
    margin-top: 8rpx;
}

.order-placeholder {
    flex: 1;
    color: #999;
}

/* 骨架屏样式 */
.skeleton-text {
    background: #e8e8e8;
    border-radius: 8rpx;
    animation: skeleton-pulse 1.5s ease-in-out infinite;
}

.skeleton-order {
    width: 60%;
    height: 32rpx;
    margin-bottom: 8rpx;
}

@keyframes skeleton-pulse {
    0%, 100% {
        opacity: 1;
    }
    50% {
        opacity: 0.5;
    }
}

.skeleton-item {
    padding: 24rpx;
    background: #f8f8f8;
    border-radius: 12rpx;
    margin-bottom: 16rpx;
}

.skeleton-line {
    background: #e8e8e8;
    border-radius: 8rpx;
    animation: skeleton-pulse 1.5s ease-in-out infinite;
}

.skeleton-title {
    width: 50%;
    height: 32rpx;
    margin-bottom: 12rpx;
}

.skeleton-sub {
    width: 70%;
    height: 24rpx;
}

.arrow {
    font-size: 32rpx;
    color: #ccc;
}

.damage-types {
    display: flex;
    flex-wrap: wrap;
    gap: 20rpx;
}

.damage-type-item {
    padding: 20rpx 30rpx;
    background: #f5f5f5;
    border-radius: 12rpx;
    border: 2rpx solid transparent;
}

.damage-type-item.active {
    background: #e6f7ff;
    border-color: #1890ff;
    color: #1890ff;
}

.description-input {
    width: 100%;
    height: 200rpx;
    padding: 20rpx;
    background: #f8f8f8;
    border-radius: 12rpx;
    font-size: 28rpx;
}

.char-count {
    text-align: right;
    font-size: 24rpx;
    color: #999;
    margin-top: 10rpx;
}

.image-list {
    display: flex;
    flex-wrap: wrap;
    gap: 20rpx;
}

.image-item {
    width: 200rpx;
    height: 200rpx;
    position: relative;
    border-radius: 12rpx;
    overflow: hidden;
}

.image-item image {
    width: 100%;
    height: 100%;
}

.delete-btn {
    position: absolute;
    top: 10rpx;
    right: 10rpx;
    width: 40rpx;
    height: 40rpx;
    background: rgba(0, 0, 0, 0.5);
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #fff;
    font-size: 28rpx;
}

.add-image {
    width: 200rpx;
    height: 200rpx;
    background: #f5f5f5;
    border-radius: 12rpx;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
}

.plus {
    font-size: 60rpx;
    color: #999;
}

.text {
    font-size: 24rpx;
    color: #999;
    margin-top: 10rpx;
}

.submit-section {
    position: fixed;
    bottom: 0;
    left: 0;
    right: 0;
    padding: 30rpx;
    background: #fff;
    box-shadow: 0 -4rpx 20rpx rgba(0, 0, 0, 0.1);
}

/* 表单验证提示条 */
.validation-tip {
    background: #fff2f0;
    border: 1rpx solid #ffccc7;
    border-radius: 12rpx;
    padding: 20rpx 24rpx;
    margin-bottom: 20rpx;
    display: flex;
    align-items: center;
}

.validation-tip text {
    color: #ff4d4f;
    font-size: 26rpx;
}

.validation-tip::before {
    content: '⚠️';
    margin-right: 12rpx;
    font-size: 28rpx;
}

/* 订单选择器样式 - 自定义实现 */
.order-picker-overlay {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.5);
    z-index: 100;
    display: flex;
    align-items: flex-end;
    justify-content: center;
}

.order-picker {
    background: #fff;
    border-radius: 24rpx 24rpx 0 0;
    width: 100%;
    max-height: 60vh;
    overflow: hidden;
    display: flex;
    flex-direction: column;
}

.picker-header {
    display: flex;
    justify-content: space-between;
    padding: 30rpx;
    border-bottom: 1rpx solid #eee;
}

.picker-header text {
    font-size: 30rpx;
}

.picker-header .title {
    font-weight: 500;
}

.picker-list {
    max-height: 50vh;
    padding: 20rpx;
}

.empty-tip {
    text-align: center;
    padding: 40rpx;
    color: #999;
}

.empty-tip .empty-icon {
    font-size: 80rpx;
    display: block;
    margin-bottom: 20rpx;
}

.empty-tip .empty-text {
    font-size: 30rpx;
    color: #666;
    display: block;
    margin-bottom: 12rpx;
}

.empty-tip .empty-desc {
    font-size: 26rpx;
    color: #999;
    display: block;
    margin-bottom: 30rpx;
}

.empty-btn {
    display: inline-block;
    background: #07c160;
    color: #fff;
    padding: 20rpx 60rpx;
    border-radius: 48rpx;
    font-size: 28rpx;
}

.picker-item {
    display: flex;
    align-items: center;
    padding: 24rpx;
    border-radius: 12rpx;
    margin-bottom: 16rpx;
    background: #f8f8f8;
}

.picker-item.active {
    background: #e6f7ff;
}

.item-content {
    flex: 1;
    display: flex;
    flex-direction: column;
}

.check-icon {
    color: #07c160;
    font-size: 36rpx;
}
</style>
