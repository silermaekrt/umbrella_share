/**
 * 网络状态监听工具
 * 提供断网检测和离线提示功能
 */

let isListening = false
let lastToastTime = 0
const TOAST_DEBOUNCE_MS = 500 // 防抖时间：500ms

/**
 * 检查是否应该显示 Toast（防抖）
 */
const shouldShowToast = () => {
  const now = Date.now()
  if (now - lastToastTime >= TOAST_DEBOUNCE_MS) {
    lastToastTime = now
    return true
  }
  return false
}

/**
 * 初始化网络状态监听
 * 断网时显示离线提示
 */
export const initNetworkListener = () => {
  if (isListening) return
  isListening = true

  // 监听网络状态变化
  uni.onNetworkStatusChange((res) => {
    console.log('网络状态变化:', res.isConnected, res.networkType)

    // 防抖处理，避免频繁提示
    if (!shouldShowToast()) return

    if (!res.isConnected) {
      // 断网显示提示
      uni.showToast({
        title: '网络连接已断开，请检查网络',
        icon: 'none',
        duration: 3000
      })
    } else {
      // 恢复网络提示（可选，仅在用户主动操作后首次恢复时显示）
      uni.showToast({
        title: '网络已恢复',
        icon: 'success',
        duration: 1500
      })
    }
  })
}

/**
 * 检查网络状态
 * @returns {Promise<boolean>} 是否有网络连接
 */
export const checkNetwork = () => {
  return new Promise((resolve) => {
    uni.getNetworkType({
      success: (res) => {
        resolve(res.networkType !== 'none')
      },
      fail: () => {
        resolve(false)
      }
    })
  })
}

/**
 * 显示离线提示
 */
export const showOfflineTip = () => {
  uni.showToast({
    title: '网络连接失败，请检查网络',
    icon: 'none',
    duration: 2000
  })
}

