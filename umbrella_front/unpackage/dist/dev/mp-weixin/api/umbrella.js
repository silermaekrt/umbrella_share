"use strict";
const utils_request = require("../utils/request.js");
const scanUmbrella = (code) => {
  return utils_request.get("/umbrellas/scan", { code });
};
exports.scanUmbrella = scanUmbrella;
//# sourceMappingURL=../../.sourcemap/mp-weixin/api/umbrella.js.map
