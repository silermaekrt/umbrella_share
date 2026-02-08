"use strict";
const common_vendor = require("../../common/vendor.js");
const api_borrow = require("../../api/borrow.js");
const api_user = require("../../api/user.js");
const utils_format = require("../../utils/format.js");
const utils_loading = require("../../utils/loading.js");
const _sfc_main = {
  __name: "confirm",
  setup(__props) {
    const loading = common_vendor.ref(false);
    const umbrellaCode = common_vendor.ref("");
    const stationId = common_vendor.ref(null);
    const stationName = common_vendor.ref("");
    const userCredit = common_vendor.ref({ credit_score: 80, credit_level: "NORMAL" });
    const creditColor = common_vendor.computed(() => {
      return utils_format.getCreditLevelColor(userCredit.value.credit_level);
    });
    common_vendor.onMounted(() => {
      const pages = getCurrentPages();
      const currentPage = pages[pages.length - 1];
      const options = currentPage.options;
      umbrellaCode.value = options.umbrella_code || "";
      stationId.value = options.station_id || null;
      stationName.value = options.station_name || "";
      loadCredit();
    });
    const loadCredit = async () => {
      try {
        const credit = await api_user.getCredit();
        userCredit.value = credit;
      } catch (error) {
        common_vendor.index.__f__("error", "at pages/borrow/confirm.vue:96", "获取信用信息失败", error);
      }
    };
    const handleConfirm = async () => {
      if (!umbrellaCode.value || !stationId.value) {
        common_vendor.index.showToast({ title: "参数错误", icon: "none" });
        return;
      }
      loading.value = true;
      try {
        const order = await api_borrow.createBorrowOrder(umbrellaCode.value, stationId.value);
        common_vendor.index.showToast({ title: "借伞成功", icon: "success" });
        setTimeout(() => {
          common_vendor.index.navigateTo({
            url: `/pages/order/detail?order_id=${order.order_id}`
          });
        }, 1500);
      } catch (error) {
        utils_loading.showError(error);
      } finally {
        loading.value = false;
      }
    };
    return (_ctx, _cache) => {
      return {
        a: common_vendor.t(umbrellaCode.value),
        b: common_vendor.t(stationName.value),
        c: common_vendor.t(userCredit.value.credit_score),
        d: creditColor.value,
        e: common_vendor.t(common_vendor.unref(utils_format.formatCreditLevel)(userCredit.value.credit_level)),
        f: common_vendor.o(handleConfirm),
        g: loading.value
      };
    };
  }
};
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-09d19108"]]);
wx.createPage(MiniProgramPage);
//# sourceMappingURL=../../../.sourcemap/mp-weixin/pages/borrow/confirm.js.map
