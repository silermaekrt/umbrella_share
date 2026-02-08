"use strict";
const common_vendor = require("../../common/vendor.js");
const api_station = require("../../api/station.js");
const api_order = require("../../api/order.js");
const api_borrow = require("../../api/borrow.js");
const utils_format = require("../../utils/format.js");
const utils_loading = require("../../utils/loading.js");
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
        common_vendor.index.__f__("log", "at pages/index/index.vue:63", "开始获取位置...");
        const location = await common_vendor.index.getLocation({ type: "wgs84" });
        common_vendor.index.__f__("log", "at pages/index/index.vue:65", "位置获取成功:", location);
        latitude.value = location.latitude;
        longitude.value = location.longitude;
        common_vendor.index.__f__("log", "at pages/index/index.vue:68", `当前坐标: ${latitude.value}, ${longitude.value}`);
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
        common_vendor.index.__f__("log", "at pages/index/index.vue:103", "=== getCurrentOrder API 返回 ===");
        common_vendor.index.__f__("log", "at pages/index/index.vue:104", "orderRes:", orderRes);
        common_vendor.index.__f__("log", "at pages/index/index.vue:105", "orderRes 类型:", typeof orderRes);
        common_vendor.index.__f__("log", "at pages/index/index.vue:106", "orderRes.order_id:", orderRes && orderRes.order_id);
        common_vendor.index.__f__("log", "at pages/index/index.vue:107", "==============================");
        hasOrder.value = !!(orderRes && orderRes.order_id);
        currentOrder.value = orderRes;
      } catch (error) {
        common_vendor.index.__f__("error", "at pages/index/index.vue:113", "定位失败:", error);
        common_vendor.index.showModal({
          title: "定位失败",
          content: `错误信息: ${error.errMsg || error.message || "未知错误"}

请检查：
1. 微信开发者工具是否开启位置模拟
2. 手机是否授予位置权限`,
          showCancel: false,
          confirmText: "知道了"
        });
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
    const handleAction = async () => {
      if (hasOrder.value) {
        if (currentOrder.value && currentOrder.value.order_id) {
          common_vendor.index.navigateTo({ url: `/pages/return/index?order_id=${currentOrder.value.order_id}` });
        } else {
          common_vendor.index.showToast({ title: "订单信息获取失败", icon: "none" });
        }
      } else {
        utils_loading.showLoading("检查中...");
        try {
          const checkResult = await api_borrow.checkBorrow();
          if (checkResult.user_credit) {
            userCredit.value = utils_format.formatCreditInfo(checkResult.user_credit);
          }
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
