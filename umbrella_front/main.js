import App from './App'

// #ifndef VUE3
import Vue from 'vue'
import './uni.promisify.adaptor'
import { initNetworkListener } from '@/utils/network'
Vue.config.productionTip = false
App.mpType = 'app'
const app = new Vue({
  ...App
})
app.$mount()

// 初始化网络状态监听
if (typeof uni !== 'undefined') {
  initNetworkListener()
}
// #endif

// #ifdef VUE3
import { createSSRApp } from 'vue'
import { initNetworkListener } from '@/utils/network'

export function createApp() {
  const app = createSSRApp(App)
  // 初始化网络状态监听
  if (typeof uni !== 'undefined') {
    initNetworkListener()
  }
  return {
    app
  }
}
// #endif