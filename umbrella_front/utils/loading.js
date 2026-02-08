/**
 * 统一的 Loading 工具函数
 * 提供一致的 loading 展示体验
 */

/**
 * 显示加载提示
 * @param {string} title - 加载提示文字，默认 '加载中...'
 * @param {boolean} mask - 是否显示遮罩层，默认 true
 */
export const showLoading = (title = '加载中...', mask = true) => {
  uni.showLoading({
    title,
    mask
  })
}

/**
 * 隐藏加载提示
 */
export const hideLoading = () => {
  uni.hideLoading()
}

/**
 * 显示成功提示并隐藏 loading
 * @param {string} title - 成功提示文字
 */
export const showSuccess = (title = '操作成功') => {
  uni.showToast({
    title,
    icon: 'success'
  })
}

/**
 * 显示错误提示并隐藏 loading
 * @param {string|object} error - 错误信息或错误对象
 */
export const showError = (error) => {
  const message = typeof error === 'string' 
    ? error 
    : (error.msg || error.message || '操作失败')
  
  uni.showToast({
    title: message,
    icon: 'none'
  })
}

/**
 * 显示确认弹窗
 * @param {object} options - 配置选项
 * @returns {Promise<boolean>} 用户选择结果
 */
export const showConfirm = (options) => {
  return new Promise((resolve) => {
    uni.showModal({
      title: options.title || '提示',
      content: options.content || '',
      confirmText: options.confirmText || '确定',
      cancelText: options.cancelText || '取消',
      success: (res) => {
        resolve(res.confirm)
      }
    })
  })
}

/**
 * 统一的异步操作包装函数
 * 自动处理 loading、错误提示
 * @param {object} options - 配置选项
 * @returns {Promise<any>} 操作结果
 */
export const asyncOperation = async (options) => {
  const {
    title = '加载中...',
    showLoading: showLoadingFlag = true,
    successMessage,
    onSuccess,
    onError
  } = options

  try {
    if (showLoadingFlag) {
      showLoading(title)
    }
    
    const result = await options.fn()
    
    if (showLoadingFlag) {
      hideLoading()
    }
    
    if (successMessage) {
      showSuccess(successMessage)
    }
    
    if (onSuccess) {
      onSuccess(result)
    }
    
    return result
  } catch (error) {
    if (showLoadingFlag) {
      hideLoading()
    }
    
    showError(error)
    
    if (onError) {
      onError(error)
    }
    
    throw error
  }
}

