"use strict";
const utils_request = require("../utils/request.js");
const getOrderList = (pageNum, pageSize, status) => {
  return utils_request.get("/orders", {
    page_num: pageNum,
    page_size: pageSize,
    status: status || ""
  });
};
const getOrderDetail = (orderId) => {
  return utils_request.get(`/orders/${orderId}`);
};
const getCurrentOrder = () => {
  return utils_request.get("/orders/current");
};
exports.getCurrentOrder = getCurrentOrder;
exports.getOrderDetail = getOrderDetail;
exports.getOrderList = getOrderList;
//# sourceMappingURL=../../.sourcemap/mp-weixin/api/order.js.map
