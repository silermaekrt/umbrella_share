"use strict";
const utils_constants = require("./constants.js");
const formatTime = (datetime, format = "YYYY-MM-DD HH:mm:ss") => {
  if (!datetime)
    return "";
  let date;
  try {
    const timeStr = datetime.replace(" ", "T") + "+08:00";
    date = new Date(timeStr);
    if (isNaN(date.getTime())) {
      const parts = datetime.split(/[\s-:]/);
      if (parts.length >= 6) {
        date = new Date(Date.UTC(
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
        ));
        date = new Date(date.getTime() + 8 * 60 * 60 * 1e3);
      } else {
        date = new Date(datetime);
      }
    }
  } catch (e) {
    const parts = datetime.split(/[\s-:]/);
    if (parts.length >= 6) {
      date = new Date(Date.UTC(
        parseInt(parts[0]),
        parseInt(parts[1]) - 1,
        parseInt(parts[2]),
        parseInt(parts[3]),
        parseInt(parts[4]),
        parseInt(parts[5] || 0)
      ));
      date = new Date(date.getTime() + 8 * 60 * 60 * 1e3);
    } else {
      date = new Date(datetime);
    }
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
const formatDistance = (meters) => {
  if (meters < 1e3) {
    return `${meters}米`;
  }
  return `${(meters / 1e3).toFixed(1)}公里`;
};
const formatCreditLevel = (level) => {
  if (!level)
    return "一般";
  const key = level.split(".")[1] || level;
  const names = {
    EXCELLENT: "优秀",
    GOOD: "良好",
    NORMAL: "一般",
    WARNING: "警告",
    FROZEN: "冻结"
  };
  return names[key] || level;
};
const formatOrderStatus = (status) => {
  const names = {
    RENTING: "借出中",
    RETURNED: "已归还"
  };
  return names[status] || status;
};
const formatUmbrellaStatus = (status) => {
  const names = {
    AVAILABLE: "可借",
    BORROWED: "已借出",
    LOST: "丢失"
  };
  return names[status] || status;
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
exports.formatCreditInfo = formatCreditInfo;
exports.formatCreditLevel = formatCreditLevel;
exports.formatDistance = formatDistance;
exports.formatOrderStatus = formatOrderStatus;
exports.formatTime = formatTime;
exports.formatUmbrellaStatus = formatUmbrellaStatus;
exports.getCreditLevelColor = getCreditLevelColor;
//# sourceMappingURL=../../.sourcemap/mp-weixin/utils/format.js.map
