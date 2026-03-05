import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import ElementPlus from 'element-plus'
import { createPinia } from 'pinia';
import VueAMap, {initAMapApiLoader} from '@vuemap/vue-amap';
import VueAMapLoca from '@vuemap/vue-amap-loca';
import DataVVue3 from '@kjgl77/datav-vue3'
import * as echarts from 'echarts'


import '@vuemap/vue-amap/dist/style.css'
import 'element-plus/dist/index.css'
import "@/assets/index.scss"

const app = createApp(App)
const pinia = createPinia();
initAMapApiLoader({
    key: '	042300a5572900783dbffb75f2207852',
    securityJsCode: 'acc97adc8e6b28babc347a0a4754cc41', 
    Loca:{
     version: '2.0.0'
    } 
  })

app.config.globalProperties.$echarts = echarts
app.use(DataVVue3)
app.use(router)
app.use(ElementPlus)
app.use(pinia)
app.use(VueAMap)
app.use(VueAMapLoca)
app.mount('#app')
