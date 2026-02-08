"use strict";
const common_vendor = require("../common/vendor.js");
const BASE_URL = "http://192.168.0.105:8000/api/v1";
const TOKEN_KEY = "umbrella_token";
const USER_INFO_KEY = "umbrella_user_info";
let isRefreshing = false;
let refreshSubscribers = [];
const addRefreshSubscriber = (callback) => {
  refreshSubscribers.push(callback);
};
const executeRefreshSubscribers = (newToken) => {
  refreshSubscribers.forEach((callback) => callback(newToken));
  refreshSubscribers = [];
};
const refreshToken = async () => {
  try {
    const result = await common_vendor.index.request({
      url: BASE_URL + "/user/refresh_token",
      method: "POST",
      header: {
        "Content-Type": "application/json",
        "Authorization": `Bearer ${common_vendor.index.getStorageSync(TOKEN_KEY)}`
      }
    });
    if (result.statusCode === 200 && result.data.code === 200) {
      const newToken = result.data.data.token;
      common_vendor.index.setStorageSync(TOKEN_KEY, newToken);
      return newToken;
    }
  } catch (error) {
    common_vendor.index.__f__("error", "at utils/request.js:52", "Token 刷新失败:", error);
  }
  return null;
};
const handleBusinessError = (code, msg, reject, isTokenRefresh = false) => {
  if (code === 9003 || code === 9004 || code === 9005 || code === 401) {
    common_vendor.index.removeStorageSync(TOKEN_KEY);
    common_vendor.index.removeStorageSync(USER_INFO_KEY);
    if (!isTokenRefresh) {
      common_vendor.index.showModal({
        title: "登录已过期",
        content: "您的登录状态已过期，请重新登录",
        showCancel: false,
        confirmText: "重新登录",
        success: () => {
          common_vendor.index.reLaunch({ url: "/pages/login/login" });
        }
      });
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
        if (res.statusCode === 200) {
          const { code, msg, data } = res.data;
          if (code === 200) {
            resolve(data);
            return;
          }
          if ((code === 9003 || code === 9004 || code === 9005 || code === 401) && needAuth) {
            if (isRefreshing) {
              addRefreshSubscriber((newToken) => {
                common_vendor.index.request({
                  url: BASE_URL + config.url,
                  method: config.method || "GET",
                  data: config.data,
                  header: {
                    "Content-Type": "application/json",
                    "Authorization": `Bearer ${newToken}`
                  },
                  success: (res2) => {
                    if (res2.statusCode === 200) {
                      const result = res2.data;
                      if (result.code === 200) {
                        resolve(result.data);
                      } else {
                        handleBusinessError(result.code, result.msg, reject, true);
                      }
                    } else {
                      handleHttpError(res2.statusCode, reject);
                    }
                  },
                  fail: reject
                });
              });
              return;
            }
            isRefreshing = true;
            try {
              const newToken = await refreshToken();
              isRefreshing = false;
              if (newToken) {
                executeRefreshSubscribers(newToken);
                common_vendor.index.request({
                  url: BASE_URL + config.url,
                  method: config.method || "GET",
                  data: config.data,
                  header: {
                    "Content-Type": "application/json",
                    "Authorization": `Bearer ${newToken}`
                  },
                  success: (res2) => {
                    if (res2.statusCode === 200) {
                      const result = res2.data;
                      if (result.code === 200) {
                        resolve(result.data);
                      } else {
                        handleBusinessError(result.code, result.msg, reject, true);
                      }
                    } else {
                      handleHttpError(res2.statusCode, reject);
                    }
                  },
                  fail: reject
                });
                return;
              }
            } catch (e) {
              isRefreshing = false;
            }
          }
          handleBusinessError(code, msg, reject);
        } else {
          handleHttpError(res.statusCode, reject);
        }
      },
      fail: (err) => {
        if (err.errMsg && (err.errMsg.includes("request:fail") || err.errMsg.includes("request:timeout"))) {
          common_vendor.index.showToast({ title: "网络连接失败，请检查网络", icon: "none", duration: 2e3 });
        } else {
          common_vendor.index.showToast({ title: "网络请求失败", icon: "none" });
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
exports.TOKEN_KEY = TOKEN_KEY;
exports.USER_INFO_KEY = USER_INFO_KEY;
exports.get = get;
exports.post = post;
//# sourceMappingURL=../../.sourcemap/mp-weixin/utils/request.js.map
