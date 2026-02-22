"use strict";
const utils_request = require("../utils/request.js");
const submitReport = (data) => {
  return utils_request.post("/reports/", data);
};
const getAvailableOrders = () => {
  return utils_request.get("/reports/orders/");
};
const uploadReportImage = (filePath) => {
  return utils_request.upload("/reports/images/upload/", filePath, "image");
};
exports.getAvailableOrders = getAvailableOrders;
exports.submitReport = submitReport;
exports.uploadReportImage = uploadReportImage;
//# sourceMappingURL=../../.sourcemap/mp-weixin/api/report.js.map
