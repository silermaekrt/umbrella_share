import { STATUS_LABELS, CREDIT_LEVEL_COLORS } from '@/utils/constants'

export const formatTime = (datetime, format = 'YYYY-MM-DD HH:mm:ss') => {
    if (!datetime) return ''

    let date
    try {
        // 检测 ISO 8601 格式 (如: 2026-02-10T12:54:01.953Z 或 2026-02-10T12:54:01+08:00)
        if (datetime.includes('T') || datetime.includes('Z') || datetime.includes('+')) {
            // 解析 ISO 8601 格式
            if (datetime.endsWith('Z') || datetime.endsWith('z')) {
                // UTC 时间 (如: 2026-02-10T12:54:01Z)
                // 转换为北京时间 (+8 小时)
                date = new Date(datetime)
                if (!isNaN(date.getTime())) {
                    date = new Date(date.getTime() + 8 * 60 * 60 * 1000)
                }
            } else if (datetime.includes('+')) {
                // 带时区偏移的时间 (如: 2026-02-10T12:54:01+08:00)
                date = new Date(datetime)
            } else if (datetime.includes('T')) {
                // ISO 格式但无时区信息，假设为北京时间
                const timeStr = datetime.replace(' ', 'T') + '+08:00'
                date = new Date(timeStr)
                // 如果解析失败，使用手动解析
                if (isNaN(date.getTime())) {
                    date = parseDateTimeManually(datetime)
                }
            } else {
                date = parseDateTimeManually(datetime)
            }
        } else {
            // 传统格式 (如: 2024-01-15 10:30:00)
            date = parseDateTimeManually(datetime)
        }

        // 如果解析失败，回退到 Date 解析
        if (!date || isNaN(date.getTime())) {
            date = new Date(datetime)
        }
    } catch (e) {
        date = parseDateTimeManually(datetime)
        if (!date || isNaN(date.getTime())) {
            date = new Date(datetime)
        }
    }

    // 如果仍然无效，返回空字符串
    if (!date || isNaN(date.getTime())) {
        return ''
    }

    const year = date.getFullYear()
    const month = String(date.getMonth() + 1).padStart(2, '0')
    const day = String(date.getDate()).padStart(2, '0')
    const hours = String(date.getHours()).padStart(2, '0')
    const minutes = String(date.getMinutes()).padStart(2, '0')
    const seconds = String(date.getSeconds()).padStart(2, '0')

    let result = format
        .replace('YYYY', year)
        .replace('MM', month)
        .replace('DD', day)
        .replace('HH', hours)
        .replace('mm', minutes)
        .replace('ss', seconds)
    return result
}

/**
 * 手动解析日期时间字符串（传统格式）
 * @param {string} datetime - 日期时间字符串
 * @returns {Date} 解析后的日期对象
 */
const parseDateTimeManually = (datetime) => {
    const parts = datetime.split(/[\s-:]/)
    if (parts.length >= 6) {
        // 直接使用本地时间解析，后端返回的已经是北京时间
        return new Date(
            parseInt(parts[0]),           // year
            parseInt(parts[1]) - 1,      // month (0-indexed)
            parseInt(parts[2]),           // day
            parseInt(parts[3]),           // hours
            parseInt(parts[4]),           // minutes
            parseInt(parts[5] || 0)       // seconds
        )
    }
    return null
}

export const formatDistance = (meters) => {
    if (meters < 1000) {
        return `${meters}米`
    }
    return `${(meters / 1000).toFixed(1)}公里`
}

/**
 * 计算两个时间点之间的小时数
 * @param {string} startTime - 开始时间字符串
 * @param {string} endTime - 结束时间字符串（可选，不传则使用当前时间）
 * @returns {number} 小时数（保留1位小数）
 */
export const calculateDurationHours = (startTime, endTime) => {
    if (!startTime) return 0

    const start = new Date(startTime.replace(' ', 'T') + '+08:00').getTime()
    if (isNaN(start)) return 0

    const end = endTime
        ? new Date(endTime.replace(' ', 'T') + '+08:00').getTime()
        : Date.now()

    if (isNaN(end)) return 0

    return parseFloat(((end - start) / (1000 * 60 * 60)).toFixed(1))
}

/**
 * 通用状态格式化函数
 * @param {string} type - 状态类型 (CREDIT_LEVEL, ORDER_STATUS 等)
 * @param {string} value - 状态值
 * @returns {string} 中文描述
 */
export const formatStatus = (type, value) => {
    if (!value) return ''
    const labels = STATUS_LABELS[type]
    if (!labels) return value
    return labels[value] || value
}

export const formatCreditLevel = (level) => {
    if (!level) return '一般'

    // 兼容后端返回的完整枚举名 'CreditLevel.WARNING' 或简短的 'WARNING'
    const key = level.split('.')[1] || level
    return STATUS_LABELS.CREDIT_LEVEL[key] || level
}

export const formatOrderStatus = (status) => formatStatus('ORDER_STATUS', status)

export const formatUmbrellaStatus = (status) => formatStatus('UMBRELLA_STATUS', status)

export const formatStationStatus = (status) => formatStatus('STATION_STATUS', status)

/**
 * 获取信用分对应颜色
 * @param {number} score - 信用分
 * @returns {string} 颜色值
 */
export const formatCreditScore = (score) => {
    if (score >= 120) return '#FFD700'
    if (score >= 100) return '#52c41a'
    if (score >= 80) return '#1890ff'
    if (score >= 60) return '#faad14'
    return '#ff4d4f'
}

/**
 * 根据信用等级获取颜色
 * @param {string} level - 信用等级
 * @returns {string} 颜色值
 */
export const getCreditLevelColor = (level) => {
    return CREDIT_LEVEL_COLORS[level] || '#1890ff'
}

/**
 * 适配后端返回的用户信用信息字段名
 * 后端返回: { score, level }
 * 前端期望: { credit_score, credit_level }
 */
export const formatCreditInfo = (creditData) => {
    // 兼容后端返回的 score/level 或 credit_score/credit_level
    var score = creditData && creditData.score !== undefined ? creditData.score : (creditData && creditData.credit_score)
    var level = creditData && creditData.level !== undefined ? creditData.level : (creditData && creditData.credit_level)
    return {
        credit_score: score || 80,
        credit_level: level || 'NORMAL'
    }
}

export const formatPhone = (phone) => {
    if (!phone || phone.length !== 11) return phone
    return `${phone.slice(0, 3)}-${phone.slice(3, 7)}-${phone.slice(7)}`
}

/**
 * 格式化损坏类型
 * @param {string} type - 损坏类型
 * @returns {string} 格式化后的文本
 */
export const formatDamageType = (type) => formatStatus('DAMAGE_TYPE', type)

/**
 * 格式化报修状态
 * @param {string} status - 报修状态
 * @returns {string} 格式化后的文本
 */
export const formatReportStatus = (status) => formatStatus('REPORT_STATUS', status)

/**
 * 格式化信用分变动类型
 * @param {string} type - 变动类型
 * @returns {string} 格式化后的文本
 */
export const formatCreditChangeType = (type) => formatStatus('CREDIT_CHANGE_TYPE', type)

/**
 * 格式化关联类型
 * @param {string} type - 关联类型
 * @returns {string} 格式化后的文本
 */
export const formatRelatedType = (type) => formatStatus('RELATED_TYPE', type)