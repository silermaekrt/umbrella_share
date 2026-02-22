import { TOKEN_KEY, USER_INFO_KEY } from './request'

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
