"use strict";
const common_vendor = require("../../common/vendor.js");
const api_station = require("../../api/station.js");
const api_order = require("../../api/order.js");
const utils_format = require("../../utils/format.js");
const utils_borrow = require("../../utils/borrow.js");
const _sfc_main = {
  __name: "index",
  setup(__props) {
    const latitude = common_vendor.ref(39.9042);
    const longitude = common_vendor.ref(116.407414);
    const markers = common_vendor.ref([]);
    const stationList = common_vendor.ref([]);
    const hasOrder = common_vendor.ref(false);
    const currentOrder = common_vendor.ref(null);
    const userCredit = common_vendor.ref({ credit_score: 80, credit_level: "NORMAL" });
    const isRefreshing = common_vendor.ref(false);
    const loadData = async () => {
      try {
        common_vendor.index.__f__("log", "at pages/index/index.vue:62", "开始获取位置...");
        let location;
        try {
          location = await common_vendor.index.getLocation({ type: "wgs84" });
        } catch (locationError) {
          const errMsg = (locationError == null ? void 0 : locationError.errMsg) || "";
          if (errMsg.includes("auth deny") || errMsg.includes("permission")) {
            common_vendor.index.showModal({
              title: "需要位置权限",
              content: "请在设置中开启位置权限，以获取附近的站点信息",
              confirmText: "去设置",
              cancelText: "取消",
              success: (res) => {
                if (res.confirm) {
                  common_vendor.index.openSetting();
                }
              }
            });
            return;
          }
          common_vendor.index.__f__("log", "at pages/index/index.vue:87", "位置获取失败，使用默认位置:", locationError);
          location = {
            latitude: latitude.value,
            longitude: longitude.value
          };
        }
        common_vendor.index.__f__("log", "at pages/index/index.vue:94", "位置获取成功:", location);
        latitude.value = location.latitude;
        longitude.value = location.longitude;
        common_vendor.index.__f__("log", "at pages/index/index.vue:97", `当前坐标: ${latitude.value}, ${longitude.value}`);
        const mapCtx = common_vendor.index.createMapContext("map");
        if (mapCtx) {
          mapCtx.moveToLocation();
        }
        const stationRes = await api_station.getNearbyStations(
          latitude.value,
          longitude.value,
          2e4,
          1,
          10
        );
        stationList.value = stationRes.list;
        markers.value = stationRes.list.map((item) => ({
          id: item.station_id,
          latitude: item.latitude,
          longitude: item.longitude,
          // 根据站点状态选择图标：有伞用绿色，无伞用灰色
          iconPath: item.available_umbrellas > 0 ? "/static/marker-available.png" : "/static/marker-empty.png",
          width: 36,
          height: 36,
          callout: {
            content: `${item.name}
可借: ${item.available_umbrellas}`,
            padding: 10,
            borderRadius: 8,
            display: "ALWAYS"
          }
        }));
        const orderRes = await api_order.getCurrentOrder();
        common_vendor.index.__f__("log", "at pages/index/index.vue:132", "=== getCurrentOrder API 返回 ===");
        common_vendor.index.__f__("log", "at pages/index/index.vue:133", "orderRes:", orderRes);
        common_vendor.index.__f__("log", "at pages/index/index.vue:134", "orderRes 类型:", typeof orderRes);
        common_vendor.index.__f__("log", "at pages/index/index.vue:135", "orderRes.order_id:", orderRes && orderRes.order_id);
        common_vendor.index.__f__("log", "at pages/index/index.vue:136", "==============================");
        if (orderRes && orderRes.order_id) {
          hasOrder.value = true;
          currentOrder.value = orderRes;
        } else {
          hasOrder.value = false;
          currentOrder.value = null;
        }
      } catch (error) {
        if (error && error.isTokenExpired) {
          common_vendor.index.__f__("log", "at pages/index/index.vue:150", "Token 已过期，等待用户重新登录");
        } else {
          common_vendor.index.__f__("error", "at pages/index/index.vue:153", "获取订单失败:", error);
          common_vendor.index.showModal({
            title: "获取订单失败",
            content: `错误信息: ${error.errMsg || error.message || "未知错误"}`,
            showCancel: false,
            confirmText: "知道了"
          });
        }
      }
    };
    const handlePullDownRefresh = async () => {
      isRefreshing.value = true;
      try {
        await loadData();
      } finally {
        isRefreshing.value = false;
        common_vendor.index.stopPullDownRefresh();
      }
    };
    common_vendor.onShow(() => {
      loadData();
    });
    common_vendor.onPullDownRefresh(() => {
      handlePullDownRefresh();
    });
    const handleAction = () => {
      if (hasOrder.value) {
        if (currentOrder.value && currentOrder.value.order_id) {
          common_vendor.index.navigateTo({ url: `/pages/return/index?order_id=${currentOrder.value.order_id}` });
        } else {
          common_vendor.index.showToast({ title: "订单信息获取失败", icon: "none" });
        }
      } else {
        utils_borrow.checkBorrowEligibility({
          userCreditRef: userCredit,
          options: {
            showLoading: true,
            navigateToScan: true
          }
        });
      }
    };
    const goToStation = (item) => {
      common_vendor.index.navigateTo({
        url: `/pages/station/detail?station_id=${item.station_id}`
      });
    };
    const onMarkerTap = (e) => {
      const markerId = e.detail.markerId;
      const station = stationList.value.find((s) => s.station_id === markerId);
      if (station) {
        goToStation(station);
      }
    };
    common_vendor.onMounted(() => {
      loadData();
    });
    return (_ctx, _cache) => {
      return common_vendor.e({
        a: latitude.value,
        b: longitude.value,
        c: markers.value,
        d: common_vendor.o(onMarkerTap),
        e: stationList.value.length > 0
      }, stationList.value.length > 0 ? {
        f: common_vendor.f(stationList.value, (item, k0, i0) => {
          return {
            a: common_vendor.t(item.name),
            b: common_vendor.t(common_vendor.unref(utils_format.formatDistance)(item.distance)),
            c: common_vendor.t(item.available_umbrellas),
            d: item.station_id,
            e: common_vendor.o(($event) => goToStation(item), item.station_id)
          };
        })
      } : {}, {
        g: common_vendor.t(hasOrder.value ? "去还伞" : "去借伞"),
        h: common_vendor.n(hasOrder.value ? "return-btn" : "borrow-btn"),
        i: common_vendor.o(handleAction)
      });
    };
  }
};
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-1cf27b2a"]]);
wx.createPage(MiniProgramPage);
//# sourceMappingURL=../../../.sourcemap/mp-weixin/pages/index/index.js.map
