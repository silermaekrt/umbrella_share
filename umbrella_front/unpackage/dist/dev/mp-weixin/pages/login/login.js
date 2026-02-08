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
        const loginRes = await common_vendor.index.login({ provider: "weixin" });
        const jsCode = loginRes.code;
        const finalNickname = nickname.value.trim();
        const finalAvatar = avatar.value || tempAvatarUrl.value;
        const res = await api_user.wxLogin(jsCode, finalNickname, finalAvatar);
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
    const onChooseAvatar = (e) => {
      const { avatarUrl } = e.detail;
      avatar.value = avatarUrl;
      tempAvatarUrl.value = avatarUrl;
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
        c: avatar.value || "/static/default-avatar.png",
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
