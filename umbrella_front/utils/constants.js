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
 * 报修相关常量
 */

// 损坏类型
export const DAMAGE_TYPE = {
    UMBRELLA_SURFACE: 'UMBRELLA_SURFACE',  // 伞面破损
    UMBRELLA_BONE: 'UMBRELLA_BONE',        // 伞骨断裂
    UMBRELLA_HANDLE: 'UMBRELLA_HANDLE',    // 伞柄损坏
    OTHER: 'OTHER'                         // 其他
}

// 报修状态
export const REPORT_STATUS = {
    PENDING: 'PENDING',      // 待审核
    REVIEWING: 'REVIEWING',  // 审核中
    APPROVED: 'APPROVED',    // 已通过
    REJECTED: 'REJECTED'     // 已拒绝
}

// 信用分变动类型
export const CREDIT_CHANGE_TYPE = {
    RETURN_ON_TIME: 'RETURN_ON_TIME',            // 按时归还 +1
    RETURN_MILESTONE_3: 'RETURN_MILESTONE_3',    // 第3次连续归还 +3
    RETURN_MILESTONE_6: 'RETURN_MILESTONE_6',    // 第6次连续归还 +3
    RETURN_MILESTONE_9: 'RETURN_MILESTONE_9',    // 第9次连续归还 +3
    RETURN_10_CONSECUTIVE: 'RETURN_10_CONSECUTIVE',  // 连续10次归还 +5
    OVERDUE_NORMAL: 'OVERDUE_NORMAL',            // 普通逾期 -5
    OVERDUE_MALICIOUS: 'OVERDUE_MALICIOUS',      // 恶意逾期 -20
    AUTO_CLOSE_7D: 'AUTO_CLOSE_7D',              // 超7天未还 -50
    REPORT_APPROVED: 'REPORT_APPROVED'          // 报修奖励 +10
}

// 关联类型
export const RELATED_TYPE = {
    ORDER: 'ORDER',    // 关联订单
    REPORT: 'REPORT'   // 关联报修单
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

/**
 * 报修表单限制常量
 */
export const REPORT_FORM_LIMITS = {
    MAX_IMAGES: 3,                    // 最多上传图片数量
    MAX_DESCRIPTION_LENGTH: 500,      // 描述最大字符数
    IMAGE_MAX_SIZE: 5 * 1024 * 1024,  // 单张图片最大 5MB
    CREDIT_BONUS: 10                 // 报修奖励信用分
}

/**
 * 损坏类型列表（用于表单选择）
 */
export const DAMAGE_TYPE_LIST = [
    { value: DAMAGE_TYPE.UMBRELLA_SURFACE, label: '伞面破损' },
    { value: DAMAGE_TYPE.UMBRELLA_BONE, label: '伞骨断裂' },
    { value: DAMAGE_TYPE.UMBRELLA_HANDLE, label: '伞柄损坏' },
    { value: DAMAGE_TYPE.OTHER, label: '其他' }
]

/**
 * 信用分变动类型筛选列表
 */
export const CREDIT_FILTER_LIST = [
    { type: '', label: '全部' },
    { type: CREDIT_CHANGE_TYPE.RETURN_ON_TIME, label: '按时归还' },
    { type: CREDIT_CHANGE_TYPE.RETURN_MILESTONE_3, label: '第3次连续归还' },
    { type: CREDIT_CHANGE_TYPE.RETURN_MILESTONE_6, label: '第6次连续归还' },
    { type: CREDIT_CHANGE_TYPE.RETURN_MILESTONE_9, label: '第9次连续归还' },
    { type: CREDIT_CHANGE_TYPE.RETURN_10_CONSECUTIVE, label: '连续10次归还' },
    { type: CREDIT_CHANGE_TYPE.OVERDUE_NORMAL, label: '普通逾期' },
    { type: CREDIT_CHANGE_TYPE.OVERDUE_MALICIOUS, label: '恶意逾期' },
    { type: CREDIT_CHANGE_TYPE.AUTO_CLOSE_7D, label: '超7天未还' },
    { type: CREDIT_CHANGE_TYPE.REPORT_APPROVED, label: '报修奖励' }
]

// ========== 状态/类型中文映射配置 ==========
// 这些配置供 format.js 中的格式化函数使用
export const STATUS_LABELS = {
    // 信用等级
    CREDIT_LEVEL: {
        EXCELLENT: '优秀',
        GOOD: '良好',
        NORMAL: '一般',
        WARNING: '警告',
        FROZEN: '冻结'
    },
    // 订单状态
    ORDER_STATUS: {
        RENTING: '借出中',
        RETURNED: '已归还'
    },
    // 雨伞状态
    UMBRELLA_STATUS: {
        AVAILABLE: '可借',
        BORROWED: '已借出',
        LOST: '丢失'
    },
    // 站点状态
    STATION_STATUS: {
        NORMAL: '正常',
        DISABLED: '已禁用'
    },
    // 损坏类型
    DAMAGE_TYPE: {
        UMBRELLA_SURFACE: '伞面破损',
        UMBRELLA_BONE: '伞骨断裂',
        UMBRELLA_HANDLE: '伞柄损坏',
        OTHER: '其他'
    },
    // 报修状态
    REPORT_STATUS: {
        PENDING: '待审核',
        REVIEWING: '审核中',
        APPROVED: '已通过',
        REJECTED: '已拒绝'
    },
    // 信用分变动类型
    CREDIT_CHANGE_TYPE: {
        RETURN_ON_TIME: '按时归还',
        RETURN_MILESTONE_3: '第3次连续归还',
        RETURN_MILESTONE_6: '第6次连续归还',
        RETURN_MILESTONE_9: '第9次连续归还',
        RETURN_10_CONSECUTIVE: '连续10次归还',
        OVERDUE_NORMAL: '普通逾期',
        OVERDUE_MALICIOUS: '恶意逾期',
        AUTO_CLOSE_7D: '超7天未还',
        REPORT_APPROVED: '报修奖励'
    },
    // 关联类型
    RELATED_TYPE: {
        ORDER: '订单',
        REPORT: '报修单'
    }
}