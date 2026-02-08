// TODO: 请将此处改为你的后端服务地址
// 开发环境示例：
// const BASE_URL = 'http://localhost:8000/api/v1'
    // 局域网访问示例（手机调试时使用）：
const BASE_URL = 'http://192.168.0.105:8000/api/v1'

const TOKEN_KEY = 'umbrella_token'
const USER_INFO_KEY = 'umbrella_user_info'

// Token 刷新状态锁
let isRefreshing = false
let refreshSubscribers = [] // 等待刷新的请求回调

/**
 * 添加等待刷新的请求
 */
const addRefreshSubscriber = (callback) => {
  refreshSubscribers.push(callback)
}

/**
 * 执行所有等待刷新的请求
 */
const executeRefreshSubscribers = (newToken) => {
  refreshSubscribers.forEach(callback => callback(newToken))
  refreshSubscribers = []
}

/**
 * Token 刷新处理
 * @returns {Promise<string|null>} 新的 token 或 null
 */
const refreshToken = async () => {
  // 注意：这里需要后端提供 refresh_token 接口
  // 如果后端不支持 refresh_token，则返回 null 并引导用户重新登录
  try {
    const result = await uni.request({
      url: BASE_URL + '/user/refresh_token',
      method: 'POST',
      header: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${uni.getStorageSync(TOKEN_KEY)}`
      }
    })

    if (result.statusCode === 200 && result.data.code === 200) {
      const newToken = result.data.data.token
      uni.setStorageSync(TOKEN_KEY, newToken)
      return newToken
    }
  } catch (error) {
    console.error('Token 刷新失败:', error)
  }
  return null
}

/**
 * 处理业务错误（统一错误处理）
 */
const handleBusinessError = (code, msg, reject, isTokenRefresh = false) => {
  // Token 过期或无效
  if (code === 9003 || code === 9004 || code === 9005 || code === 401) {
    // 清理本地存储
    uni.removeStorageSync(TOKEN_KEY)
    uni.removeStorageSync(USER_INFO_KEY)

    // 提示用户
    if (!isTokenRefresh) {
      uni.showModal({
        title: '登录已过期',
        content: '您的登录状态已过期，请重新登录',
        showCancel: false,
        confirmText: '重新登录',
        success: () => {
          uni.reLaunch({ url: '/pages/login/login' })
        }
      })
    }
    reject({ code, msg, isTokenExpired: true })
    return
  }

  // 参数错误
  if (code === 9001) {
    uni.showToast({ title: msg || '参数错误', icon: 'none' })
  }
  // 数据库错误
  else if (code === 9002) {
    uni.showToast({ title: msg || '服务器错误', icon: 'none' })
  }
  // 其他业务错误
  else {
    uni.showToast({ title: msg || '操作失败', icon: 'none' })
  }

  reject({ code, msg })
}

/**
 * 处理 HTTP 状态码错误
 */
const handleHttpError = (status, reject) => {
  const msg = {
    401: '登录已过期，请重新登录',
    403: '无权限访问',
    404: '资源不存在',
    500: '服务器错误',
    502: '网关错误',
    503: '服务不可用'
  }

  // 401 需要清理登录状态
  if (status === 401) {
    uni.removeStorageSync(TOKEN_KEY)
    uni.removeStorageSync(USER_INFO_KEY)

    uni.showModal({
      title: '登录已过期',
      content: '您的登录状态已过期，请重新登录',
      showCancel: false,
      confirmText: '重新登录',
      success: () => {
        uni.reLaunch({ url: '/pages/login/login' })
      }
    })
  } else {
    uni.showToast({ title: msg[status] || '请求失败', icon: 'none' })
  }

  reject({ code: status })
}

/**
 * 统一请求函数
 * @param {Object} config - 请求配置
 * @param {boolean} needAuth - 是否需要登录认证
 */
const request = (config, needAuth = true) => {
  return new Promise((resolve, reject) => {
    // 获取当前 token
    const token = needAuth ? uni.getStorageSync(TOKEN_KEY) : null

    uni.request({
      url: BASE_URL + config.url,
      method: config.method || 'GET',
      data: config.data,
      header: {
        'Content-Type': 'application/json',
        ...(needAuth && token ? { 'Authorization': `Bearer ${token}` } : {})
      },
      success: async (res) => {
        if (res.statusCode === 200) {
          const { code, msg, data } = res.data

          // 业务成功
          if (code === 200) {
            resolve(data)
            return
          }

          // 处理 Token 过期 - 尝试自动刷新
          if ((code === 9003 || code === 9004 || code === 9005 || code === 401) && needAuth) {
            // 如果正在刷新 token，加入等待队列
            if (isRefreshing) {
              addRefreshSubscriber((newToken) => {
                // 重新执行请求
                uni.request({
                  url: BASE_URL + config.url,
                  method: config.method || 'GET',
                  data: config.data,
                  header: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${newToken}`
                  },
                  success: (res2) => {
                    if (res2.statusCode === 200) {
                      const result = res2.data
                      if (result.code === 200) {
                        resolve(result.data)
                      } else {
                        handleBusinessError(result.code, result.msg, reject, true)
                      }
                    } else {
                      handleHttpError(res2.statusCode, reject)
                    }
                  },
                  fail: reject
                })
              })
              return
            }

            // 开始刷新 token
            isRefreshing = true
            try {
              const newToken = await refreshToken()
              isRefreshing = false

              if (newToken) {
                // 刷新成功，执行等待队列中的请求
                executeRefreshSubscribers(newToken)
                // 重新执行当前请求
                uni.request({
                  url: BASE_URL + config.url,
                  method: config.method || 'GET',
                  data: config.data,
                  header: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${newToken}`
                  },
                  success: (res2) => {
                    if (res2.statusCode === 200) {
                      const result = res2.data
                      if (result.code === 200) {
                        resolve(result.data)
                      } else {
                        handleBusinessError(result.code, result.msg, reject, true)
                      }
                    } else {
                      handleHttpError(res2.statusCode, reject)
                    }
                  },
                  fail: reject
                })
                return
              }
            } catch (e) {
              isRefreshing = false
            }
          }

          // 刷新失败或不需刷新，走正常错误处理
          handleBusinessError(code, msg, reject)
        } else {
          handleHttpError(res.statusCode, reject)
        }
      },
      fail: (err) => {
        // 检查是否是网络错误
        if (err.errMsg && (err.errMsg.includes('request:fail') || err.errMsg.includes('request:timeout'))) {
          uni.showToast({ title: '网络连接失败，请检查网络', icon: 'none', duration: 2000 })
        } else {
          uni.showToast({ title: '网络请求失败', icon: 'none' })
        }
        reject(err)
      }
    })
  })
}

export const get = (url, params) => {
  return request({ url, method: 'GET', data: params })
}

export const post = (url, data) => {
  return request({ url, method: 'POST', data })
}

export { TOKEN_KEY, USER_INFO_KEY }
