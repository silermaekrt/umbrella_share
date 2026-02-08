export const formatTime = (datetime, format = 'YYYY-MM-DD HH:mm:ss') => {
    if (!datetime) return ''
    // 后端返回的是北京时间（UTC+8），格式如 "2024-01-15 10:30:00"
    // 需要正确解析北京时间格式
    let date
    try {
        // 直接解析北京时间，手动提取各部分
        // 格式: "2024-01-15 10:30:00"
        const timeStr = datetime.replace(' ', 'T') + '+08:00'
        date = new Date(timeStr)
        
        // 如果解析失败（返回Invalid Date），使用手动解析
        if (isNaN(date.getTime())) {
            const parts = datetime.split(/[\s-:]/)
            if (parts.length >= 6) {
                // 手动创建 Date 对象，明确使用北京时间
                date = new Date(Date.UTC(
                    parseInt(parts[0]),           // year
                    parseInt(parts[1]) - 1,      // month (0-indexed)
                    parseInt(parts[2]),           // day
                    parseInt(parts[3]),           // hours
                    parseInt(parts[4]),           // minutes
                    parseInt(parts[5] || 0)       // seconds
                ))
                // 加上8小时的毫秒数偏移
                date = new Date(date.getTime() + 8 * 60 * 60 * 1000)
            } else {
                date = new Date(datetime)
            }
        }
    } catch (e) {
        const parts = datetime.split(/[\s-:]/)
        if (parts.length >= 6) {
            date = new Date(Date.UTC(
                parseInt(parts[0]),
                parseInt(parts[1]) - 1,
                parseInt(parts[2]),
                parseInt(parts[3]),
                parseInt(parts[4]),
                parseInt(parts[5] || 0)
            ))
            date = new Date(date.getTime() + 8 * 60 * 60 * 1000)
        } else {
            date = new Date(datetime)
        }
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

export const formatDistance = (meters) => {
    if (meters < 1000) {
        return `${meters}米`
    }
    return `${(meters / 1000).toFixed(1)}公里`
}

export const formatCreditLevel = (level) => {
    if (!level) return '一般'

    // 兼容后端返回的完整枚举名 'CreditLevel.WARNING' 或简短的 'WARNING'
    const key = level.split('.')[1] || level

    const names = {
        EXCELLENT: '优秀',
        GOOD: '良好',
        NORMAL: '一般',
        WARNING: '警告',
        FROZEN: '冻结'
    }
    return names[key] || level
}

export const formatOrderStatus = (status) => {
    const names = {
        RENTING: '借出中',
        RETURNED: '已归还'
    }
    return names[status] || status
}

export const formatUmbrellaStatus = (status) => {
    const names = {
        AVAILABLE: '可借',
        BORROWED: '已借出',
        LOST: '丢失'
    }
    return names[status] || status
}

export const formatStationStatus = (status) => {
    const names = {
        NORMAL: '正常',
        DISABLED: '已禁用'
    }
    return names[status] || status
}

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

import { CREDIT_LEVEL_COLORS } from '@/utils/constants'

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