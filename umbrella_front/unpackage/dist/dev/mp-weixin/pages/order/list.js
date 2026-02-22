"use strict";
const common_vendor = require("../../common/vendor.js");
const api_order = require("../../api/order.js");
const utils_format = require("../../utils/format.js");
const utils_useLoading = require("../../utils/useLoading.js");
const _sfc_main = {
  __name: "list",
  setup(__props) {
    const { loading, run: runWithLoading } = utils_useLoading.useLoading();
    const orderList = common_vendor.ref([]);
    const currentTab = common_vendor.ref("");
    const pageNum = common_vendor.ref(1);
    const pageSize = common_vendor.ref(10);
    const loadingMore = common_vendor.ref(false);
    const hasMore = common_vendor.ref(true);
    const initialized = common_vendor.ref(false);
    const loadData = async (refresh = false) => {
      if (refresh) {
        pageNum.value = 1;
        orderList.value = [];
        hasMore.value = true;
      }
      if (!hasMore.value && !refresh)
        return;
      if (refresh) {
        await runWithLoading(async () => {
          const res = await api_order.getOrderList(pageNum.value, pageSize.value, currentTab.value);
          if (res.list && res.list.length > 0) {
            orderList.value = refresh ? res.list : [...orderList.value, ...res.list];
            hasMore.value = res.list.length >= pageSize.value;
            if (hasMore.value) {
              pageNum.value++;
            }
          } else {
            hasMore.value = false;
          }
        });
      } else {
        loadingMore.value = true;
        try {
          const res = await api_order.getOrderList(pageNum.value, pageSize.value, currentTab.value);
          if (res.list && res.list.length > 0) {
            orderList.value = refresh ? res.list : [...orderList.value, ...res.list];
            hasMore.value = res.list.length >= pageSize.value;
            if (hasMore.value) {
              pageNum.value++;
            }
          } else {
            hasMore.value = false;
          }
        } finally {
          loadingMore.value = false;
        }
      }
      initialized.value = true;
    };
    const loadMore = () => {
      if (!loadingMore.value && hasMore.value) {
        loadData(false);
      }
    };
    const switchTab = (status) => {
      currentTab.value = status;
      loadData(true);
    };
    const goToDetail = (order) => {
      common_vendor.index.navigateTo({
        url: `/pages/order/detail?order_id=${order.order_id}`
      });
    };
    common_vendor.onMounted(() => {
      loadData(true);
    });
    return (_ctx, _cache) => {
      return common_vendor.e({
        a: currentTab.value === "" ? 1 : "",
        b: common_vendor.o(($event) => switchTab("")),
        c: currentTab.value === "RENTING" ? 1 : "",
        d: common_vendor.o(($event) => switchTab("RENTING")),
        e: currentTab.value === "RETURNED" ? 1 : "",
        f: common_vendor.o(($event) => switchTab("RETURNED")),
        g: orderList.value.length > 0
      }, orderList.value.length > 0 ? {
        h: common_vendor.f(orderList.value, (item, k0, i0) => {
          return common_vendor.e({
            a: common_vendor.t(item.order_no),
            b: common_vendor.t(common_vendor.unref(utils_format.formatOrderStatus)(item.status)),
            c: common_vendor.n(item.status === "RENTING" ? "tag-renting" : "tag-returned"),
            d: common_vendor.t(item.umbrella_code),
            e: common_vendor.t(common_vendor.unref(utils_format.formatTime)(item.started_at)),
            f: common_vendor.t(item.station_borrow_name),
            g: common_vendor.t(item.station_return_name || "-"),
            h: item.status === "RETURNED"
          }, item.status === "RETURNED" ? common_vendor.e({
            i: item.is_overdue
          }, item.is_overdue ? {} : {}, {
            j: common_vendor.t(common_vendor.unref(utils_format.formatTime)(item.ended_at))
          }) : {}, {
            k: item.order_id,
            l: common_vendor.o(($event) => goToDetail(item), item.order_id)
          });
        })
      } : {}, {
        i: loadingMore.value
      }, loadingMore.value ? {} : hasMore.value && orderList.value.length > 0 ? {
        k: common_vendor.o(loadMore)
      } : {}, {
        j: hasMore.value && orderList.value.length > 0
      });
    };
  }
};
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-456ecf67"]]);
wx.createPage(MiniProgramPage);
//# sourceMappingURL=../../../.sourcemap/mp-weixin/pages/order/list.js.map
