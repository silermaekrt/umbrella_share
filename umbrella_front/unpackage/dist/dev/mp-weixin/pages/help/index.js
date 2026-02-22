"use strict";
const common_vendor = require("../../common/vendor.js");
const _sfc_main = {
  __name: "index",
  setup(__props) {
    const expandedFaq = common_vendor.ref(null);
    const toggleFaq = (index) => {
      if (expandedFaq.value === index) {
        expandedFaq.value = null;
      } else {
        expandedFaq.value = index;
      }
    };
    return (_ctx, _cache) => {
      return common_vendor.e({
        a: expandedFaq.value === 1 ? 1 : "",
        b: common_vendor.o(($event) => toggleFaq(1)),
        c: expandedFaq.value === 1
      }, expandedFaq.value === 1 ? {} : {}, {
        d: expandedFaq.value === 2 ? 1 : "",
        e: common_vendor.o(($event) => toggleFaq(2)),
        f: expandedFaq.value === 2
      }, expandedFaq.value === 2 ? {} : {}, {
        g: expandedFaq.value === 3 ? 1 : "",
        h: common_vendor.o(($event) => toggleFaq(3)),
        i: expandedFaq.value === 3
      }, expandedFaq.value === 3 ? {} : {}, {
        j: expandedFaq.value === 4 ? 1 : "",
        k: common_vendor.o(($event) => toggleFaq(4)),
        l: expandedFaq.value === 4
      }, expandedFaq.value === 4 ? {} : {});
    };
  }
};
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-e6af2099"]]);
wx.createPage(MiniProgramPage);
//# sourceMappingURL=../../../.sourcemap/mp-weixin/pages/help/index.js.map
