"use strict";
const utils_request = require("../utils/request.js");
const wxLogin = (jsCode, nickname, avatarUrl) => {
  return utils_request.post("/user/wx_login", {
    js_code: jsCode,
    nickname: nickname || "",
    avatar: avatarUrl || ""
  });
};
const uploadAvatar = (filePath) => {
  return utils_request.upload("/user/avatar", filePath, "avatar", {}, true);
};
const getProfile = () => {
  return utils_request.get("/user/profile");
};
const getCredit = () => {
  return utils_request.get("/user/credit");
};
const updateUserInfo = (userId, nickname, avatarUrl) => {
  return utils_request.post("/user/update_info", {
    user_id: userId,
    nickname,
    avatar: avatarUrl
  });
};
exports.getCredit = getCredit;
exports.getProfile = getProfile;
exports.updateUserInfo = updateUserInfo;
exports.uploadAvatar = uploadAvatar;
exports.wxLogin = wxLogin;
//# sourceMappingURL=../../.sourcemap/mp-weixin/api/user.js.map
