"use strict";
const common_vendor = require("../../common/vendor.js");
const common_assets = require("../../common/assets.js");
const api_user = require("../../api/user.js");
const utils_request = require("../../utils/request.js");
const utils_loading = require("../../utils/loading.js");
const _sfc_main = {
  __name: "login",
  setup(__props) {
    const loading = common_vendor.ref(false);
    const showUserInfoForm = common_vendor.ref(false);
    const tempAvatarUrl = common_vendor.ref("");
    const nickname = common_vendor.ref("");
    const avatar = common_vendor.ref("");
    const currentUserId = common_vendor.ref(null);
    const isNicknameFocused = common_vendor.ref(false);
    const avatarUrl = common_vendor.computed(() => {
      const url = avatar.value;
      if (url && (url.startsWith("http://") || url.startsWith("https://") || url.startsWith("/") || url.startsWith("wxfile://"))) {
        return url;
      }
      return "/static/default-avatar.png";
    });
    common_vendor.onShow(() => {
      const token = common_vendor.index.getStorageSync(utils_request.TOKEN_KEY);
      if (token) {
        common_vendor.index.switchTab({ url: "/pages/index/index" });
      }
    });
    const handleLogin = async () => {
      if (loading.value)
        return;
      if (showUserInfoForm.value) {
        await completeUserInfo();
        return;
      }
      loading.value = true;
      try {
        const loginRes = await common_vendor.index.login({ provider: "weixin" });
        const jsCode = loginRes.code;
        const res = await api_user.wxLogin(jsCode);
        if (res.needs_info) {
          currentUserId.value = res.user_id;
          showUserInfoForm.value = true;
          loading.value = false;
          return;
        }
        saveUserInfo(res);
        common_vendor.index.showToast({ title: "登录成功", icon: "success" });
        setTimeout(() => {
          common_vendor.index.reLaunch({ url: "/pages/index/index" });
        }, 1500);
      } catch (error) {
        utils_loading.showError(error);
      } finally {
        loading.value = false;
      }
    };
    const completeUserInfo = async () => {
      if (!nickname.value || nickname.value.trim() === "") {
        common_vendor.index.showToast({ title: "请输入昵称", icon: "none" });
        return;
      }
      if (!avatar.value && !tempAvatarUrl.value) {
        common_vendor.index.showToast({ title: "请选择头像", icon: "none" });
        return;
      }
      loading.value = true;
      try {
        let finalAvatarUrl = avatar.value;
        if (tempAvatarUrl.value && tempAvatarUrl.value.startsWith("http://tmp")) {
          try {
            common_vendor.index.showLoading({ title: "头像上传中...", mask: true });
            finalAvatarUrl = await uploadAvatar(tempAvatarUrl.value);
            common_vendor.index.hideLoading();
          } catch (uploadError) {
            common_vendor.index.hideLoading();
            common_vendor.index.showModal({
              title: "头像上传失败",
              content: "是否跳过上传头像直接继续？",
              confirmText: "跳过",
              cancelText: "重试",
              success: (res) => {
                if (res.confirm) {
                  finalAvatarUrl = "/static/default-avatar.png";
                  completeLoginWithoutAvatar();
                } else {
                }
              }
            });
            loading.value = false;
            return;
          }
        }
        await api_user.updateUserInfo(currentUserId.value, nickname.value.trim(), finalAvatarUrl);
        saveUserInfoAfterUpdate(finalAvatarUrl);
        common_vendor.index.showToast({ title: "登录成功", icon: "success" });
        setTimeout(() => {
          common_vendor.index.reLaunch({ url: "/pages/index/index" });
        }, 1500);
      } catch (error) {
        utils_loading.showError(error);
      } finally {
        loading.value = false;
      }
    };
    const saveUserInfo = (res) => {
      common_vendor.index.setStorageSync(utils_request.TOKEN_KEY, res.token);
      common_vendor.index.setStorageSync(utils_request.USER_INFO_KEY, {
        user_id: res.user_id,
        nickname: res.nickname || nickname.value,
        avatar: res.avatar || avatar.value || tempAvatarUrl.value,
        credit_score: res.credit_score,
        credit_level: res.credit_level
      });
    };
    const saveUserInfoAfterUpdate = (finalAvatarUrl) => {
      const storedInfo = common_vendor.index.getStorageSync(utils_request.USER_INFO_KEY);
      common_vendor.index.setStorageSync(utils_request.USER_INFO_KEY, {
        ...storedInfo,
        nickname: nickname.value,
        avatar: finalAvatarUrl
      });
    };
    const completeLoginWithoutAvatar = async () => {
      try {
        await api_user.updateUserInfo(currentUserId.value, nickname.value.trim(), "/static/default-avatar.png");
        saveUserInfoAfterUpdate("/static/default-avatar.png");
        common_vendor.index.showToast({ title: "登录成功", icon: "success" });
        setTimeout(() => {
          common_vendor.index.reLaunch({ url: "/pages/index/index" });
        }, 1500);
      } catch (error) {
        utils_loading.showError(error);
        loading.value = false;
      }
    };
    const onChooseAvatar = (e) => {
      const { avatarUrl: avatarUrl2 } = e.detail;
      avatar.value = avatarUrl2;
      tempAvatarUrl.value = avatarUrl2;
    };
    const onNicknameInput = (e) => {
      nickname.value = e.detail.value;
    };
    const onNicknameFocus = () => {
      isNicknameFocused.value = true;
    };
    const onNicknameBlur = () => {
      isNicknameFocused.value = false;
    };
    return (_ctx, _cache) => {
      return common_vendor.e({
        a: common_assets._imports_0,
        b: showUserInfoForm.value
      }, showUserInfoForm.value ? {
        c: avatarUrl.value,
        d: common_vendor.o(onChooseAvatar),
        e: nickname.value,
        f: common_vendor.o(onNicknameInput),
        g: common_vendor.o(onNicknameFocus),
        h: common_vendor.o(onNicknameBlur),
        i: isNicknameFocused.value ? 1 : ""
      } : {}, {
        j: common_vendor.t(showUserInfoForm.value ? "完成登录" : "微信授权登录"),
        k: common_vendor.o(handleLogin),
        l: loading.value
      });
    };
  }
};
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-e4e4508d"]]);
wx.createPage(MiniProgramPage);
//# sourceMappingURL=../../../.sourcemap/mp-weixin/pages/login/login.js.map
