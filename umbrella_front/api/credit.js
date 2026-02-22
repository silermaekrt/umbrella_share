import { get } from '@/utils/request'

/**
 * 获取信用分变动记录（分页）
 * @param {Object} params - 查询参数
 * @param {number} params.page_num - 页码，默认1
 * @param {number} params.page_size - 每页数量，默认20
 * @param {string} params.change_type - 变动类型筛选
 * @returns {Promise}
 */
export const getCreditLogs = (params = {}) => {
    return get('/credits/logs', {
        page_num: params.page_num || 1,
        page_size: params.page_size || 20,
        change_type: params.change_type || ''
    })
}


