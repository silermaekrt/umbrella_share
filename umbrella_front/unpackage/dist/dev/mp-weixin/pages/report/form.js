"use strict";
const common_vendor = require("../../common/vendor.js");
const api_report = require("../../api/report.js");
const utils_loading = require("../../utils/loading.js");
const utils_format = require("../../utils/format.js");
const utils_constants = require("../../utils/constants.js");
const ORDERS_CACHE_KEY = "report_available_orders";
const ORDERS_CACHE_TIME_KEY = "report_available_orders_time";
const ORDERS_CACHE_DURATION = 5 * 60 * 1e3;
const _sfc_main = {
  __name: "form",
  setup(__props) {
    const damageTypeList = utils_constants.DAMAGE_TYPE_LIST;
    const handleError = (error) => {
      const parsed = utils_loading.parseError(error);
      if (parsed.type === "unauthorized") {
        common_vendor.index.showModal({
          title: "提示",
          content: "登录已过期，请重新登录",
          confirmText: "去登录",
          success: (res) => {
            if (res.confirm) {
              common_vendor.index.redirectTo({ url: "/pages/login/login" });
            }
          }
        });
        return;
      }
      utils_loading.showError(parsed, { parsed: true });
    };
    const showOrderPicker = common_vendor.ref(false);
    const ordersLoading = common_vendor.ref(false);
    const ordersLoaded = common_vendor.ref(false);
    const availableOrders = common_vendor.ref([]);
    const selectedOrder = common_vendor.ref(null);
    const tempSelectedOrder = common_vendor.ref(null);
    const submitting = common_vendor.ref(false);
    const isClicking = common_vendor.ref(false);
    const focusDescription = common_vendor.ref(false);
    common_vendor.ref(null);
    const showPicker = () => {
      showOrderPicker.value = true;
    };
    const hidePicker = () => {
      showOrderPicker.value = false;
    };
    const form = common_vendor.ref({
      order_id: null,
      umbrella_code: "",
      damage_type: "",
      description: "",
      images: []
    });
    const loadAvailableOrders = async (force = false) => {
      if (ordersLoading.value)
        return;
      if (!force) {
        const cachedData = common_vendor.index.getStorageSync(ORDERS_CACHE_KEY);
        const cachedTime = common_vendor.index.getStorageSync(ORDERS_CACHE_TIME_KEY);
        const now = Date.now();
        if (cachedData && cachedTime && now - cachedTime < ORDERS_CACHE_DURATION) {
          availableOrders.value = cachedData;
          ordersLoaded.value = true;
          return;
        }
      }
      ordersLoading.value = true;
      utils_loading.showLoading("加载中...");
      try {
        const res = await api_report.getAvailableOrders();
        const orders = res || [];
        availableOrders.value = orders;
        ordersLoaded.value = true;
        common_vendor.index.setStorageSync(ORDERS_CACHE_KEY, orders);
        common_vendor.index.setStorageSync(ORDERS_CACHE_TIME_KEY, Date.now());
      } catch (error) {
        handleError(error);
      } finally {
        utils_loading.hideLoading();
        ordersLoading.value = false;
      }
    };
    const ensureOrdersLoaded = async (force = false) => {
      if (availableOrders.value.length > 0 && !force)
        return;
      if (ordersLoading.value)
        return;
      await loadAvailableOrders(force);
    };
    const formatOrderTime = (time) => {
      if (!time)
        return "";
      const formatStr = time.includes(":") && time.split(":").length === 2 ? "YYYY-MM-DD HH:mm" : "YYYY-MM-DD HH:mm:ss";
      return utils_format.formatTime(time, formatStr);
    };
    const isFormValid = common_vendor.computed(() => {
      var _a;
      return selectedOrder.value && form.value.damage_type && ((_a = form.value.description) == null ? void 0 : _a.trim()) && form.value.images.length > 0;
    });
    const chooseImage = () => {
      const remainingCount = utils_constants.REPORT_FORM_LIMITS.MAX_IMAGES - form.value.images.length;
      if (remainingCount <= 0) {
        utils_loading.showError(`最多只能上传${utils_constants.REPORT_FORM_LIMITS.MAX_IMAGES}张照片`);
        return;
      }
      common_vendor.index.chooseImage({
        count: remainingCount,
        success: async (res) => {
          const previousImages = [...form.value.images];
          const newImages = [...form.value.images];
          try {
            utils_loading.showLoading("上传中...");
            for (const tempFilePath of res.tempFilePaths) {
              const fileInfo = await new Promise((resolve) => {
                common_vendor.wx$1.getFileSystemManager().getFileInfo({
                  filePath: tempFilePath,
                  success: resolve,
                  fail: () => resolve({ size: 0 })
                });
              });
              if (fileInfo.size > utils_constants.REPORT_FORM_LIMITS.IMAGE_MAX_SIZE) {
                const sizeMB = Math.floor(utils_constants.REPORT_FORM_LIMITS.IMAGE_MAX_SIZE / (1024 * 1024));
                utils_loading.showError(`单张图片大小不能超过${sizeMB}MB，已跳过该图片`);
                continue;
              }
              const url = await api_report.uploadReportImage(tempFilePath);
              newImages.push(url);
            }
            form.value.images = newImages;
          } catch (error) {
            form.value.images = previousImages;
            utils_loading.showError(`图片上传失败：${error.message || error.msg || "请重试"}`);
          } finally {
            utils_loading.hideLoading();
          }
        }
      });
    };
    const removeImage = (index) => {
      common_vendor.index.showModal({
        title: "确认删除",
        content: "是否删除该图片？",
        success: (res) => {
          if (res.confirm) {
            form.value.images.splice(index, 1);
          }
        }
      });
    };
    const handleImageError = (img, index) => {
      common_vendor.index.showActionSheet({
        itemList: ["删除该图片", "重新选择"],
        success: (res) => {
          if (res.tapIndex === 0) {
            form.value.images.splice(index, 1);
          } else if (res.tapIndex === 1) {
            form.value.images.splice(index, 1);
            chooseImage();
          }
        },
        fail: () => {
        }
      });
    };
    const closeOrderPicker = () => {
      hidePicker();
      tempSelectedOrder.value = selectedOrder.value;
    };
    const goToBorrow = () => {
      closeOrderPicker();
      common_vendor.index.switchTab({ url: "/pages/index/index" });
    };
    const openOrderPicker = async () => {
      if (isClicking.value)
        return;
      isClicking.value = true;
      await ensureOrdersLoaded();
      showPicker();
      setTimeout(() => {
        isClicking.value = false;
      }, 500);
    };
    const selectOrder = (order) => {
      tempSelectedOrder.value = order;
      selectedOrder.value = order;
      form.value.order_id = order.order_id;
      form.value.umbrella_code = order.umbrella_code;
      hidePicker();
    };
    const confirmOrder = () => {
      if (tempSelectedOrder.value) {
        selectedOrder.value = tempSelectedOrder.value;
        form.value.order_id = tempSelectedOrder.value.order_id;
        form.value.umbrella_code = tempSelectedOrder.value.umbrella_code;
      }
      hidePicker();
    };
    const handleSubmit = async () => {
      var _a;
      if (!isFormValid.value) {
        if (!selectedOrder.value) {
          common_vendor.index.vibrateShort({ type: "medium" });
          common_vendor.index.showToast({ title: "请选择关联订单", icon: "none" });
        } else if (!form.value.damage_type) {
          common_vendor.index.vibrateShort({ type: "medium" });
          common_vendor.index.showToast({ title: "请选择损坏类型", icon: "none" });
        } else if (!((_a = form.value.description) == null ? void 0 : _a.trim())) {
          common_vendor.index.vibrateShort({ type: "medium" });
          focusDescription.value = true;
          common_vendor.index.showToast({ title: "请填写损坏描述", icon: "none" });
        } else if (form.value.images.length === 0) {
          common_vendor.index.vibrateShort({ type: "medium" });
          common_vendor.index.showToast({ title: "请上传现场照片", icon: "none" });
        }
        return;
      }
      submitting.value = true;
      try {
        await api_report.submitReport(form.value);
        common_vendor.index.showToast({
          title: "提交成功",
          icon: "success",
          duration: 1500
        });
        setTimeout(() => {
          common_vendor.index.switchTab({ url: "/pages/profile/index" });
        }, 1500);
      } catch (error) {
        handleError(error);
      } finally {
        submitting.value = false;
      }
    };
    common_vendor.onShow(() => {
      loadAvailableOrders();
    });
    common_vendor.onLoad((options) => {
      if (options.orderId && options.umbrellaCode) {
        selectedOrder.value = {
          order_id: options.orderId,
          umbrella_code: options.umbrellaCode,
          order_no: options.orderNo || ""
        };
        form.value.order_id = options.orderId;
        form.value.umbrella_code = options.umbrellaCode;
      }
    });
    return (_ctx, _cache) => {
      return common_vendor.e({
        a: selectedOrder.value
      }, selectedOrder.value ? {
        b: common_vendor.t(selectedOrder.value.order_no),
        c: common_vendor.t(selectedOrder.value.umbrella_code)
      } : ordersLoading.value ? {} : {}, {
        d: ordersLoading.value,
        e: common_vendor.o(openOrderPicker),
        f: ordersLoading.value ? 1 : "",
        g: common_vendor.f(common_vendor.unref(damageTypeList), (type, k0, i0) => {
          return {
            a: common_vendor.t(type.label),
            b: type.value,
            c: form.value.damage_type === type.value ? 1 : "",
            d: common_vendor.o(($event) => form.value.damage_type = type.value, type.value)
          };
        }),
        h: common_vendor.unref(utils_constants.REPORT_FORM_LIMITS).MAX_DESCRIPTION_LENGTH,
        i: focusDescription.value,
        j: form.value.description,
        k: common_vendor.o(($event) => form.value.description = $event.detail.value),
        l: common_vendor.t(form.value.description.length),
        m: common_vendor.t(common_vendor.unref(utils_constants.REPORT_FORM_LIMITS).MAX_DESCRIPTION_LENGTH),
        n: common_vendor.t(common_vendor.unref(utils_constants.REPORT_FORM_LIMITS).MAX_IMAGES),
        o: common_vendor.f(form.value.images, (img, index, i0) => {
          return {
            a: img,
            b: common_vendor.o(($event) => handleImageError(img, index), index),
            c: common_vendor.o(($event) => removeImage(index), index),
            d: index
          };
        }),
        p: form.value.images.length < common_vendor.unref(utils_constants.REPORT_FORM_LIMITS).MAX_IMAGES
      }, form.value.images.length < common_vendor.unref(utils_constants.REPORT_FORM_LIMITS).MAX_IMAGES ? {
        q: common_vendor.o(chooseImage)
      } : {}, {
        r: common_vendor.t(submitting.value ? "提交中..." : "提交报修申请"),
        s: !isFormValid.value || submitting.value,
        t: common_vendor.o(handleSubmit),
        v: common_vendor.t(common_vendor.unref(utils_constants.REPORT_FORM_LIMITS).CREDIT_BONUS),
        w: showOrderPicker.value
      }, showOrderPicker.value ? common_vendor.e({
        x: common_vendor.o(closeOrderPicker),
        y: common_vendor.o(confirmOrder),
        z: ordersLoading.value && availableOrders.value.length === 0
      }, ordersLoading.value && availableOrders.value.length === 0 ? {
        A: common_vendor.f(3, (i, k0, i0) => {
          return {
            a: i
          };
        })
      } : availableOrders.value.length === 0 ? {
        C: common_vendor.o(goToBorrow)
      } : {
        D: common_vendor.f(availableOrders.value, (order, k0, i0) => {
          var _a, _b, _c;
          return common_vendor.e({
            a: common_vendor.t(order.order_no),
            b: common_vendor.t(order.umbrella_code),
            c: common_vendor.t(formatOrderTime(order.ended_at)),
            d: ((_a = tempSelectedOrder.value) == null ? void 0 : _a.order_id) === order.order_id
          }, ((_b = tempSelectedOrder.value) == null ? void 0 : _b.order_id) === order.order_id ? {} : {}, {
            e: order.order_id,
            f: ((_c = tempSelectedOrder.value) == null ? void 0 : _c.order_id) === order.order_id ? 1 : "",
            g: common_vendor.o(($event) => selectOrder(order), order.order_id)
          });
        })
      }, {
        B: availableOrders.value.length === 0,
        E: common_vendor.o(closeOrderPicker)
      }) : {});
    };
  }
};
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-3b9f999e"]]);
wx.createPage(MiniProgramPage);
//# sourceMappingURL=../../../.sourcemap/mp-weixin/pages/report/form.js.map
