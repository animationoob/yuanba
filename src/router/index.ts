// index.ts（不变，已正确）
import { createRouter, createWebHistory } from 'vue-router'
import { ElMessage } from 'element-plus'
import Login from '@/views/ToLogin.vue'
import Home from '@/views/ToHome.vue'
import Screen from '@/views/ToScreen.vue' 
import home from '@/views/HomeInfo/appHome.vue'
import insect from '@/views/HomeInfo/appInsect.vue'
import note from '@/views/HomeInfo/appNote.vue'
import light from '@/views/HomeInfo/appLight.vue'
import weather from '@/views/HomeInfo/appTn.vue'
import trap from '@/views/HomeInfo/appTrap.vue'
import ana_light from '@/views/HomeInfo/appAnaLight.vue'
import ana_trap from '@/views/HomeInfo/appAnaTrap.vue'
import ana_weather from '@/views/HomeInfo/appAnaWeather.vue'
import seed from '@/views/HomeInfo/appSeed.vue'
import setlocal from '@/views/HomeInfo/appSetlocation.vue'
import setdevice from '@/views/HomeInfo/appSetdevice.vue'
import setuser from '@/views/HomeInfo/appSetuser.vue'
import compare from '@/views/HomeInfo/appCompareData.vue'
import lightDetail from '@/views/HomeInfo/appLightDetail.vue' 
import { adminDeviceAPI } from '@/api/adminDevice' 
import testpick from '@/views/HomeInfo/appTryPick.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: "/",
      redirect: "/home"
    },
    {
      path: "/testpick",
      component: testpick,
    },
    {
      path:"/login",
      component: Login,
    },
    {
      path:"/home",
      component:Home,
      children:[
        {
          path: 'photo',
          component: () => import('@/views/HomeInfo/appSetphoto.vue')
        },
        {
          path: 'Fe',
          component: () => import('@/views/HomeInfo/appFe.vue')
        },
        {
          path: 'Fe/:id',
          component: () => import('@/views/HomeInfo/appFeDetail.vue')
        },
        {
          path: 'Fe/:id/weather',
          component: () => import('@/views/HomeInfo/appFeWeatherDetail.vue')
        },
        {
          path: 'Tn/:id',
          component: () => import('@/views/HomeInfo/appTnDetail.vue')
        },
        {
          path: 'Wt',
          component: () => import('@/views/HomeInfo/appWt.vue')
        },
        {
          path: 'Wt/:id',
          component: () => import('@/views/HomeInfo/appWtDetail.vue')
        },
        {
          path: 'setfor',
          component: () => import('@/views/HomeInfo/appSetForecast.vue')
        },
        {
          path: 'forecast',
          component: () => import('@/views/HomeInfo/appYb.vue')
        },
        {
          path: 'Yb/:id',
          component: () => import('@/views/HomeInfo/appYbdetail.vue')
        },
        {
          path: '',
          component:home,
        },
        {
          path: 'seed',
          component:seed,
        },
        {
          path: 'insect',
          component: () => import('@/views/HomeInfo/appShowMod.vue')
        },
        {
          path:'note',
          component:note,
        },
        {
          path:'light',
          component:light,
        },
        {
          path:'light/:id',
          component:lightDetail, 
        },
        {
          path:'weather',
          component:weather,
        },
        {
          path:'ana_light',
          component:ana_light,
        },
        {
          path:'ana_trap',
          component:ana_trap,
        },  
        {
          path:'ana_weather',
          component:ana_weather,
        },
        {
          path:'setlocal',
          component:setlocal,
        },
        {
          path:'setdevice',
          component:setdevice,
        },
        {
          path:'setuser',
          component:setuser,
        },
        {
          path:'deleteall',
          component: () => import('@/views/HomeInfo/appDeleteAll.vue')
        },
        {
          path:'compare',
          component:compare,
        },

      ]
    },
    {
      path:"/screen",
      component:Screen,
      meta: { public: true }
    },
    {
      path:'/home/light/add',
      component: () => import('@/views/HomeInfo/appLightAdd.vue')
    },
  ]
})

// 白名单：不需要 token 验证就能访问的路由
const whiteList = ['/login', '/screen', '/404', '/testpick']

// 标记是否正在验证中，防止重复请求
let isVerifying = false

router.beforeEach(async (to, from, next) => {
  const token = localStorage.getItem('token')
  
  console.log(`[Router] To: ${to.path}, Token: ${token ? '有' : '无'}`)
  
  // 白名单直接放行
  if (['/login', '/screen', '/404'].includes(to.path)) {
    if (to.path === '/login' && token) {
      localStorage.removeItem('token')
      console.log('[Router] 清除旧Token，允许重新登录')
    }
    next()
    return
  }
  
  // 无 Token 拦截
  if (!token) {
    ElMessage.warning('请先登录')
    next('/login')
    return
  }
  
  // 验证 Token 有效性
  if (!isVerifying) {
    isVerifying = true
    try {
      await adminDeviceAPI.verifyToken()
      console.log('[Router] Token 验证通过')
      isVerifying = false
      next()
    } catch (error: any) {
      isVerifying = false
      const status = error.response?.status
      
      // 关键修复：区分 401 和 403
      if (status === 401) {
        // Token 真的过期/无效
        console.error('[Router] Token 过期 (401)，跳转登录')
        localStorage.removeItem('token')
        ElMessage.error('登录已过期，请重新登录')
        next('/login')
      } else if (status === 403) {
        // Token 有效，只是没权限访问该验证接口
        console.warn('[Router] Token 有效但无权限访问验证接口 (403)，仍放行')
        // 不清除 token，允许继续访问其他页面
        // 如果用户真的没权限，具体业务接口会返回 403，那时再处理
        next()
      } else {
        // 其他错误（500/网络错误等），保守起见放行，让业务层处理
        console.error('[Router] 验证请求异常:', status, error.message)
        next()
      }
    }
  }
})

export default router