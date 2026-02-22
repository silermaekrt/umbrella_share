"use strict";
const DAMAGE_TYPE = {
  UMBRELLA_SURFACE: "UMBRELLA_SURFACE",
  // 伞面破损
  UMBRELLA_BONE: "UMBRELLA_BONE",
  // 伞骨断裂
  UMBRELLA_HANDLE: "UMBRELLA_HANDLE",
  // 伞柄损坏
  OTHER: "OTHER"
  // 其他
};
const CREDIT_CHANGE_TYPE = {
  RETURN_ON_TIME: "RETURN_ON_TIME",
  // 按时归还 +1
  RETURN_MILESTONE_3: "RETURN_MILESTONE_3",
  // 第3次连续归还 +3
  RETURN_MILESTONE_6: "RETURN_MILESTONE_6",
  // 第6次连续归还 +3
  RETURN_10_CONSECUTIVE: "RETURN_10_CONSECUTIVE",
  // 连续10次归还 +5
  OVERDUE_NORMAL: "OVERDUE_NORMAL",
  // 普通逾期 -5
  OVERDUE_MALICIOUS: "OVERDUE_MALICIOUS",
  // 恶意逾期 -20
  AUTO_CLOSE_7D: "AUTO_CLOSE_7D",
  // 超7天未还 -50
  REPORT_APPROVED: "REPORT_APPROVED"
  // 报修奖励 +10
};
const CREDIT_LEVEL_COLORS = {
  EXCELLENT: "#FFD700",
  // 优秀 - 金色
  GOOD: "#52c41a",
  // 良好 - 绿色
  NORMAL: "#1890ff",
  // 一般 - 蓝色
  WARNING: "#faad14",
  // 警告 - 橙色
  FROZEN: "#ff4d4f"
  // 冻结 - 红色
};
const REPORT_FORM_LIMITS = {
  MAX_IMAGES: 3,
  // 最多上传图片数量
  MAX_DESCRIPTION_LENGTH: 500,
  // 描述最大字符数
  IMAGE_MAX_SIZE: 5 * 1024 * 1024,
  // 单张图片最大 5MB
  CREDIT_BONUS: 10
  // 报修奖励信用分
};
const DAMAGE_TYPE_LIST = [
  { value: DAMAGE_TYPE.UMBRELLA_SURFACE, label: "伞面破损" },
  { value: DAMAGE_TYPE.UMBRELLA_BONE, label: "伞骨断裂" },
  { value: DAMAGE_TYPE.UMBRELLA_HANDLE, label: "伞柄损坏" },
  { value: DAMAGE_TYPE.OTHER, label: "其他" }
];
const CREDIT_FILTER_LIST = [
  { type: "", label: "全部" },
  { type: CREDIT_CHANGE_TYPE.RETURN_ON_TIME, label: "按时归还" },
  { type: CREDIT_CHANGE_TYPE.RETURN_MILESTONE_3, label: "连续归还里程碑" },
  { type: CREDIT_CHANGE_TYPE.RETURN_10_CONSECUTIVE, label: "连续10次归还" },
  { type: CREDIT_CHANGE_TYPE.OVERDUE_NORMAL, label: "普通逾期" },
  { type: CREDIT_CHANGE_TYPE.OVERDUE_MALICIOUS, label: "恶意逾期" },
  { type: CREDIT_CHANGE_TYPE.AUTO_CLOSE_7D, label: "超7天未还" },
  { type: CREDIT_CHANGE_TYPE.REPORT_APPROVED, label: "报修奖励" }
];
const STATUS_LABELS = {
  // 信用等级
  CREDIT_LEVEL: {
    EXCELLENT: "优秀",
    GOOD: "良好",
    NORMAL: "一般",
    WARNING: "警告",
    FROZEN: "冻结"
  },
  // 订单状态
  ORDER_STATUS: {
    RENTING: "借出中",
    RETURNED: "已归还"
  },
  // 雨伞状态
  UMBRELLA_STATUS: {
    AVAILABLE: "可借",
    BORROWED: "已借出",
    LOST: "丢失"
  },
  // 站点状态
  STATION_STATUS: {
    NORMAL: "正常",
    DISABLED: "已禁用"
  },
  // 损坏类型
  DAMAGE_TYPE: {
    UMBRELLA_SURFACE: "伞面破损",
    UMBRELLA_BONE: "伞骨断裂",
    UMBRELLA_HANDLE: "伞柄损坏",
    OTHER: "其他"
  },
  // 报修状态
  REPORT_STATUS: {
    PENDING: "待审核",
    REVIEWING: "审核中",
    APPROVED: "已通过",
    REJECTED: "已拒绝"
  },
  // 信用分变动类型
  CREDIT_CHANGE_TYPE: {
    RETURN_ON_TIME: "按时归还",
    RETURN_MILESTONE_3: "第3次连续归还",
    RETURN_MILESTONE_6: "第6次连续归还",
    RETURN_10_CONSECUTIVE: "连续10次归还",
    OVERDUE_NORMAL: "普通逾期",
    OVERDUE_MALICIOUS: "恶意逾期",
    AUTO_CLOSE_7D: "超7天未还",
    REPORT_APPROVED: "报修奖励"
  },
  // 关联类型
  RELATED_TYPE: {
    ORDER: "订单",
    REPORT: "报修单"
  }
};
exports.CREDIT_FILTER_LIST = CREDIT_FILTER_LIST;
exports.CREDIT_LEVEL_COLORS = CREDIT_LEVEL_COLORS;
exports.DAMAGE_TYPE_LIST = DAMAGE_TYPE_LIST;
exports.REPORT_FORM_LIMITS = REPORT_FORM_LIMITS;
exports.STATUS_LABELS = STATUS_LABELS;
//# sourceMappingURL=../../.sourcemap/mp-weixin/utils/constants.js.map
