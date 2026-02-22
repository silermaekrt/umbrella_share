"use strict";
const common_vendor = require("../common/vendor.js");
const utils_request = require("./request.js");
const logout = (showConfirm = true) => {
  const handleLogout = () => {
    common_vendor.index.removeStorageSync(utils_request.TOKEN_KEY);
    common_vendor.index.removeStorageSync(utils_request.USER_INFO_KEY);
    common_vendor.index.reLaunch({ url: "/pages/login/login" });
  };
  if (showConfirm) {
    common_vendor.index.showModal({
      title: "提示",
      content: "确定要退出登录吗？",
      success: (res) => {
        if (res.confirm) {
          handleLogout();
        }
      }
    });
  } else {
    handleLogout();
  }
};
exports.logout = logout;
//# sourceMappingURL=../../.sourcemap/mp-weixin/utils/auth.js.map
