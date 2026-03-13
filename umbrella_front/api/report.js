import { get, post, upload } from '@/utils/request'

/**
 * 提交报修申请
 * @param {Object} data - 报修数据
 * @returns {Promise}
 */
export const submitReport = (data) => {
    return post('/reports/', data)
}

/**
 * 获取可关联的订单列表
 * @returns {Promise}
 */
export const getAvailableOrders = () => {
    return get('/reports/orders/')
}

/**
 * 上传报修图片
 * @param {string} filePath - 文件临时路径
 * @returns {Promise} 返回图片 URL
 */
export const uploadReportImage = (filePath) => {
    return upload('/reports/images/upload/', filePath, 'image')
}
