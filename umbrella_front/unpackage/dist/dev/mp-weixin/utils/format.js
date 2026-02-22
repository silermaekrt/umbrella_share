"use strict";
const utils_constants = require("./constants.js");
const formatTime = (datetime, format = "YYYY-MM-DD HH:mm:ss") => {
  if (!datetime)
    return "";
  let date;
  try {
    if (datetime.includes("T") || datetime.includes("Z") || datetime.includes("+")) {
      if (datetime.endsWith("Z") || datetime.endsWith("z")) {
        date = new Date(datetime);
        if (!isNaN(date.getTime())) {
          date = new Date(date.getTime() + 8 * 60 * 60 * 1e3);
        }
      } else if (datetime.includes("+")) {
        date = new Date(datetime);
      } else if (datetime.includes("T")) {
        const timeStr = datetime.replace(" ", "T") + "+08:00";
        date = new Date(timeStr);
        if (isNaN(date.getTime())) {
          date = parseDateTimeManually(datetime);
        }
      } else {
        date = parseDateTimeManually(datetime);
      }
    } else {
      date = parseDateTimeManually(datetime);
    }
    if (!date || isNaN(date.getTime())) {
      date = new Date(datetime);
    }
  } catch (e) {
    date = parseDateTimeManually(datetime);
    if (!date || isNaN(date.getTime())) {
      date = new Date(datetime);
    }
  }
  if (!date || isNaN(date.getTime())) {
    return "";
  }
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");
  const hours = String(date.getHours()).padStart(2, "0");
  const minutes = String(date.getMinutes()).padStart(2, "0");
  const seconds = String(date.getSeconds()).padStart(2, "0");
  let result = format.replace("YYYY", year).replace("MM", month).replace("DD", day).replace("HH", hours).replace("mm", minutes).replace("ss", seconds);
  return result;
};
const parseDateTimeManually = (datetime) => {
  const parts = datetime.split(/[\s-:]/);
  if (parts.length >= 6) {
    return new Date(
      parseInt(parts[0]),
      // year
      parseInt(parts[1]) - 1,
      // month (0-indexed)
      parseInt(parts[2]),
      // day
      parseInt(parts[3]),
      // hours
      parseInt(parts[4]),
      // minutes
      parseInt(parts[5] || 0)
      // seconds
    );
  }
  return null;
};
const formatDistance = (meters) => {
  if (meters < 1e3) {
    return `${meters}米`;
  }
  return `${(meters / 1e3).toFixed(1)}公里`;
};
const calculateDurationHours = (startTime, endTime) => {
  if (!startTime)
    return 0;
  const start = (/* @__PURE__ */ new Date(startTime.replace(" ", "T") + "+08:00")).getTime();
  if (isNaN(start))
    return 0;
  const end = endTime ? (/* @__PURE__ */ new Date(endTime.replace(" ", "T") + "+08:00")).getTime() : Date.now();
  if (isNaN(end))
    return 0;
  return parseFloat(((end - start) / (1e3 * 60 * 60)).toFixed(1));
};
const formatStatus = (type, value) => {
  if (!value)
    return "";
  const labels = utils_constants.STATUS_LABELS[type];
  if (!labels)
    return value;
  return labels[value] || value;
};
const formatCreditLevel = (level) => {
  if (!level)
    return "一般";
  const key = level.split(".")[1] || level;
  return utils_constants.STATUS_LABELS.CREDIT_LEVEL[key] || level;
};
const formatOrderStatus = (status) => formatStatus("ORDER_STATUS", status);
const formatUmbrellaStatus = (status) => formatStatus("UMBRELLA_STATUS", status);
const formatCreditScore = (score) => {
  if (score >= 120)
    return "#FFD700";
  if (score >= 100)
    return "#52c41a";
  if (score >= 80)
    return "#1890ff";
  if (score >= 60)
    return "#faad14";
  return "#ff4d4f";
};
const getCreditLevelColor = (level) => {
  return utils_constants.CREDIT_LEVEL_COLORS[level] || "#1890ff";
};
const formatCreditInfo = (creditData) => {
  var score = creditData && creditData.score !== void 0 ? creditData.score : creditData && creditData.credit_score;
  var level = creditData && creditData.level !== void 0 ? creditData.level : creditData && creditData.credit_level;
  return {
    credit_score: score || 80,
    credit_level: level || "NORMAL"
  };
};
const formatCreditChangeType = (type) => formatStatus("CREDIT_CHANGE_TYPE", type);
const formatRelatedType = (type) => formatStatus("RELATED_TYPE", type);
exports.calculateDurationHours = calculateDurationHours;
exports.formatCreditChangeType = formatCreditChangeType;
exports.formatCreditInfo = formatCreditInfo;
exports.formatCreditLevel = formatCreditLevel;
exports.formatCreditScore = formatCreditScore;
exports.formatDistance = formatDistance;
exports.formatOrderStatus = formatOrderStatus;
exports.formatRelatedType = formatRelatedType;
exports.formatTime = formatTime;
exports.formatUmbrellaStatus = formatUmbrellaStatus;
exports.getCreditLevelColor = getCreditLevelColor;
//# sourceMappingURL=../../.sourcemap/mp-weixin/utils/format.js.map
