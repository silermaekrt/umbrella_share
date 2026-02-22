"use strict";
const common_vendor = require("../../common/vendor.js");
const api_order = require("../../api/order.js");
const utils_format = require("../../utils/format.js");
const utils_useLoading = require("../../utils/useLoading.js");
const _sfc_main = {
  __name: "detail",
  setup(__props) {
    const { loading, run } = utils_useLoading.useLoading();
    const order = common_vendor.ref(null);
    const orderId = common_vendor.ref(null);
    const refreshTimer = common_vendor.ref(null);
    common_vendor.onLoad((options) => {
      orderId.value = options.id || options.order_id;
      loadData();
    });
    const durationHours = common_vendor.computed(() => {
      if (!order.value)
        return 0;
      return utils_format.calculateDurationHours(order.value.started_at);
    });
    const getCreditChange = common_vendor.computed(() => {
      if (!order.value)
        return 0;
      if (order.value.is_overdue) {
        return order.value.overdue_hours > 24 ? -20 : -5;
      }
      return 1;
    });
    const loadData = async () => {
      if (!orderId.value) {
        common_vendor.index.__f__("error", "at pages/order/detail.vue:122", "orderId 为空，无法获取订单详情");
        return;
      }
      await run(async () => {
        const data = await api_order.getOrderDetail(orderId.value);
        common_vendor.index.__f__("log", "at pages/order/detail.vue:130", "=== 订单详情时间数据 ===");
        common_vendor.index.__f__("log", "at pages/order/detail.vue:131", "原始 started_at:", data.started_at);
        common_vendor.index.__f__("log", "at pages/order/detail.vue:132", "原始 ended_at:", data.ended_at);
        common_vendor.index.__f__("log", "at pages/order/detail.vue:133", "=========================");
        order.value = data;
      });
    };
    common_vendor.onShow(() => {
    });
    const goToReturn = () => {
      common_vendor.index.navigateTo({ url: `/pages/return/index?order_id=${orderId.value}` });
    };
    common_vendor.onMounted(() => {
      refreshTimer.value = setInterval(() => {
        if (order.value && order.value.status === "RENTING") {
          order.value = { ...order.value };
        }
      }, 6e4);
    });
    common_vendor.onUnmounted(() => {
      if (refreshTimer.value) {
        clearInterval(refreshTimer.value);
        refreshTimer.value = null;
      }
    });
    return (_ctx, _cache) => {
      var _a, _b;
      return common_vendor.e({
        a: order.value
      }, order.value ? common_vendor.e({
        b: common_vendor.t(common_vendor.unref(utils_format.formatOrderStatus)(order.value.status)),
        c: common_vendor.n(order.value.status === "RENTING" ? "header-renting" : "header-returned"),
        d: common_vendor.t(((_a = order.value.umbrella) == null ? void 0 : _a.code) || "-"),
        e: common_vendor.t(((_b = order.value.umbrella) == null ? void 0 : _b.total_rentals) || 0),
        f: common_vendor.t(order.value.borrow_station.name),
        g: common_vendor.t(common_vendor.unref(utils_format.formatTime)(order.value.started_at)),
        h: order.value.status === "RENTING"
      }, order.value.status === "RENTING" ? {
        i: common_vendor.t(durationHours.value)
      } : {}, {
        j: order.value.status === "RETURNED"
      }, order.value.status === "RETURNED" ? {
        k: common_vendor.t(order.value.return_station.name),
        l: common_vendor.t(common_vendor.unref(utils_format.formatTime)(order.value.ended_at)),
        m: common_vendor.t(order.value.duration_hours)
      } : {}, {
        n: order.value.status === "RETURNED"
      }, order.value.status === "RETURNED" ? common_vendor.e({
        o: common_vendor.t(order.value.is_overdue ? "是" : "否"),
        p: order.value.is_overdue ? 1 : "",
        q: order.value.is_overdue
      }, order.value.is_overdue ? {
        r: common_vendor.t(order.value.overdue_hours)
      } : {}, {
        s: common_vendor.t(getCreditChange.value >= 0 ? "+" : ""),
        t: common_vendor.t(getCreditChange.value),
        v: common_vendor.n(getCreditChange.value >= 0 ? "text-success" : "text-warning")
      }) : {}, {
        w: order.value.status === "RENTING"
      }, order.value.status === "RENTING" ? {
        x: common_vendor.o(goToReturn)
      } : {}) : {}, {
        y: common_vendor.unref(loading)
      }, common_vendor.unref(loading) ? {} : {});
    };
  }
};
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-6b23c96c"]]);
wx.createPage(MiniProgramPage);
//# sourceMappingURL=../../../.sourcemap/mp-weixin/pages/order/detail.js.map
