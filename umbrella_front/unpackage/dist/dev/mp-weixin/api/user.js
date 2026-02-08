"use strict";
const utils_request = require("../utils/request.js");
const wxLogin = (jsCode, nickname, avatar) => {
  return utils_request.post("/user/wx_login", {
    js_code: jsCode,
    nickname: nickname || "",
    avatar: avatar || ""
  });
};
const getProfile = () => {
  return utils_request.get("/user/profile");
};
const getCredit = () => {
  return utils_request.get("/user/credit");
};
exports.getCredit = getCredit;
exports.getProfile = getProfile;
exports.wxLogin = wxLogin;
//# sourceMappingURL=../../.sourcemap/mp-weixin/api/user.js.map
