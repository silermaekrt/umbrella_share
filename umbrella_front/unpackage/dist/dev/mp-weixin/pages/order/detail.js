"use strict";
const common_vendor = require("../../common/vendor.js");
const api_order = require("../../api/order.js");
const utils_format = require("../../utils/format.js");
const utils_loading = require("../../utils/loading.js");
const _sfc_main = {
  __name: "detail",
  setup(__props) {
    const order = common_vendor.ref(null);
    const orderId = common_vendor.ref(null);
    const refreshTimer = common_vendor.ref(null);
    common_vendor.onLoad((options) => {
      orderId.value = options.order_id;
    });
    const durationHours = common_vendor.computed(() => {
      if (!order.value)
        return 0;
      const timeStr = order.value.started_at;
      const start = new Date(timeStr.replace(" ", "T")).getTime();
      const now = Date.now();
      return ((now - start) / (1e3 * 60 * 60)).toFixed(1);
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
      try {
        const data = await api_order.getOrderDetail(orderId.value);
        common_vendor.index.__f__("log", "at pages/order/detail.vue:129", "=== 订单详情时间数据 ===");
        common_vendor.index.__f__("log", "at pages/order/detail.vue:130", "原始 started_at:", data.started_at);
        common_vendor.index.__f__("log", "at pages/order/detail.vue:131", "原始 ended_at:", data.ended_at);
        common_vendor.index.__f__("log", "at pages/order/detail.vue:132", "=========================");
        const fixTimeIfNeeded = (timeStr, fieldName) => {
          if (!timeStr || !timeStr.includes(" "))
            return timeStr;
          const timePart = timeStr.split(" ")[1];
          const hour = parseInt(timePart.split(":")[0], 10);
          if (hour >= 0 && hour <= 8) {
            common_vendor.index.__f__("warn", "at pages/order/detail.vue:144", `检测到 ${fieldName} 时间格式异常（少了8小时），自动修正`);
            const datePart = timeStr.split(" ")[0];
            const [year, month, day] = datePart.split("-").map(Number);
            const [h, min, s] = timePart.split(":").map(Number);
            const correctDate = new Date(year, month - 1, day, h + 8, min, s);
            const newYear = correctDate.getFullYear();
            const newMonth = String(correctDate.getMonth() + 1).padStart(2, "0");
            const newDay = String(correctDate.getDate()).padStart(2, "0");
            const newHour = String(correctDate.getHours()).padStart(2, "0");
            const newMin = String(correctDate.getMinutes()).padStart(2, "0");
            const newSec = String(correctDate.getSeconds()).padStart(2, "0");
            const fixedTime = `${newYear}-${newMonth}-${newDay} ${newHour}:${newMin}:${newSec}`;
            common_vendor.index.__f__("log", "at pages/order/detail.vue:159", `${fieldName} 修正后:`, fixedTime);
            return fixedTime;
          }
          return timeStr;
        };
        data.started_at = fixTimeIfNeeded(data.started_at, "started_at");
        data.ended_at = fixTimeIfNeeded(data.ended_at, "ended_at");
        order.value = data;
      } catch (error) {
        utils_loading.showError(error);
      }
    };
    common_vendor.onShow(() => {
      loadData();
    });
    const goToReturn = () => {
      common_vendor.index.navigateTo({ url: `/pages/return/index?order_id=${orderId.value}` });
    };
    common_vendor.onMounted(() => {
      loadData();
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
      } : {}) : {});
    };
  }
};
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-6b23c96c"]]);
wx.createPage(MiniProgramPage);
//# sourceMappingURL=../../../.sourcemap/mp-weixin/pages/order/detail.js.map
