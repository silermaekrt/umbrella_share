"use strict";
const utils_request = require("../utils/request.js");
const returnUmbrella = (orderId, stationReturnId) => {
  return utils_request.post("/umbrellas/return_", {
    order_id: orderId,
    station_return_id: stationReturnId
  });
};
exports.returnUmbrella = returnUmbrella;
//# sourceMappingURL=../../.sourcemap/mp-weixin/api/return.js.map
