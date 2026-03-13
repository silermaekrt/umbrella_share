// store/order.js
import { defineStore } from 'pinia'

export const useOrderStore = defineStore('order', {
  state: () => ({
    currentOrder: null,
    orderListCache: {
      list: [],
      page: 1,
      hasMore: true,
      lastFetchTime: 0
    }
  }),

  getters: {
    hasActiveOrder: (state) => !!state.currentOrder,
    currentOrderId: (state) => state.currentOrder?.order_id || null
  },

  actions: {
    setCurrentOrder(order) {
      this.currentOrder = order
    },

    clearCurrentOrder() {
      this.currentOrder = null
    },

    updateOrderListCache({ list, page, hasMore }) {
      this.orderListCache = {
        list,
        page,
        hasMore,
        lastFetchTime: Date.now()
      }
    },

    appendOrderList(newList) {
      this.orderListCache.list = [...this.orderListCache.list, ...newList]
    },

    updatePage(page) {
      this.orderListCache.page = page
    },

    setHasMore(hasMore) {
      this.orderListCache.hasMore = hasMore
    },

    clearOrderCache() {
      this.orderListCache = {
        list: [],
        page: 1,
        hasMore: true,
        lastFetchTime: 0
      }
    },

    // 获取缓存数据
    getCachedList(tab = '') {
      return this.orderListCache.list.filter(item => {
        if (!tab) return true
        return item.status === tab
      })
    },

    // 检查缓存是否过期（默认5分钟）
    isCacheExpired(expireMs = 5 * 60 * 1000) {
      return Date.now() - this.orderListCache.lastFetchTime > expireMs
    }
  }
})

