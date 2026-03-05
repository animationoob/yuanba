<!-- ToLogin.vue -->
<template>
  <div class="login-container">
    <div class="particles" id="particles"></div>
    <div class="glow-effect"></div>
    
    <div class="login-wrapper">
      <div class="login-card">
        <div class="card-header-bar"></div>
        
        <div class="logo-section">
          <div class="logo-icon">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M12 2L2 7L12 12L22 7L12 2Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
              <path d="M2 17L12 22L22 17" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
              <path d="M2 12L12 17L22 12" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>
          <h2 class="login-title">智慧监测系统</h2>
          <p class="login-subtitle">Intelligent Monitoring System</p>
        </div>
        
        <el-form 
          ref="loginFormRef"
          :model="loginForm" 
          :rules="loginRules"
          class="login-form"
          @submit.prevent="handleLogin"
        >
          <el-form-item prop="username">
            <div class="input-group">
              <el-input 
                v-model="loginForm.username"
                placeholder="请输入用户名"
                size="large"
                class="custom-input"
              >
                <template #prefix>
                  <el-icon class="input-icon"><User /></el-icon>
                </template>
              </el-input>
              <div class="input-glow"></div>
            </div>
          </el-form-item>
          
          <el-form-item prop="password">
            <div class="input-group">
              <el-input 
                v-model="loginForm.password"
                type="password"
                placeholder="请输入密码"
                size="large"
                class="custom-input"
                show-password
              >
                <template #prefix>
                  <el-icon class="input-icon"><Lock /></el-icon>
                </template>
              </el-input>
              <div class="input-glow"></div>
            </div>
          </el-form-item>
          
          <el-form-item>
            <el-button 
              type="primary" 
              size="large" 
              :loading="loading"
              class="login-button"
              native-type="submit"
            >
              <span class="button-text">登录系统</span>
              <div class="button-shine"></div>
            </el-button>
          </el-form-item>
        </el-form>
        
        <transition name="fade-slide">
          <div v-if="errorMessage" class="error-message">
            <el-alert :title="errorMessage" type="error" show-icon :closable="false" effect="dark" />
          </div>
        </transition>
      </div>
    </div>
    
    <div class="decoration-lines">
      <div class="line line-1"></div>
      <div class="line line-2"></div>
      <div class="line line-3"></div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { User, Lock } from '@element-plus/icons-vue'
import axios from 'axios'
import config from '@/api/config.json'

const route = useRoute()
const router = useRouter()
const loginFormRef = ref()

const loginForm = reactive({
  username: '',
  password: ''
})

const loading = ref(false)
const errorMessage = ref('')

const loginRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

onMounted(() => {
  console.log('[LoginPage] 页面加载，当前localStorage:', {
    token: localStorage.getItem('token') ? '存在' : '不存在'
  })
  
  // 修改1：如果已登录，自动跳转到数据大屏 /screen
  if (localStorage.getItem('token')) {
    console.log('[LoginPage] 检测到已有Token，自动跳转数据大屏')
    router.push('/screen')
  }
})

const handleLogin = async () => {
  console.log('[Login] ========== 开始登录流程 ==========')
  
  const valid = await loginFormRef.value?.validate().catch(() => false)
  if (!valid) {
    console.log('[Login] 表单验证失败')
    return
  }

  loading.value = true
  errorMessage.value = ''
  
  try {
    console.log('[Login] 请求登录接口:', `${config.api.baseURL}/login`)
    
    const params = new URLSearchParams()
    params.append('username', loginForm.username)
    params.append('password', loginForm.password)
    
    const res = await axios.post(`${config.api.baseURL}/login`, params, {
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded'
      }
    })
    
    console.log('[Login] 收到响应:', res.data)

    const token = res.data.access_token
    
    if (!token) {
      console.error('[Login] 错误：响应中没有 access_token 字段')
      errorMessage.value = '登录响应格式错误'
      return
    }

    localStorage.setItem('token', token)
    console.log('[Login] Token存储成功:', token.substring(0, 10) + '...')
    
    ElMessage.success('登录成功')
    
    // 修改2：登录成功后默认跳转到数据大屏 /screen
    // 如果URL中有 redirect 参数则跳转到指定页面，否则默认跳转到 /screen
    const redirect = route.query.redirect as string || '/screen'
    console.log('[Login] 准备跳转到:', redirect)
    
    setTimeout(() => {
      router.push(redirect)
    }, 300)
    
  } catch (error: any) {
    console.error('[Login] 请求异常:', error)
    const msg = error.response?.data?.detail || error.message || '网络错误'
    errorMessage.value = msg
    ElMessage.error(msg)
  } finally {
    loading.value = false
    console.log('[Login] ========== 登录流程结束 ==========')
  }
}
</script>

<style scoped>
.login-container {
  position: relative;
  min-height: 100vh;
  overflow: hidden;
  background: linear-gradient(135deg, #0c0c1d 0%, #1a1a2e 50%, #16213e 100%);
  font-family: 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
}

.particles {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  z-index: 1;
  pointer-events: none;
}

.glow-effect {
  position: fixed;
  top: -50%;
  left: -50%;
  width: 200%;
  height: 200%;
  background: radial-gradient(circle, rgba(100, 150, 255, 0.1) 0%, transparent 70%);
  animation: pulse 6s ease-in-out infinite;
  z-index: 1;
}

@keyframes pulse {
  0%, 100% {
    transform: scale(1);
    opacity: 0.3;
  }
  50% {
    transform: scale(1.1);
    opacity: 0.5;
  }
}

.login-wrapper {
  position: relative;
  z-index: 2;
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  padding: 20px;
}

.login-card {
  position: relative;
  width: 25vw;
  padding: 40px;
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(12px);
  border-radius: 20px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3), 
              inset 0 0 20px rgba(100, 150, 255, 0.1);
  animation: cardAppear 0.6s ease-out;
}

@keyframes cardAppear {
  0% {
    opacity: 0;
    transform: translateY(30px) scale(0.95);
  }
  100% {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

.card-header-bar {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: linear-gradient(90deg, #00d4ff, #0099ff, #0066ff);
  border-radius: 20px 20px 0 0;
  animation: barGlow 2s ease-in-out infinite;
}

@keyframes barGlow {
  0%, 100% {
    box-shadow: 0 0 10px #00d4ff;
  }
  50% {
    box-shadow: 0 0 20px #00d4ff, 0 0 30px #0099ff;
  }
}

.logo-section {
  text-align: center;
  margin-bottom: 40px;
}

.logo-icon {
  width: 60px;
  height: 60px;
  margin: 0 auto 20px;
  color: #00d4ff;
  filter: drop-shadow(0 0 10px rgba(0, 212, 255, 0.5));
  animation: logoRotate 10s linear infinite;
}

@keyframes logoRotate {
  0% {
    transform: rotate(0deg);
  }
  100% {
    transform: rotate(360deg);
  }
}

.login-title {
  font-size: 28px;
  color: #ffffff;
  margin-bottom: 8px;
  font-weight: 600;
  letter-spacing: 1px;
}

.login-subtitle {
  font-size: 14px;
  color: rgba(255, 255, 255, 0.6);
  letter-spacing: 2px;
  text-transform: uppercase;
}

.input-group {
  position: relative;
  margin-bottom: 8px;
  width: 100%;
}

.custom-input :deep(.el-input__wrapper) {
  background: rgba(255, 255, 255, 0.08);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  box-shadow: none;
  transition: all 0.3s ease;
}

.custom-input :deep(.el-input__wrapper):hover {
  border-color: rgba(0, 212, 255, 0.5);
}

.custom-input :deep(.el-input__wrapper).is-focus {
  background: rgba(255, 255, 255, 0.12);
  border-color: #00d4ff;
  box-shadow: 0 0 0 2px rgba(0, 212, 255, 0.2);
}

.input-icon {
  font-size: 18px;
  color: rgba(255, 255, 255, 0.7);
}

.login-button {
  width: 100%;
  margin-top: 20px;
  position: relative;
  overflow: hidden;
  border-radius: 10px;
  background: linear-gradient(135deg, #00d4ff 0%, #0099ff 50%, #0066ff 100%);
  border: none;
  transition: all 0.3s ease;
}

.login-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 25px rgba(0, 212, 255, 0.3);
}

.button-text {
  position: relative;
  z-index: 2;
  font-size: 16px;
  font-weight: 500;
  letter-spacing: 1px;
}

.button-shine {
  position: absolute;
  top: -50%;
  left: -50%;
  width: 200%;
  height: 200%;
  background: linear-gradient(45deg, transparent, rgba(255, 255, 255, 0.3), transparent);
  transform: rotate(30deg);
  transition: all 0.6s ease;
  z-index: 1;
}

.login-button:hover .button-shine {
  transform: rotate(30deg) translate(50%, 50%);
}

.fade-slide-enter-active,
.fade-slide-leave-active {
  transition: all 0.3s ease;
}

.fade-slide-enter-from {
  opacity: 0;
  transform: translateY(-10px);
}

.fade-slide-leave-to {
  opacity: 0;
  transform: translateY(10px);
}

.error-message {
  margin-top: 20px;
}

.error-message :deep(.el-alert) {
  background: rgba(255, 77, 77, 0.15);
  border: 1px solid rgba(255, 77, 77, 0.3);
  border-radius: 10px;
  backdrop-filter: blur(5px);
}

.decoration-lines {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  height: 100px;
  pointer-events: none;
  z-index: 1;
}

.line {
  position: absolute;
  background: linear-gradient(90deg, transparent, rgba(0, 212, 255, 0.5), transparent);
  animation: lineMove 3s linear infinite;
}

.line-1 {
  bottom: 20px;
  left: 0;
  width: 100%;
  height: 1px;
  animation-delay: 0s;
}

.line-2 {
  bottom: 40px;
  left: 0;
  width: 80%;
  height: 2px;
  animation-delay: 1s;
}

.line-3 {
  bottom: 60px;
  left: 10%;
  width: 60%;
  height: 1px;
  animation-delay: 2s;
}

@keyframes lineMove {
  0% {
    transform: translateX(-100%);
  }
  100% {
    transform: translateX(100%);
  }
}

@media (max-width: 480px) {
  .login-card {
    width: 90%;
    padding: 30px 20px;
  }
  
  .login-title {
    font-size: 24px;
  }
}
</style>