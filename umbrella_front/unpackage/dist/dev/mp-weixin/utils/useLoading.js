"use strict";
const common_vendor = require("../common/vendor.js");
const utils_loading = require("./loading.js");
const useLoading = (options = {}) => {
  const { loadingText = "加载中...", autoLoading = true } = options;
  const loading = common_vendor.ref(false);
  const run = async (fn, customLoadingText) => {
    const text = customLoadingText || loadingText;
    if (autoLoading) {
      utils_loading.showLoading(text);
    }
    loading.value = true;
    try {
      const result = await fn();
      return result;
    } catch (error) {
      utils_loading.showError(error);
      throw error;
    } finally {
      if (autoLoading) {
        utils_loading.hideLoading();
      }
      loading.value = false;
    }
  };
  const runWithoutLoading = async (fn) => {
    loading.value = true;
    try {
      return await fn();
    } catch (error) {
      utils_loading.showError(error);
      throw error;
    } finally {
      loading.value = false;
    }
  };
  return {
    loading,
    run,
    runWithoutLoading
  };
};
exports.useLoading = useLoading;
//# sourceMappingURL=../../.sourcemap/mp-weixin/utils/useLoading.js.map
