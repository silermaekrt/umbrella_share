"use strict";
const common_vendor = require("../common/vendor.js");
let isListening = false;
let lastToastTime = 0;
const TOAST_DEBOUNCE_MS = 500;
const shouldShowToast = () => {
  const now = Date.now();
  if (now - lastToastTime >= TOAST_DEBOUNCE_MS) {
    lastToastTime = now;
    return true;
  }
  return false;
};
const initNetworkListener = () => {
  if (isListening)
    return;
  isListening = true;
  common_vendor.index.onNetworkStatusChange((res) => {
    common_vendor.index.__f__("log", "at utils/network.js:32", "网络状态变化:", res.isConnected, res.networkType);
    if (!shouldShowToast())
      return;
    if (!res.isConnected) {
      common_vendor.index.showToast({
        title: "网络连接已断开，请检查网络",
        icon: "none",
        duration: 3e3
      });
    } else {
      common_vendor.index.showToast({
        title: "网络已恢复",
        icon: "success",
        duration: 1500
      });
    }
  });
};
exports.initNetworkListener = initNetworkListener;
//# sourceMappingURL=../../.sourcemap/mp-weixin/utils/network.js.map
