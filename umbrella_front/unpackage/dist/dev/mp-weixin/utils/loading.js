"use strict";
const common_vendor = require("../common/vendor.js");
const ERROR_MESSAGES = {
  // 网络错误
  NETWORK_ERROR: "网络连接异常，请检查网络设置",
  TIMEOUT: "请求超时，请稍后重试",
  NETWORK_OFFLINE: "您已断开网络连接",
  // 认证错误
  UNAUTHORIZED: "登录已过期，请重新登录",
  FORBIDDEN: "您没有权限执行此操作",
  // 服务器错误
  SERVER_ERROR: "服务器异常，请稍后重试",
  BAD_REQUEST: "请求参数有误，请检查输入",
  NOT_FOUND: "请求的资源不存在",
  // 业务错误
  ORDER_NOT_FOUND: "订单不存在或已被处理",
  UMBRELLA_NOT_FOUND: "雨伞信息不存在",
  CREDIT_FROZEN: "您的信用分已被冻结，无法操作",
  BORROW_CREDIT_LOW: "信用分不足60分，无法借伞",
  // 通用错误
  UNKNOWN_ERROR: "操作失败，请稍后重试",
  PERMISSION_DENIED: "没有权限执行此操作"
};
const parseError = (error) => {
  if (typeof error === "string") {
    return { message: error, type: "unknown" };
  }
  const { msg, message, code, statusCode, errMsg } = error;
  if (msg) {
    for (const [key, value] of Object.entries(ERROR_MESSAGES)) {
      if (msg.includes(key) || msg.includes(value)) {
        return { message: value, type: key.toLowerCase() };
      }
    }
    return { message: msg, type: "business" };
  }
  if (message) {
    const lowerMsg = message.toLowerCase();
    if (lowerMsg.includes("network") || lowerMsg.includes("net::err")) {
      return { message: ERROR_MESSAGES.NETWORK_ERROR, type: "network" };
    }
    if (lowerMsg.includes("timeout") || lowerMsg.includes("timed out")) {
      return { message: ERROR_MESSAGES.TIMEOUT, type: "timeout" };
    }
    return { message, type: "unknown" };
  }
  if (statusCode) {
    switch (statusCode) {
      case 400:
        return { message: ERROR_MESSAGES.BAD_REQUEST, type: "bad_request" };
      case 401:
        return { message: ERROR_MESSAGES.UNAUTHORIZED, type: "unauthorized" };
      case 403:
        return { message: ERROR_MESSAGES.FORBIDDEN, type: "forbidden" };
      case 404:
        return { message: ERROR_MESSAGES.NOT_FOUND, type: "not_found" };
      case 500:
        return { message: ERROR_MESSAGES.SERVER_ERROR, type: "server_error" };
      default:
        return { message: ERROR_MESSAGES.SERVER_ERROR, type: "server_error" };
    }
  }
  if (code) {
    const errorCodeMessages = {
      9003: ERROR_MESSAGES.UNAUTHORIZED,
      1002: ERROR_MESSAGES.USER_NOT_FOUND,
      1003: ERROR_MESSAGES.CREDIT_FROZEN,
      2001: ERROR_MESSAGES.BORROW_CREDIT_LOW,
      3002: ERROR_MESSAGES.ORDER_NOT_FOUND,
      3005: ERROR_MESSAGES.ORDER_NOT_FOUND,
      4001: ERROR_MESSAGES.UMBRELLA_NOT_FOUND,
      9004: ERROR_MESSAGES.FORBIDDEN,
      9005: ERROR_MESSAGES.FORBIDDEN
    };
    if (errorCodeMessages[code]) {
      return { message: errorCodeMessages[code], type: "business" };
    }
  }
  if (errMsg) {
    const lowerErrMsg = errMsg.toLowerCase();
    if (lowerErrMsg.includes("request:fail")) {
      return { message: ERROR_MESSAGES.NETWORK_ERROR, type: "network" };
    }
    if (lowerErrMsg.includes("timeout")) {
      return { message: ERROR_MESSAGES.TIMEOUT, type: "timeout" };
    }
  }
  return { message: ERROR_MESSAGES.UNKNOWN_ERROR, type: "unknown" };
};
const showLoading = (title = "加载中...", mask = true) => {
  common_vendor.index.showLoading({
    title,
    mask
  });
};
const hideLoading = () => {
  common_vendor.index.hideLoading();
};
const showError = (error, options = {}) => {
  const { parsed = false } = options;
  let parsedError;
  if (parsed) {
    parsedError = error;
  } else {
    parsedError = parseError(error);
  }
  common_vendor.index.showToast({
    title: parsedError.message || ERROR_MESSAGES.UNKNOWN_ERROR,
    icon: "none",
    duration: 2e3
  });
};
exports.hideLoading = hideLoading;
exports.parseError = parseError;
exports.showError = showError;
exports.showLoading = showLoading;
//# sourceMappingURL=../../.sourcemap/mp-weixin/utils/loading.js.map
