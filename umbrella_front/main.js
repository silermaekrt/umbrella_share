import App from './App'
import { createPinia } from 'pinia'

// #ifdef VUE3
import { createSSRApp } from 'vue'
import { initNetworkListener } from '@/utils/network'

// 创建 Pinia 实例
const pinia = createPinia()

export function createApp() {
    const app = createSSRApp(App)
    
    // 使用 Pinia
    app.use(pinia)
    
    // 初始化网络状态监听
    if (typeof uni !== 'undefined') {
        initNetworkListener()
    }
    return {
        app
    }
}
// #endif

// #ifndef VUE3
import Vue from 'vue'
import './uni.promisify.adaptor'
import { initNetworkListener } from '@/utils/network'
import { createPinia } from 'pinia'

Vue.config.productionTip = false
App.mpType = 'app'

// 创建 Pinia 实例 (Vue 2 中需要 Pinia 对应的适配器，这里假设是兼容 Vue 2 的配置方式)
// 注意：Pinia 3.x 主要针对 Vue 3。如果要兼容 Vue 2，通常建议使用 Vuex 或者降级 Pinia。
// 但此处既然项目配置了 Vue 3，我们假设目标是 Vue 3 环境。
// 如果确实需要 Vue 2 兼容，请将 package.json 中的 pinia 版本改为 ^2.0.0 并安装 vue2-pinia。
const pinia = createPinia()

const app = new Vue({
    ...App,
    pinia // 注入 pinia
})
app.$mount()

// 初始化网络状态监听
if (typeof uni !== 'undefined') {
    initNetworkListener()
}
// #endif
