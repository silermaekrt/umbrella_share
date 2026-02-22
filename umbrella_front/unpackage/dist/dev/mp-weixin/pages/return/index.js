"use strict";
const common_vendor = require("../../common/vendor.js");
const api_return = require("../../api/return.js");
const api_station = require("../../api/station.js");
const utils_format = require("../../utils/format.js");
const utils_useLoading = require("../../utils/useLoading.js");
const _sfc_main = {
  __name: "index",
  setup(__props) {
    const { loading, run: runWithLoading, runWithoutLoading } = utils_useLoading.useLoading({ autoLoading: false });
    const nearbyStations = common_vendor.ref([]);
    const otherStations = common_vendor.ref([]);
    const selectedStation = common_vendor.ref(null);
    const showResult = common_vendor.ref(false);
    const returnResult = common_vendor.ref(null);
    const orderId = common_vendor.ref(null);
    const pageScrollEnabled = common_vendor.ref(true);
    const updateScrollEnabled = (enabled) => {
      pageScrollEnabled.value = enabled;
      if (typeof common_vendor.index.pageScrollTo === "function") {
        common_vendor.index.pageScrollTo({
          scrollTop: 0,
          duration: 0
        });
      }
    };
    const nearestStation = common_vendor.computed(() => {
      const allStations = [...nearbyStations.value, ...otherStations.value];
      common_vendor.index.__f__("log", "at pages/return/index.vue:187", "所有站点:", allStations);
      if (allStations.length === 0)
        return null;
      const result = allStations.reduce((nearest, current) => {
        return current.distance < nearest.distance ? current : nearest;
      }, allStations[0]);
      common_vendor.index.__f__("log", "at pages/return/index.vue:192", "最近站点:", result);
      return result;
    });
    const loadData = async () => {
      const pages = getCurrentPages();
      const currentPage = pages[pages.length - 1];
      orderId.value = currentPage.options.order_id;
      if (!orderId.value) {
        common_vendor.index.showModal({
          title: "错误",
          content: "订单信息不存在，请从订单列表进入还伞页面",
          showCancel: false,
          confirmText: "返回订单",
          success: (res) => {
            if (res.confirm) {
              common_vendor.index.navigateBack({ fail: () => {
                common_vendor.index.switchTab({ url: "/pages/order/list" });
              } });
            }
          }
        });
        return;
      }
      await runWithoutLoading(async () => {
        const location = await common_vendor.index.getLocation({ type: "wgs84" });
        common_vendor.index.__f__("log", "at pages/return/index.vue:223", "用户位置:", location.latitude, location.longitude);
        const stations = await api_station.getNearbyStations(location.latitude, location.longitude, 3e3, 1, 20);
        common_vendor.index.__f__("log", "at pages/return/index.vue:227", "附近站点:", stations);
        nearbyStations.value = stations.list || [];
        if (nearbyStations.value.length === 0) {
          common_vendor.index.__f__("log", "at pages/return/index.vue:233", "3公里内无站点，尝试获取更远范围...");
          const farStations = await api_station.getNearbyStations(location.latitude, location.longitude, 2e4, 1, 20);
          common_vendor.index.__f__("log", "at pages/return/index.vue:235", "20公里内站点:", farStations);
          nearbyStations.value = farStations.list || [];
        }
        if (nearbyStations.value.length === 0) {
          common_vendor.index.showToast({
            title: "暂无可用还伞站点",
            icon: "none",
            duration: 3e3
          });
        }
      });
    };
    const selectStation = (station) => {
      selectedStation.value = station;
    };
    const handleReturn = async () => {
      if (!orderId.value || !selectedStation.value)
        return;
      await runWithLoading(async () => {
        await api_return.returnUmbrella(orderId.value, selectedStation.value.station_id);
      }, "还伞中...");
      common_vendor.index.showToast({
        title: "还伞成功",
        icon: "success",
        duration: 2e3
      });
      setTimeout(() => {
        common_vendor.index.reLaunch({ url: "/pages/order/list" });
      }, 2e3);
    };
    const closeResult = () => {
      showResult.value = false;
      updateScrollEnabled(true);
    };
    const completeReturn = () => {
      showResult.value = false;
      updateScrollEnabled(true);
      common_vendor.index.reLaunch({ url: "/pages/order/list" });
    };
    common_vendor.onMounted(() => {
      loadData();
    });
    return (_ctx, _cache) => {
      return common_vendor.e({
        a: nearestStation.value
      }, nearestStation.value ? {
        b: common_vendor.t(nearestStation.value.name),
        c: common_vendor.t(common_vendor.unref(utils_format.formatDistance)(nearestStation.value.distance)),
        d: common_vendor.t(nearestStation.value.available_umbrellas)
      } : {}, {
        e: selectedStation.value
      }, selectedStation.value ? {
        f: common_vendor.t(selectedStation.value.name),
        g: common_vendor.t(common_vendor.unref(utils_format.formatDistance)(selectedStation.value.distance)),
        h: common_vendor.t(selectedStation.value.available_umbrellas)
      } : {}, {
        i: common_vendor.f(nearbyStations.value, (item, k0, i0) => {
          return common_vendor.e({
            a: common_vendor.t(item.name),
            b: common_vendor.t(item.address),
            c: common_vendor.t(common_vendor.unref(utils_format.formatDistance)(item.distance)),
            d: common_vendor.t(item.available_umbrellas),
            e: selectedStation.value && selectedStation.value.station_id === item.station_id
          }, selectedStation.value && selectedStation.value.station_id === item.station_id ? {} : {}, {
            f: item.station_id,
            g: common_vendor.o(($event) => selectStation(item), item.station_id),
            h: selectedStation.value && selectedStation.value.station_id === item.station_id ? 1 : ""
          });
        }),
        j: nearbyStations.value.length === 0
      }, nearbyStations.value.length === 0 ? {} : {}, {
        k: otherStations.value.length > 0
      }, otherStations.value.length > 0 ? {
        l: common_vendor.f(otherStations.value, (item, k0, i0) => {
          return {
            a: common_vendor.t(item.name),
            b: common_vendor.t(common_vendor.unref(utils_format.formatDistance)(item.distance)),
            c: common_vendor.t(item.available_umbrellas),
            d: item.station_id,
            e: common_vendor.o(($event) => selectStation(item), item.station_id)
          };
        })
      } : {}, {
        m: selectedStation.value ? 1 : "",
        n: !selectedStation.value ? 1 : "",
        o: common_vendor.o(handleReturn),
        p: common_vendor.unref(loading),
        q: !selectedStation.value || common_vendor.unref(loading),
        r: showResult.value
      }, showResult.value ? {
        s: common_vendor.o(closeResult),
        t: common_vendor.t(returnResult.value.station_return_name),
        v: common_vendor.t(common_vendor.unref(utils_format.formatTime)(returnResult.value.ended_at)),
        w: common_vendor.t(returnResult.value.duration_hours),
        x: common_vendor.t(returnResult.value.is_overdue ? "是" : "否"),
        y: returnResult.value.is_overdue ? 1 : "",
        z: common_vendor.t(returnResult.value.credit_change >= 0 ? "+" : ""),
        A: common_vendor.t(returnResult.value.credit_change),
        B: common_vendor.n(returnResult.value.credit_change >= 0 ? "text-success" : "text-warning"),
        C: common_vendor.t(returnResult.value.credit_score_after),
        D: common_vendor.o(completeReturn)
      } : {}, {
        E: pageScrollEnabled.value
      });
    };
  }
};
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-6d22bdf8"]]);
wx.createPage(MiniProgramPage);
//# sourceMappingURL=../../../.sourcemap/mp-weixin/pages/return/index.js.map
