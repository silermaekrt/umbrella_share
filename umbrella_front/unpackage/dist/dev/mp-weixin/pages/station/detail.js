"use strict";
const common_vendor = require("../../common/vendor.js");
const api_station = require("../../api/station.js");
const api_borrow = require("../../api/borrow.js");
const utils_loading = require("../../utils/loading.js");
const _sfc_main = {
  __name: "detail",
  setup(__props) {
    const stationId = common_vendor.ref(null);
    const station = common_vendor.ref(null);
    const umbrellas = common_vendor.ref([]);
    const markers = common_vendor.computed(() => {
      if (!station.value)
        return [];
      return [{
        id: station.value.station_id,
        latitude: station.value.latitude,
        longitude: station.value.longitude,
        iconPath: "/static/marker.png",
        width: 40,
        height: 40
      }];
    });
    const loadData = async () => {
      try {
        const [detail, umbrellaList] = await Promise.all([
          api_station.getStationDetail(stationId.value),
          api_station.getStationUmbrellas(stationId.value, 1, 50)
        ]);
        station.value = detail;
        umbrellas.value = umbrellaList.list || [];
        common_vendor.index.setNavigationBarTitle({
          title: detail.name
        });
      } catch (error) {
        utils_loading.showError(error);
      }
    };
    const selectUmbrella = async (item) => {
      utils_loading.showLoading("检查中...");
      try {
        const checkResult = await api_borrow.checkBorrow();
        if (checkResult.can_borrow) {
          utils_loading.hideLoading();
          common_vendor.index.navigateTo({
            url: `/pages/borrow/confirm?umbrella_code=${item.code}&station_id=${stationId.value}&station_name=${station.value.name}`
          });
        } else {
          utils_loading.hideLoading();
          const reasons = checkResult.reasons || [];
          common_vendor.index.showModal({
            title: "暂不可借伞",
            content: reasons.length > 0 ? reasons.join("\n") : "暂时无法借伞，请稍后重试",
            showCancel: false,
            confirmText: "知道了"
          });
        }
      } catch (error) {
        utils_loading.hideLoading();
        utils_loading.showError(error);
      }
    };
    const goToBorrow = async () => {
      utils_loading.showLoading("检查中...");
      try {
        const checkResult = await api_borrow.checkBorrow();
        if (checkResult.can_borrow) {
          utils_loading.hideLoading();
          common_vendor.index.navigateTo({ url: "/pages/borrow/scan" });
        } else {
          utils_loading.hideLoading();
          const reasons = checkResult.reasons || [];
          common_vendor.index.showModal({
            title: "暂不可借伞",
            content: reasons.length > 0 ? reasons.join("\n") : "暂时无法借伞，请稍后重试",
            showCancel: false,
            confirmText: "知道了"
          });
        }
      } catch (error) {
        utils_loading.hideLoading();
        utils_loading.showError(error);
      }
    };
    common_vendor.onMounted(() => {
      const pages = getCurrentPages();
      const currentPage = pages[pages.length - 1];
      stationId.value = currentPage.options.station_id;
      loadData();
    });
    return (_ctx, _cache) => {
      return common_vendor.e({
        a: station.value
      }, station.value ? common_vendor.e({
        b: common_vendor.t(station.value.name),
        c: common_vendor.t(station.value.level),
        d: common_vendor.t(station.value.address),
        e: common_vendor.t(station.value.contact),
        f: common_vendor.t(station.value.total_umbrellas),
        g: common_vendor.t(station.value.available_umbrellas),
        h: common_vendor.t(station.value.borrowed_umbrellas),
        i: common_vendor.t(station.value.lost_umbrellas),
        j: station.value.latitude,
        k: station.value.longitude,
        l: markers.value,
        m: umbrellas.value.length > 0
      }, umbrellas.value.length > 0 ? {
        n: common_vendor.t(umbrellas.value.length),
        o: common_vendor.f(umbrellas.value, (item, k0, i0) => {
          return {
            a: common_vendor.t(item.code),
            b: common_vendor.t(item.total_rentals),
            c: item.umbrella_id,
            d: common_vendor.o(($event) => selectUmbrella(item), item.umbrella_id)
          };
        })
      } : {}, {
        p: station.value.available_umbrellas === 0 ? 1 : "",
        q: station.value.available_umbrellas === 0,
        r: common_vendor.o(goToBorrow)
      }) : {});
    };
  }
};
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-1050efbf"]]);
wx.createPage(MiniProgramPage);
//# sourceMappingURL=../../../.sourcemap/mp-weixin/pages/station/detail.js.map
