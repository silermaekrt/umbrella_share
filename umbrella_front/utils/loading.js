/**
 * 统一的 Loading 工具函数
 * 提供一致的 loading 展示体验
 */

// ============================================================================
// 错误消息映射 - 将技术错误转换为用户友好的消息
// ============================================================================
const ERROR_MESSAGES = {
    // 网络错误
    NETWORK_ERROR: '网络连接异常，请检查网络设置',
    TIMEOUT: '请求超时，请稍后重试',
    NETWORK_OFFLINE: '您已断开网络连接',

    // 认证错误
    UNAUTHORIZED: '登录已过期，请重新登录',
    FORBIDDEN: '您没有权限执行此操作',

    // 服务器错误
    SERVER_ERROR: '服务器异常，请稍后重试',
    BAD_REQUEST: '请求参数有误，请检查输入',
    NOT_FOUND: '请求的资源不存在',

    // 业务错误
    ORDER_NOT_FOUND: '订单不存在或已被处理',
    UMBRELLA_NOT_FOUND: '雨伞信息不存在',
    USER_NOT_FOUND: '用户不存在',
    CREDIT_FROZEN: '您的信用分已被冻结，无法操作',
    BORROW_CREDIT_LOW: '信用分不足60分，无法借伞',

    // 通用错误
    UNKNOWN_ERROR: '操作失败，请稍后重试',
    PERMISSION_DENIED: '没有权限执行此操作'
}

// ============================================================================
// 错误类型检测
// ============================================================================

/**
 * 检测错误类型并返回友好的错误消息
 * @param {string|object} error - 错误信息或错误对象
 * @returns {object} { message: string, type: string }
 */
export const parseError = (error) => {
    // 字符串错误直接返回
    if (typeof error === 'string') {
        return { message: error, type: 'unknown' }
    }

    const { msg, message, code, statusCode, errMsg } = error

    // 优先使用 msg（后端返回的业务错误）
    if (msg) {
        // 检查是否为已知业务错误
        for (const [key, value] of Object.entries(ERROR_MESSAGES)) {
            if (msg.includes(key) || msg.includes(value)) {
                return { message: value, type: key.toLowerCase() }
            }
        }
        return { message: msg, type: 'business' }
    }

    // 检查 message
    if (message) {
        const lowerMsg = message.toLowerCase()
        if (lowerMsg.includes('network') || lowerMsg.includes('net::err')) {
            return { message: ERROR_MESSAGES.NETWORK_ERROR, type: 'network' }
        }
        if (lowerMsg.includes('timeout') || lowerMsg.includes('timed out')) {
            return { message: ERROR_MESSAGES.TIMEOUT, type: 'timeout' }
        }
        return { message: message, type: 'unknown' }
    }

    // 检查 HTTP 状态码
    if (statusCode) {
        switch (statusCode) {
            case 400:
                return { message: ERROR_MESSAGES.BAD_REQUEST, type: 'bad_request' }
            case 401:
                return { message: ERROR_MESSAGES.UNAUTHORIZED, type: 'unauthorized' }
            case 403:
                return { message: ERROR_MESSAGES.FORBIDDEN, type: 'forbidden' }
            case 404:
                return { message: ERROR_MESSAGES.NOT_FOUND, type: 'not_found' }
            case 500:
                return { message: ERROR_MESSAGES.SERVER_ERROR, type: 'server_error' }
            default:
                return { message: ERROR_MESSAGES.SERVER_ERROR, type: 'server_error' }
        }
    }

    // 检查错误码（后端定义的 ERROR_CODE）
    if (code) {
        const errorCodeMessages = {
            9003: ERROR_MESSAGES.UNAUTHORIZED,
            1002: ERROR_MESSAGES.USER_NOT_FOUND,
            1003: ERROR_MESSAGES.CREDIT_FROZEN,
            2001: ERROR_MESSAGES.BORROW_CREDIT_LOW,
            3002: ERROR_MESSAGES.ORDER_NOT_FOUND,
            3005: ERROR_MESSAGES.ORDER_NOT_FOUND,
            4001: ERROR_MESSAGES.UMBRELLA_NOT_FOUND,
            9004: ERROR_MESSAGES.FORBIDDEN,
            9005: ERROR_MESSAGES.FORBIDDEN
        }
        if (errorCodeMessages[code]) {
            return { message: errorCodeMessages[code], type: 'business' }
        }
    }

    // 检查微信错误信息
    if (errMsg) {
        const lowerErrMsg = errMsg.toLowerCase()
        if (lowerErrMsg.includes('request:fail')) {
            return { message: ERROR_MESSAGES.NETWORK_ERROR, type: 'network' }
        }
        if (lowerErrMsg.includes('timeout')) {
            return { message: ERROR_MESSAGES.TIMEOUT, type: 'timeout' }
        }
    }

    return { message: ERROR_MESSAGES.UNKNOWN_ERROR, type: 'unknown' }
}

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
 * @param {object} options - 可选配置
 */
export const showError = (error, options = {}) => {
  const { parsed = false } = options

  let parsedError
  if (parsed) {
    parsedError = error
  } else {
    parsedError = parseError(error)
  }

  uni.showToast({
    title: parsedError.message || ERROR_MESSAGES.UNKNOWN_ERROR,
    icon: 'none',
    duration: 2000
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

