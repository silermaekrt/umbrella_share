export const CREDIT_LEVEL = {
    EXCELLENT: 'EXCELLENT',
    GOOD: 'GOOD',
    NORMAL: 'NORMAL',
    WARNING: 'WARNING',
    FROZEN: 'FROZEN'
}

export const ORDER_STATUS = {
    RENTING: 'RENTING',
    RETURNED: 'RETURNED'
}

export const UMBRELLA_STATUS = {
    AVAILABLE: 'AVAILABLE',
    BORROWED: 'BORROWED',
    LOST: 'LOST'
}

export const STATION_STATUS = {
    NORMAL: 'NORMAL',
    DISABLED: 'DISABLED'
}

export const CREDIT_THRESHOLD = {
    INITIAL: 80,
    MIN: 0,
    MAX: 150,
    BORROW_MIN: 60
}

export const LEVEL_EXCELLENT = { min: 120, max: 150 }
export const LEVEL_GOOD = { min: 100, max: 119 }
export const LEVEL_NORMAL = { min: 80, max: 99 }
export const LEVEL_WARNING = { min: 60, max: 79 }
export const LEVEL_FROZEN = { min: 0, max: 59 }

export const CREDIT_CHANGE = {
    BONUS_ON_TIME_RETURN: 1,
    BONUS_MILESTONE: 3,
    BONUS_CONSECUTIVE: 5,
    DEDUCT_OVERDUE_24H: -5,
    DEDUCT_OVERDUE_24H_PLUS: -20,
    DEDUCT_NOT_RETURN: -50
}

export const ERROR_CODE = {
    SUCCESS: 200,
    NOT_LOGIN: 9003,
    PARAMS_ERROR: 9001,
    DB_ERROR: 9002,
    USER_OPENID_EMPTY: 1001,
    USER_NOT_FOUND: 1002,
    CREDIT_FROZEN: 1003,
    BORROW_CREDIT_LOW: 2001,
    BORROW_ACTIVE_ORDER: 2002,
    BORROW_NO_ACTIVE_ORDER: 2003,
    ORDER_EXISTS: 3001,
    ORDER_NOT_FOUND: 3002,
    ORDER_INVALID_STATUS: 3003,
    RETURN_NOT_RENTING: 3004,
    RETURN_ORDER_NOT_FOUND: 3005,
    UMBRELLA_NOT_FOUND: 4001,
    UMBRELLA_BORROWED: 4002,
    STATION_NOT_FOUND: 4003,
    UMBRELLA_LOST: 4004,
    FORBIDDEN_ACCESS: 9004,
    FORBIDDEN_ORDER: 9005,
    WX_API_ERROR: 9006
}

export const STORAGE_KEY = {
    TOKEN: 'umbrella_token',
    USER_INFO: 'umbrella_user_info',
    LOCATION: 'umbrella_location'
}

export const STATION_LEVEL = {
    A: 'A',
    B: 'B',
    C: 'C'
}

/**
 * 信用等级颜色配置
 */
export const CREDIT_LEVEL_COLORS = {
    EXCELLENT: '#FFD700', // 优秀 - 金色
    GOOD: '#52c41a', // 良好 - 绿色
    NORMAL: '#1890ff', // 一般 - 蓝色
    WARNING: '#faad14', // 警告 - 橙色
    FROZEN: '#ff4d4f' // 冻结 - 红色
}

/**
 * 状态颜色配置
 */
export const STATUS_COLORS = {
    SUCCESS: '#07c160', // 成功 - 绿色
    WARNING: '#ff4d4f', // 警告/错误 - 红色
    INFO: '#1890ff', // 信息 - 蓝色
    DEFAULT: '#999999' // 默认 - 灰色
}