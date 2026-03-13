/**
 * 页面 Loading 状态管理组合式函数
 * 提供统一的 loading 状态管理和错误处理
 */

import { ref } from 'vue'
import { showLoading, hideLoading, showError } from './loading'

/**
 * 页面 Loading 状态管理组合式函数
 * @param {object} options 配置选项
 * @param {string} options.loadingText 加载提示文字，默认 '加载中...'
 * @param {boolean} options.autoLoading 是否自动显示 loading，默认 true
 * @returns {object} { loading, run, runWithoutLoading }
 */
export const useLoading = (options = {}) => {
  const { loadingText = '加载中...', autoLoading = true } = options

  const loading = ref(false)

  /**
   * 自动管理 loading 的异步执行函数
   * @param {Function} fn 异步函数
   * @param {string} customLoadingText 自定义加载提示文字
   * @returns {Promise<any>} 函数执行结果
   */
  const run = async (fn, customLoadingText) => {
    const text = customLoadingText || loadingText
    if (autoLoading) {
      showLoading(text)
    }
    loading.value = true

    try {
      const result = await fn()
      return result
    } catch (error) {
      showError(error)
      throw error
    } finally {
      if (autoLoading) {
        hideLoading()
      }
      loading.value = false
    }
  }

  /**
   * 不自动显示 loading 的异步执行函数
   * 只管理 loading 状态
   * @param {Function} fn 异步函数
   * @returns {Promise<any>} 函数执行结果
   */
  const runWithoutLoading = async (fn) => {
    loading.value = true
    try {
      return await fn()
    } catch (error) {
      showError(error)
      throw error
    } finally {
      loading.value = false
    }
  }

  return {
    loading,
    run,
    runWithoutLoading
  }
}

