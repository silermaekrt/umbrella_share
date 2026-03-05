/**
 * API 统一导出入口
 * 
 * 使用方式：
 * import { scanUmbrella, getProfile, checkBorrow } from '@/api'
 * 
 * 不需要再从 @/utils/request 导入 get/post
 */

// 用户相关
export * from './user'

// 伞具相关
export * from './umbrella'

// 借伞相关
export * from './borrow'

// 还伞相关
export * from './return'

// 站点相关
export * from './station'

// 订单相关
export * from './order'

// 信用相关
export * from './credit'

// 报表相关
export * from './report'

