import { checkBorrow } from '@/api/borrow'
import { showLoading, hideLoading, showError } from '@/utils/loading'
import { formatCreditInfo } from '@/utils/format'

/**
 * 检查借伞资格并处理结果
 * @param {Object} options - 配置选项
 * @param {Function} options.onCanBorrow - 有借伞资格时的回调
 * @param {Function} options.onCannotBorrow - 无借伞资格时的回调（可选）
 * @param {Function} options.onError - 错误回调（可选）
 * @param {Object} options.options - 额外配置
 * @param {boolean} options.options.showLoading - 是否显示 loading，默认 true
 * @param {boolean} options.options.navigateToScan - 是否跳转到扫码页，默认 true
 * @param {Object} options.userCreditRef - 用户信用信息引用（可选，用于更新信用数据）
 */
export const checkBorrowEligibility = (options) => {
  const {
    onCanBorrow,
    onCannotBorrow,
    onError,
    options: config = {}
  } = options

  const showLoadingFlag = config.showLoading !== false
  const navigateToScan = config.navigateToScan !== false

  const check = async () => {
    if (showLoadingFlag) {
      showLoading('检查中...')
    }

    try {
      const checkResult = await checkBorrow()

      // 适配后端返回的 user_credit 字段
      if (checkResult.user_credit && options.userCreditRef) {
        options.userCreditRef.value = formatCreditInfo(checkResult.user_credit)
      }

      if (checkResult.can_borrow) {
        hideLoading()
        if (navigateToScan) {
          uni.navigateTo({ url: '/pages/borrow/scan' })
        }
        if (onCanBorrow) {
          onCanBorrow(checkResult)
        }
      } else {
        hideLoading()
        const reasons = checkResult.reasons || []
        uni.showModal({
          title: '暂不可借伞',
          content: reasons.length > 0 ? reasons.join('\n') : '暂时无法借伞，请稍后重试',
          showCancel: false,
          confirmText: '知道了'
        })
        if (onCannotBorrow) {
          onCannotBorrow(checkResult)
        }
      }
    } catch (error) {
      hideLoading()
      showError(error)
      if (onError) {
        onError(error)
      }
    }
  }

  check()
}

