"use strict";
const common_vendor = require("../common/vendor.js");
const api_borrow = require("../api/borrow.js");
const utils_loading = require("./loading.js");
const utils_format = require("./format.js");
const checkBorrowEligibility = (options) => {
  const {
    onCanBorrow,
    onCannotBorrow,
    onError,
    options: config = {}
  } = options;
  const showLoadingFlag = config.showLoading !== false;
  const navigateToScan = config.navigateToScan !== false;
  const check = async () => {
    if (showLoadingFlag) {
      utils_loading.showLoading("检查中...");
    }
    try {
      const checkResult = await api_borrow.checkBorrow();
      if (checkResult.user_credit && options.userCreditRef) {
        options.userCreditRef.value = utils_format.formatCreditInfo(checkResult.user_credit);
      }
      if (checkResult.can_borrow) {
        utils_loading.hideLoading();
        if (navigateToScan) {
          common_vendor.index.navigateTo({ url: "/pages/borrow/scan" });
        }
        if (onCanBorrow) {
          onCanBorrow(checkResult);
        }
      } else {
        utils_loading.hideLoading();
        const reasons = checkResult.reasons || [];
        common_vendor.index.showModal({
          title: "暂不可借伞",
          content: reasons.length > 0 ? reasons.join("\n") : "暂时无法借伞，请稍后重试",
          showCancel: false,
          confirmText: "知道了"
        });
        if (onCannotBorrow) {
          onCannotBorrow(checkResult);
        }
      }
    } catch (error) {
      utils_loading.hideLoading();
      utils_loading.showError(error);
      if (onError) {
        onError(error);
      }
    }
  };
  check();
};
exports.checkBorrowEligibility = checkBorrowEligibility;
//# sourceMappingURL=../../.sourcemap/mp-weixin/utils/borrow.js.map
