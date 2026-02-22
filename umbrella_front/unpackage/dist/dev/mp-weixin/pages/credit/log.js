"use strict";
const common_vendor = require("../../common/vendor.js");
const api_credit = require("../../api/credit.js");
const api_user = require("../../api/user.js");
const utils_loading = require("../../utils/loading.js");
const utils_format = require("../../utils/format.js");
const utils_constants = require("../../utils/constants.js");
const pageSize = 20;
const _sfc_main = {
  __name: "log",
  setup(__props) {
    const filterList = utils_constants.CREDIT_FILTER_LIST;
    const logList = common_vendor.ref([]);
    const loading = common_vendor.ref(false);
    const hasMore = common_vendor.ref(true);
    const page = common_vendor.ref(1);
    const activeFilter = common_vendor.ref("");
    const creditScore = common_vendor.ref(80);
    const creditLevel = common_vendor.ref("NORMAL");
    const formattedLevel = common_vendor.computed(() => {
      return utils_format.formatCreditLevel(creditLevel.value);
    });
    const scoreColor = common_vendor.computed(() => {
      return utils_format.formatCreditScore(creditScore.value);
    });
    const loadCreditScore = async () => {
      try {
        const res = await api_user.getCredit();
        creditScore.value = res.credit_score || res.score || 80;
        creditLevel.value = res.credit_level || res.level || "NORMAL";
      } catch (error) {
        common_vendor.index.__f__("error", "at pages/credit/log.vue:123", "获取信用分失败:", error);
      }
    };
    const loadLogs = async (reset = false) => {
      if (reset) {
        page.value = 1;
        logList.value = [];
        hasMore.value = true;
      }
      if (!hasMore.value)
        return;
      loading.value = true;
      try {
        utils_loading.showLoading();
        const params = {
          page_num: page.value,
          page_size: pageSize,
          change_type: activeFilter.value
        };
        const res = await api_credit.getCreditLogs(params);
        const newLogs = res.logs || [];
        if (newLogs.length < pageSize) {
          hasMore.value = false;
        }
        logList.value = [...logList.value, ...newLogs];
        page.value++;
        if (logList.value.length > 0) {
          creditScore.value = logList.value[0].after_score;
        }
      } catch (error) {
        utils_loading.showError(error);
      } finally {
        loading.value = false;
        utils_loading.hideLoading();
      }
    };
    const changeFilter = (type) => {
      activeFilter.value = type;
      loadLogs(true);
    };
    const loadMore = () => {
      if (!loading.value && hasMore.value) {
        loadLogs();
      }
    };
    const handleLogClick = (log) => {
      if (!log.related_id)
        return;
      if (log.related_type === "REPORT") {
        common_vendor.index.navigateTo({ url: `/pages/report/detail?id=${log.related_id}` });
      } else if (log.related_type === "ORDER") {
        common_vendor.index.navigateTo({ url: `/pages/order/detail?id=${log.related_id}` });
      }
    };
    const getRelatedNo = (log) => {
      if (log.related_type === "REPORT" && log.report_no) {
        return log.report_no;
      } else if (log.related_type === "ORDER" && log.order_no) {
        return log.order_no;
      }
      return log.related_id || "";
    };
    common_vendor.onShow(() => {
      loadCreditScore();
      loadLogs(true);
    });
    return (_ctx, _cache) => {
      return common_vendor.e({
        a: common_vendor.t(creditScore.value),
        b: scoreColor.value,
        c: common_vendor.t(formattedLevel.value),
        d: activeFilter.value === "" ? 1 : "",
        e: common_vendor.o(($event) => changeFilter("")),
        f: common_vendor.f(common_vendor.unref(filterList), (filter, k0, i0) => {
          return {
            a: common_vendor.t(filter.label),
            b: filter.type,
            c: activeFilter.value === filter.type ? 1 : "",
            d: common_vendor.o(($event) => changeFilter(filter.type), filter.type)
          };
        }),
        g: common_vendor.f(logList.value, (log, k0, i0) => {
          return common_vendor.e({
            a: common_vendor.t(common_vendor.unref(utils_format.formatTime)(log.created_at)),
            b: common_vendor.t(common_vendor.unref(utils_format.formatCreditChangeType)(log.change_type)),
            c: common_vendor.t(log.change_amount > 0 ? "+" : ""),
            d: common_vendor.t(log.change_amount),
            e: common_vendor.n(log.change_amount > 0 ? "plus" : "minus"),
            f: common_vendor.t(log.after_score),
            g: log.related_id
          }, log.related_id ? {
            h: common_vendor.t(common_vendor.unref(utils_format.formatRelatedType)(log.related_type)),
            i: common_vendor.t(getRelatedNo(log))
          } : {}, {
            j: log.id,
            k: common_vendor.o(($event) => handleLogClick(log), log.id)
          });
        }),
        h: loading.value
      }, loading.value ? {} : {}, {
        i: !loading.value && logList.value.length === 0
      }, !loading.value && logList.value.length === 0 ? {} : {}, {
        j: !loading.value && hasMore.value
      }, !loading.value && hasMore.value ? {
        k: common_vendor.o(loadMore)
      } : {});
    };
  }
};
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-174dfb81"]]);
wx.createPage(MiniProgramPage);
//# sourceMappingURL=../../../.sourcemap/mp-weixin/pages/credit/log.js.map
