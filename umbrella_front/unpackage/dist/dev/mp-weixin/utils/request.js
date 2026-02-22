"use strict";
const common_vendor = require("../common/vendor.js");
const BASE_URL = "http://192.168.0.102:8000/api/v1";
const TOKEN_KEY = "umbrella_token";
const USER_INFO_KEY = "umbrella_user_info";
const handleUnauthorized = () => {
  common_vendor.index.removeStorageSync(TOKEN_KEY);
  common_vendor.index.removeStorageSync(USER_INFO_KEY);
  common_vendor.index.showModal({
    title: "登录已过期",
    content: "您的登录状态已过期，请重新登录",
    showCancel: false,
    confirmText: "重新登录",
    success: () => {
      common_vendor.index.reLaunch({ url: "/pages/login/login" });
    }
  });
};
const handleBusinessError = (code, msg, reject, isTokenRefresh = false) => {
  if (code === 9003 || code === 9004 || code === 9005 || code === 401) {
    if (!isTokenRefresh) {
      handleUnauthorized();
    }
    reject({ code, msg, isTokenExpired: true });
    return;
  }
  if (code === 9001) {
    common_vendor.index.showToast({ title: msg || "参数错误", icon: "none" });
  } else if (code === 9002) {
    common_vendor.index.showToast({ title: msg || "服务器错误", icon: "none" });
  } else {
    common_vendor.index.showToast({ title: msg || "操作失败", icon: "none" });
  }
  reject({ code, msg });
};
const handleHttpError = (status, reject) => {
  const msg = {
    401: "登录已过期，请重新登录",
    403: "无权限访问",
    404: "资源不存在",
    500: "服务器错误",
    502: "网关错误",
    503: "服务不可用"
  };
  if (status === 401) {
    handleUnauthorized();
  } else {
    common_vendor.index.showToast({ title: msg[status] || "请求失败", icon: "none" });
  }
  reject({ code: status });
};
const request = (config, needAuth = true) => {
  return new Promise((resolve, reject) => {
    const token = needAuth ? common_vendor.index.getStorageSync(TOKEN_KEY) : null;
    common_vendor.index.request({
      url: BASE_URL + config.url,
      method: config.method || "GET",
      data: config.data,
      header: {
        "Content-Type": "application/json",
        ...needAuth && token ? { "Authorization": `Bearer ${token}` } : {}
      },
      success: async (res) => {
        if (res.statusCode === 200 || res.statusCode === 201) {
          const { code, msg, data } = res.data;
          if (code === 200) {
            resolve(data);
            return;
          }
          handleBusinessError(code, msg, reject);
        } else {
          handleHttpError(res.statusCode, reject);
        }
      },
      fail: (err) => {
        if (err.errMsg) {
          const errMsg = err.errMsg.toLowerCase();
          if (errMsg.includes("timeout") || errMsg.includes("timed out")) {
            common_vendor.index.showToast({ title: "请求超时，请稍后重试", icon: "none", duration: 2e3 });
          } else if (errMsg.includes("request:fail") || errMsg.includes("network")) {
            common_vendor.index.showToast({ title: "网络连接失败，请检查网络", icon: "none", duration: 2e3 });
          } else {
            common_vendor.index.showToast({ title: "网络请求失败", icon: "none", duration: 2e3 });
          }
        } else {
          common_vendor.index.showToast({ title: "网络请求失败", icon: "none", duration: 2e3 });
        }
        reject(err);
      }
    });
  });
};
const get = (url, params) => {
  return request({ url, method: "GET", data: params });
};
const post = (url, data) => {
  return request({ url, method: "POST", data });
};
const upload = (url, filePath, name = "file", formData = {}, needAuth = true) => {
  return new Promise((resolve, reject) => {
    const token = needAuth ? common_vendor.index.getStorageSync(TOKEN_KEY) : null;
    common_vendor.index.uploadFile({
      url: BASE_URL + url,
      filePath,
      name,
      formData,
      header: {
        "Authorization": token ? `Bearer ${token}` : ""
      },
      success: (res) => {
        if (res.statusCode === 200) {
          try {
            const data = JSON.parse(res.data);
            if (data.code === 200) {
              resolve(data.data.url || data.data.avatar);
            } else {
              common_vendor.index.showToast({ title: data.msg || "上传失败", icon: "none" });
              reject(new Error(data.msg || "上传失败"));
            }
          } catch (e) {
            reject(new Error("解析响应失败"));
          }
        } else {
          if (res.statusCode === 401) {
            handleUnauthorized();
          } else {
            common_vendor.index.showToast({ title: `上传失败，状态码：${res.statusCode}`, icon: "none" });
          }
          reject(new Error(`上传失败，状态码：${res.statusCode}`));
        }
      },
      fail: (err) => {
        if (err.errMsg && err.errMsg.includes("request:fail")) {
          common_vendor.index.showToast({ title: "网络连接异常，请检查网络", icon: "none" });
        } else {
          common_vendor.index.showToast({ title: "上传请求失败", icon: "none" });
        }
        reject(err);
      }
    });
  });
};
exports.BASE_URL = BASE_URL;
exports.TOKEN_KEY = TOKEN_KEY;
exports.USER_INFO_KEY = USER_INFO_KEY;
exports.get = get;
exports.post = post;
exports.upload = upload;
//# sourceMappingURL=../../.sourcemap/mp-weixin/utils/request.js.map
