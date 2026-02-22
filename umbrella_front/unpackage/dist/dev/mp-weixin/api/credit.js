"use strict";
const utils_request = require("../utils/request.js");
const getCreditLogs = (params = {}) => {
  return utils_request.get("/credits/logs", {
    page_num: params.page_num || 1,
    page_size: params.page_size || 20,
    change_type: params.change_type || ""
  });
};
exports.getCreditLogs = getCreditLogs;
//# sourceMappingURL=../../.sourcemap/mp-weixin/api/credit.js.map
