"use strict";
Object.defineProperty(exports, Symbol.toStringTag, { value: "Module" });
const common_vendor = require("./common/vendor.js");
const utils_network = require("./utils/network.js");
if (!Math) {
  "./pages/login/login.js";
  "./pages/index/index.js";
  "./pages/borrow/scan.js";
  "./pages/borrow/confirm.js";
  "./pages/return/index.js";
  "./pages/order/list.js";
  "./pages/order/detail.js";
  "./pages/profile/index.js";
  "./pages/station/detail.js";
  "./pages/help/index.js";
  "./pages/about/index.js";
}
const _sfc_main = {
  onLaunch: function() {
    common_vendor.index.__f__("log", "at App.vue:4", "App Launch");
  },
  onShow: function() {
    common_vendor.index.__f__("log", "at App.vue:7", "App Show");
  },
  onHide: function() {
    common_vendor.index.__f__("log", "at App.vue:10", "App Hide");
  }
};
function createApp() {
  const app = common_vendor.createSSRApp(_sfc_main);
  if (typeof common_vendor.index !== "undefined") {
    utils_network.initNetworkListener();
  }
  return {
    app
  };
}
createApp().app.mount("#app");
exports.createApp = createApp;
//# sourceMappingURL=../.sourcemap/mp-weixin/app.js.map
