"use strict";
const common_vendor = require("../../common/vendor.js");
const api_umbrella = require("../../api/umbrella.js");
const utils_format = require("../../utils/format.js");
const utils_loading = require("../../utils/loading.js");
const _sfc_main = {
  __name: "scan",
  setup(__props) {
    const loading = common_vendor.ref(false);
    const umbrellaInfo = common_vendor.ref(null);
    const stationId = common_vendor.ref(null);
    const handleScan = async () => {
      try {
        const scanRes = await common_vendor.index.scanCode({ type: "qrCode" });
        if (scanRes.errMsg === "scanCode:ok") {
          await processScanResult(scanRes.result);
        }
      } catch (error) {
        common_vendor.index.showToast({ title: "扫描失败", icon: "none" });
      }
    };
    const processScanResult = async (code) => {
      utils_loading.showLoading("查询中...");
      try {
        const res = await api_umbrella.scanUmbrella(code);
        umbrellaInfo.value = res;
        if (res.station) {
          stationId.value = res.station.station_id;
        }
      } catch (error) {
        utils_loading.showError(error);
      } finally {
        utils_loading.hideLoading();
      }
    };
    const confirmBorrow = async () => {
      if (!umbrellaInfo.value || !umbrellaInfo.value.can_borrow)
        return;
      common_vendor.index.navigateTo({
        // 后端返回 code 字段，需展平为 umbrella_code 用于页面跳转
        url: `/pages/borrow/confirm?umbrella_code=${umbrellaInfo.value.code}&station_id=${stationId.value}&station_name=${umbrellaInfo.value.station.name}`
      });
    };
    return (_ctx, _cache) => {
      return common_vendor.e({
        a: common_vendor.o(handleScan),
        b: umbrellaInfo.value
      }, umbrellaInfo.value ? common_vendor.e({
        c: common_vendor.t(umbrellaInfo.value.can_borrow ? "可借" : "不可借"),
        d: common_vendor.n(umbrellaInfo.value.can_borrow ? "tag-success" : "tag-error"),
        e: common_vendor.t(umbrellaInfo.value.code),
        f: common_vendor.t(common_vendor.unref(utils_format.formatUmbrellaStatus)(umbrellaInfo.value.status)),
        g: common_vendor.t(umbrellaInfo.value.station.name),
        h: common_vendor.t(umbrellaInfo.value.total_rentals),
        i: !umbrellaInfo.value.can_borrow
      }, !umbrellaInfo.value.can_borrow ? {
        j: common_vendor.t(umbrellaInfo.value.unavailable_reason)
      } : {}) : {}, {
        k: umbrellaInfo.value && umbrellaInfo.value.can_borrow
      }, umbrellaInfo.value && umbrellaInfo.value.can_borrow ? {
        l: common_vendor.o(confirmBorrow),
        m: loading.value
      } : umbrellaInfo.value ? {
        o: common_vendor.o(handleScan)
      } : {}, {
        n: umbrellaInfo.value
      });
    };
  }
};
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-7cab09aa"]]);
wx.createPage(MiniProgramPage);
//# sourceMappingURL=../../../.sourcemap/mp-weixin/pages/borrow/scan.js.map
