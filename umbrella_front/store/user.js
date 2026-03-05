// store/user.js
import { defineStore } from 'pinia'
import { TOKEN_KEY, USER_INFO_KEY } from '@/utils/request'

export const useUserStore = defineStore('user', {
  state: () => ({
    token: uni.getStorageSync(TOKEN_KEY) || null,
    userInfo: uni.getStorageSync(USER_INFO_KEY) || null,
    userProfile: null,
    userCredit: {
      credit_score: 80,
      credit_level: 'NORMAL'
    },
    isLoggedIn: !!uni.getStorageSync(TOKEN_KEY)
  }),

  getters: {
    // 是否已登录
    hasLogin: (state) => !!state.token,
    
    // 获取用户昵称
    nickname: (state) => state.userInfo?.nickname || state.userProfile?.nickname || '用户',
    
    // 获取用户头像
    avatar: (state) => state.userInfo?.avatar || state.userProfile?.avatar || '',
    
    // 获取用户ID
    userId: (state) => state.userInfo?.user_id || state.userProfile?.user_id || null,
    
    // 获取信用分
    creditScore: (state) => state.userCredit?.credit_score || 0,
    
    // 获取信用等级
    creditLevel: (state) => state.userCredit?.credit_level || 'NORMAL',
    
    // 是否可以借伞（信用分 >= 60）
    canBorrow: (state) => {
      const score = state.userCredit?.credit_score || 0
      const level = state.userCredit?.credit_level
      return score >= 60 && level !== 'FROZEN'
    }
  },

  actions: {
    /**
     * 设置Token
     */
    setToken(token) {
      this.token = token
      this.isLoggedIn = true
      uni.setStorageSync(TOKEN_KEY, token)
    },

    /**
     * 设置用户基本信息（登录时）
     */
    setUserInfo(userInfo) {
      this.userInfo = userInfo
      this.isLoggedIn = true
      uni.setStorageSync(USER_INFO_KEY, userInfo)
    },

    /**
     * 设置用户详细信息（profile接口返回）
     */
    setUserProfile(profile) {
      this.userProfile = profile
    },

    /**
     * 设置用户信用信息
     */
    setUserCredit(credit) {
      this.userCredit = credit
    },

    /**
     * 清理用户数据（退出登录时）
     */
    clearUserData() {
      this.token = null
      this.userInfo = null
      this.userProfile = null
      this.userCredit = {
        credit_score: 80,
        credit_level: 'NORMAL'
      }
      this.isLoggedIn = false
      uni.removeStorageSync(TOKEN_KEY)
      uni.removeStorageSync(USER_INFO_KEY)
    },

    /**
     * 检查Token是否有效
     */
    isTokenValid() {
      return !!this.token
    },

    /**
     * 初始化用户数据（从存储中恢复）
     */
    initFromStorage() {
      this.token = uni.getStorageSync(TOKEN_KEY) || null
      this.userInfo = uni.getStorageSync(USER_INFO_KEY) || null
      this.isLoggedIn = !!this.token
    }
  }
})

