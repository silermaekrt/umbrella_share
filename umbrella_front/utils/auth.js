import { TOKEN_KEY, USER_INFO_KEY } from './request'

/**
 * 微信登录函数
 * 实际登录逻辑已迁移到 api/user.js 中的 wxLogin
 * 此文件保留向后兼容的接口
 */

export const login = (jsCode, nickname, avatar) => {
    // 已废弃，请使用 api/user.js 中的 wxLogin
    console.warn('auth.login 已废弃，请使用 api/user.js 中的 wxLogin')
    return Promise.reject(new Error('此方法已废弃'))
}

/**
 * 统一登出处理
 * 清理所有用户相关数据并跳转到登录页
 */
export const logout = (showConfirm = true) => {
    const handleLogout = () => {
        // 清理本地存储
        uni.removeStorageSync(TOKEN_KEY)
        uni.removeStorageSync(USER_INFO_KEY)

        // 跳转到登录页
        uni.reLaunch({ url: '/pages/login/login' })
    }

    if (showConfirm) {
        uni.showModal({
            title: '提示',
            content: '确定要退出登录吗？',
            success: (res) => {
                if (res.confirm) {
                    handleLogout()
                }
            }
        })
    } else {
        handleLogout()
    }
}

/**
 * 获取本地存储的 Token
 */
export const getToken = () => {
    return uni.getStorageSync(TOKEN_KEY)
}

/**
 * 检查是否已登录
 */
export const isLoggedIn = () => {
    const token = uni.getStorageSync(TOKEN_KEY)
    return !!(token && token.length > 0)
}

/**
 * 获取本地存储的用户信息
 */
export const getUserInfo = () => {
    return uni.getStorageSync(USER_INFO_KEY)
}

/**
 * 检查 Token 是否过期
 * @returns {boolean} Token 是否有效
 */
export const isTokenValid = () => {
    const token = uni.getStorageSync(TOKEN_KEY)
    if (!token || token.length === 0) {
        return false
    }
    // 可以在这里添加 Token 过期时间验证逻辑
    // 例如检查存储的 token 创建时间
    return true
}