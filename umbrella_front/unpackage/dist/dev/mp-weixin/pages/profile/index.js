"use strict";
const common_vendor = require("../../common/vendor.js");
const api_user = require("../../api/user.js");
const utils_format = require("../../utils/format.js");
const utils_auth = require("../../utils/auth.js");
const utils_request = require("../../utils/request.js");
const utils_useLoading = require("../../utils/useLoading.js");
const _sfc_main = {
  __name: "index",
  setup(__props) {
    const { loading, run: runWithLoading, runWithoutLoading } = utils_useLoading.useLoading({ autoLoading: false });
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
    const showEditModal = common_vendor.ref(false);
    const editForm = common_vendor.ref({
      nickname: "",
      avatar: "",
      avatarFilePath: ""
      // 临时文件路径，用于上传
    });
    const creditColor = common_vendor.computed(() => {
      return utils_format.getCreditLevelColor(userInfo.value.credit_level);
    });
    const formattedCreditLevel = common_vendor.computed(() => {
      return utils_format.formatCreditLevel(userInfo.value.credit_level);
    });
    const avatarUrl = common_vendor.computed(() => {
      const url = userInfo.value.avatar;
      if (url && (url.startsWith("http://") || url.startsWith("https://") || url.startsWith("/") || url.startsWith("wxfile://"))) {
        return url;
      }
      return "/static/default-avatar.png";
    });
    const editAvatarUrl = common_vendor.computed(() => {
      const url = editForm.value.avatar || userInfo.value.avatar;
      if (url && (url.startsWith("http://") || url.startsWith("https://") || url.startsWith("/") || url.startsWith("wxfile://"))) {
        return url;
      }
      return "/static/default-avatar.png";
    });
    const loadData = async (forceRefresh = false) => {
      const loadFn = async () => {
        const profile = await api_user.getProfile();
        userInfo.value = {
          ...profile,
          // 确保有 id 字段，后端返回的是 user_id
          id: profile.user_id || profile.id,
          credit_score: profile.credit_score || 80,
          credit_level: profile.credit_level || "NORMAL"
        };
      };
      try {
        if (forceRefresh) {
          await runWithLoading(loadFn);
        } else {
          await runWithoutLoading(loadFn);
        }
      } catch (error) {
        if (forceRefresh) {
          const storedUserInfo = common_vendor.index.getStorageSync(utils_request.USER_INFO_KEY);
          if (storedUserInfo) {
            userInfo.value = storedUserInfo;
          }
        } else {
          const storedUserInfo = common_vendor.index.getStorageSync(utils_request.USER_INFO_KEY);
          if (storedUserInfo) {
            userInfo.value = storedUserInfo;
          }
        }
      }
    };
    const tabBarPages = [
      "/pages/index/index",
      "/pages/order/list",
      "/pages/profile/index"
    ];
    const fromPage = common_vendor.ref("");
    const goToPage = (url) => {
      const isTabBar = tabBarPages.some((page) => url.startsWith(page));
      if (isTabBar) {
        common_vendor.index.switchTab({ url });
      } else {
        fromPage.value = url;
        common_vendor.index.navigateTo({ url });
      }
    };
    const handleLogout = () => {
      utils_auth.logout(true);
    };
    const onChooseAvatar = (e) => {
      const { avatarUrl: avatarUrl2 } = e.detail;
      if (!avatarUrl2)
        return;
      editForm.value.avatarFilePath = avatarUrl2;
      editForm.value.avatar = avatarUrl2;
      common_vendor.index.__f__("log", "at pages/profile/index.vue:284", "选择的头像临时路径:", avatarUrl2);
    };
    const openEditModal = () => {
      editForm.value.nickname = userInfo.value.nickname || "";
      editForm.value.avatar = userInfo.value.avatar || "";
      editForm.value.avatarFilePath = "";
      showEditModal.value = true;
    };
    const closeEditModal = () => {
      showEditModal.value = false;
    };
    const handleSave = async () => {
      if (!editForm.value.nickname.trim()) {
        common_vendor.index.showToast({ title: "请输入昵称", icon: "none" });
        return;
      }
      await runWithLoading(async () => {
        let finalAvatarUrl = editForm.value.avatar;
        if (editForm.value.avatarFilePath) {
          common_vendor.index.__f__("log", "at pages/profile/index.vue:313", "开始上传头像...");
          finalAvatarUrl = await api_user.uploadAvatar(editForm.value.avatarFilePath);
          common_vendor.index.__f__("log", "at pages/profile/index.vue:315", "上传成功，头像URL:", finalAvatarUrl);
        }
        if (!finalAvatarUrl) {
          common_vendor.index.__f__("log", "at pages/profile/index.vue:320", "未更换头像，使用原头像URL:", userInfo.value.avatar);
          finalAvatarUrl = userInfo.value.avatar;
        }
        common_vendor.index.__f__("log", "at pages/profile/index.vue:325", "准备更新用户信息:", {
          userId: userInfo.value.id,
          nickname: editForm.value.nickname,
          avatar: finalAvatarUrl
        });
        await api_user.updateUserInfo(userInfo.value.id, editForm.value.nickname, finalAvatarUrl);
        userInfo.value.nickname = editForm.value.nickname;
        userInfo.value.avatar = finalAvatarUrl;
        common_vendor.index.setStorageSync(utils_request.USER_INFO_KEY, userInfo.value);
        common_vendor.index.showToast({ title: "修改成功", icon: "success" });
        closeEditModal();
      }, "保存中...");
    };
    common_vendor.onMounted(() => {
      loadData();
    });
    common_vendor.onShow(() => {
      loadData(true);
    });
    return (_ctx, _cache) => {
      return common_vendor.e({
        a: avatarUrl.value,
        b: common_vendor.o(openEditModal),
        c: common_vendor.t(userInfo.value.nickname || "用户"),
        d: common_vendor.o(openEditModal),
        e: userInfo.value.id
      }, userInfo.value.id ? {
        f: common_vendor.t(userInfo.value.id)
      } : {}, {
        g: common_vendor.t(userInfo.value.credit_score),
        h: creditColor.value,
        i: common_vendor.t(formattedCreditLevel.value),
        j: creditColor.value,
        k: `${Math.min(userInfo.value.credit_score / 150 * 100, 100)}%`,
        l: creditColor.value,
        m: common_vendor.t(userInfo.value.total_rentals || 0),
        n: common_vendor.t(userInfo.value.total_returns || 0),
        o: common_vendor.t(userInfo.value.consecutive_returns || 0),
        p: common_vendor.o(($event) => goToPage("/pages/order/list")),
        q: common_vendor.o(($event) => goToPage("/pages/credit/log")),
        r: common_vendor.o(($event) => goToPage("/pages/report/form")),
        s: common_vendor.o(($event) => goToPage("/pages/help/index")),
        t: common_vendor.o(($event) => goToPage("/pages/about/index")),
        v: common_vendor.o(handleLogout),
        w: showEditModal.value
      }, showEditModal.value ? {
        x: common_vendor.o(closeEditModal),
        y: common_vendor.o(closeEditModal),
        z: editAvatarUrl.value,
        A: common_vendor.o(onChooseAvatar),
        B: editForm.value.nickname,
        C: common_vendor.o(($event) => editForm.value.nickname = $event.detail.value),
        D: common_vendor.t(editForm.value.nickname.length),
        E: common_vendor.o(closeEditModal),
        F: common_vendor.o(handleSave)
      } : {});
    };
  }
};
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-201c0da5"]]);
wx.createPage(MiniProgramPage);
//# sourceMappingURL=../../../.sourcemap/mp-weixin/pages/profile/index.js.map
