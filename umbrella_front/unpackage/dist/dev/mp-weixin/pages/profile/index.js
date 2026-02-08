"use strict";
const common_vendor = require("../../common/vendor.js");
const api_user = require("../../api/user.js");
const utils_format = require("../../utils/format.js");
const utils_auth = require("../../utils/auth.js");
const utils_request = require("../../utils/request.js");
const utils_loading = require("../../utils/loading.js");
const _sfc_main = {
  __name: "index",
  setup(__props) {
    const userInfo = common_vendor.ref({
      id: null,
      nickname: "",
      avatar: "",
      credit_score: 80,
      credit_level: "NORMAL",
      // 保持原始英文值
      total_rentals: 0,
      total_returns: 0,
      consecutive_returns: 0
    });
    const creditColor = common_vendor.computed(() => {
      return utils_format.getCreditLevelColor(userInfo.value.credit_level);
    });
    const formattedCreditLevel = common_vendor.computed(() => {
      return utils_format.formatCreditLevel(userInfo.value.credit_level);
    });
    const loadData = async () => {
      try {
        const [profile, credit] = await Promise.all([
          api_user.getProfile(),
          api_user.getCredit()
        ]);
        userInfo.value = {
          ...profile,
          // credit_level 保持英文枚举值不变，用于计算颜色
          credit_score: credit.credit_score || profile.credit_score,
          credit_level: credit.credit_level || profile.credit_level || "NORMAL"
        };
      } catch (error) {
        const storedUserInfo = common_vendor.index.getStorageSync(utils_request.USER_INFO_KEY);
        if (storedUserInfo) {
          userInfo.value = storedUserInfo;
        }
        utils_loading.showError(error);
      }
    };
    const tabBarPages = [
      "/pages/index/index",
      "/pages/order/list",
      "/pages/profile/index"
    ];
    const goToPage = (url) => {
      const isTabBar = tabBarPages.some((page) => url.startsWith(page));
      if (isTabBar) {
        common_vendor.index.switchTab({ url });
      } else {
        common_vendor.index.navigateTo({ url });
      }
    };
    const handleLogout = () => {
      utils_auth.logout(true);
    };
    common_vendor.onMounted(() => {
      loadData();
    });
    common_vendor.onShow(() => {
      loadData();
    });
    return (_ctx, _cache) => {
      return common_vendor.e({
        a: userInfo.value.avatar || "/static/default-avatar.png",
        b: common_vendor.t(userInfo.value.nickname || "用户"),
        c: userInfo.value.id
      }, userInfo.value.id ? {
        d: common_vendor.t(userInfo.value.id)
      } : {}, {
        e: common_vendor.t(userInfo.value.credit_score),
        f: creditColor.value,
        g: common_vendor.t(formattedCreditLevel.value),
        h: creditColor.value,
        i: `${Math.min(userInfo.value.credit_score / 150 * 100, 100)}%`,
        j: creditColor.value,
        k: common_vendor.t(userInfo.value.total_rentals || 0),
        l: common_vendor.t(userInfo.value.total_returns || 0),
        m: common_vendor.t(userInfo.value.consecutive_returns || 0),
        n: common_vendor.o(($event) => goToPage("/pages/order/list")),
        o: common_vendor.o(($event) => goToPage("/pages/help/index")),
        p: common_vendor.o(($event) => goToPage("/pages/about/index")),
        q: common_vendor.o(handleLogout)
      });
    };
  }
};
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-201c0da5"]]);
wx.createPage(MiniProgramPage);
//# sourceMappingURL=../../../.sourcemap/mp-weixin/pages/profile/index.js.map
