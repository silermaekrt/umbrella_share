"use strict";
const common_vendor = require("../common/vendor.js");
const showLoading = (title = "加载中...", mask = true) => {
  common_vendor.index.showLoading({
    title,
    mask
  });
};
const hideLoading = () => {
  common_vendor.index.hideLoading();
};
const showError = (error) => {
  const message = typeof error === "string" ? error : error.msg || error.message || "操作失败";
  common_vendor.index.showToast({
    title: message,
    icon: "none"
  });
};
exports.hideLoading = hideLoading;
exports.showError = showError;
exports.showLoading = showLoading;
//# sourceMappingURL=../../.sourcemap/mp-weixin/utils/loading.js.map
