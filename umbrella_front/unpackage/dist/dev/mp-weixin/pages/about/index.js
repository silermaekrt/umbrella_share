"use strict";
const common_vendor = require("../../common/vendor.js");
const common_assets = require("../../common/assets.js");
const _sfc_main = {
  __name: "index",
  setup(__props) {
    const openProtocol = (type) => {
      if (type === "service") {
        common_vendor.index.showModal({
          title: "服务协议",
          content: "服务协议内容...",
          showCancel: false
        });
      } else {
        common_vendor.index.showModal({
          title: "隐私政策",
          content: "隐私政策内容...",
          showCancel: false
        });
      }
    };
    return (_ctx, _cache) => {
      return {
        a: common_assets._imports_0,
        b: common_vendor.o(($event) => openProtocol("service")),
        c: common_vendor.o(($event) => openProtocol("privacy"))
      };
    };
  }
};
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-415a4f9d"]]);
wx.createPage(MiniProgramPage);
//# sourceMappingURL=../../../.sourcemap/mp-weixin/pages/about/index.js.map
