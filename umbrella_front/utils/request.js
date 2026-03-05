// 获取 API 基础地址
// 使用运行时检测来兼容不同平台
const getBaseUrl = () => {
    // #ifdef H5
    return import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1'
        // #endif

    // #ifdef APP-PLUS
    return import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1'
        // #endif

    // #ifdef MP-WEIXIN
    // 微信小程序环境 - 优先使用环境变量，用于真机调试
    return import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1'
        // #endif

    // #ifdef MP-ALIPAY
    return import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1'
        // #endif

    // 默认值
    return import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1'
}

const BASE_URL = getBaseUrl()

// 注意：由于 uni-app 编译条件的存在，这里实际上会被处理为一行常量
// 这里的逻辑是：优先使用环境变量，如果没有则回退到 localhost
// 实际开发中，建议直接在 .env.development 和 .env.production 文件中配置 VUE_APP_API_BASE_URL

const TOKEN_KEY = 'umbrella_token'
const USER_INFO_KEY = 'umbrella_user_info'

/**
 * 处理未授权（登录过期）情况
 * 清理本地存储并跳转到登录页
 */
const handleUnauthorized = () => {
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
}

/**
 * 处理业务错误（统一错误处理）
 */
const handleBusinessError = (code, msg, reject, isTokenRefresh = false) => {
    // Token 过期或无效
    if (code === 9003 || code === 9004 || code === 9005 || code === 401) {
        // 清理本地存储
        // 提示用户
        if (!isTokenRefresh) {
            handleUnauthorized()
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
        handleUnauthorized()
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
            success: async(res) => {
                // 将 201 也视为成功状态码（创建资源成功）
                if (res.statusCode === 200 || res.statusCode === 201) {
                    const { code, msg, data } = res.data

                    // 业务成功
                    if (code === 200) {
                        resolve(data)
                        return
                    }

                    // 处理业务错误
                    handleBusinessError(code, msg, reject)
                } else {
                    handleHttpError(res.statusCode, reject)
                }
            },
            fail: (err) => {
                // 区分网络超时和网络断开
                if (err.errMsg) {
                    const errMsg = err.errMsg.toLowerCase()
                    if (errMsg.includes('timeout') || errMsg.includes('timed out')) {
                        // 请求超时
                        uni.showToast({ title: '请求超时，请稍后重试', icon: 'none', duration: 2000 })
                    } else if (errMsg.includes('request:fail') || errMsg.includes('network')) {
                        // 网络连接失败
                        uni.showToast({ title: '网络连接失败，请检查网络', icon: 'none', duration: 2000 })
                    } else {
                        uni.showToast({ title: '网络请求失败', icon: 'none', duration: 2000 })
                    }
                } else {
                    uni.showToast({ title: '网络请求失败', icon: 'none', duration: 2000 })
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

export { TOKEN_KEY, USER_INFO_KEY, BASE_URL }

/**
 * 统一文件上传函数
 * @param {string} url - 上传接口路径
 * @param {string} filePath - 文件临时路径
 * @param {string} name - 文件对应的 key
 * @param {Object} formData - 额外的 formData 数据
 * @param {boolean} needAuth - 是否需要登录认证
 * @returns {Promise<string>} 返回图片 URL
 */
export const upload = (url, filePath, name = 'file', formData = {}, needAuth = true) => {
    return new Promise((resolve, reject) => {
        const token = needAuth ? uni.getStorageSync(TOKEN_KEY) : null

        uni.uploadFile({
            url: BASE_URL + url,
            filePath: filePath,
            name: name,
            formData: formData,
            header: {
                'Authorization': token ? `Bearer ${token}` : ''
            },
            success: (res) => {
                if (res.statusCode === 200) {
                    try {
                        const data = JSON.parse(res.data)
                        if (data.code === 200) {
                            // 兼容返回 url 或 avatar 字段
                            resolve(data.data.url || data.data.avatar)
                        } else {
                            uni.showToast({ title: data.msg || '上传失败', icon: 'none' })
                            reject(new Error(data.msg || '上传失败'))
                        }
                    } catch (e) {
                        reject(new Error('解析响应失败'))
                    }
                } else {
                    if (res.statusCode === 401) {
                        handleUnauthorized()
                    } else {
                        uni.showToast({ title: `上传失败，状态码：${res.statusCode}`, icon: 'none' })
                    }
                    reject(new Error(`上传失败，状态码：${res.statusCode}`))
                }
            },
            fail: (err) => {
                if (err.errMsg && err.errMsg.includes('request:fail')) {
                    uni.showToast({ title: '网络连接异常，请检查网络', icon: 'none' })
                } else {
                    uni.showToast({ title: '上传请求失败', icon: 'none' })
                }
                reject(err)
            }
        })
    })
}