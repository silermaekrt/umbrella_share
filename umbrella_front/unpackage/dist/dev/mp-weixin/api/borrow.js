"use strict";
const utils_request = require("../utils/request.js");
const checkBorrow = () => {
  return utils_request.get("/umbrellas/borrow/check");
};
const createBorrowOrder = (umbrellaCode, stationBorrowId) => {
  return utils_request.post("/umbrellas/borrow", {
    umbrella_code: umbrellaCode,
    station_borrow_id: stationBorrowId
  });
};
exports.checkBorrow = checkBorrow;
exports.createBorrowOrder = createBorrowOrder;
//# sourceMappingURL=../../.sourcemap/mp-weixin/api/borrow.js.map
