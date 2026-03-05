<template>
  <header class="cyber-header">
    <div class="header-left">
      <div class="logo-pulse">
        <span class="logo-icon">◈</span>
        <h1>虫情监测指挥中心</h1>
      </div>
    </div>
    <div class="header-center">
      <div class="digital-clock">{{ currentTime }}</div>
      <div class="location-tag">
        <el-icon><MapLocation /></el-icon>
        {{ currentCity }}
      </div>
    </div>
    <div class="header-right">
      <!-- 新增：前往主页按钮 -->
      <el-button type="success" class="cyber-btn-home" @click="goHome">
        <el-icon><HomeFilled /></el-icon>
        主页
      </el-button>
      <el-button type="primary" class="cyber-btn" @click="$emit('refresh')">
        <el-icon><Refresh /></el-icon>
        数据刷新
      </el-button>
      <el-button class="cyber-btn-secondary" @click="$emit('toggleFullscreen')">
        <el-icon><FullScreen /></el-icon>
      </el-button>
    </div>
  </header>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router';
import { MapLocation, Refresh, FullScreen, HomeFilled } from '@element-plus/icons-vue';

const router = useRouter();

defineProps<{
  currentTime: string;
  currentCity: string;
  warningCount: number;
}>();

defineEmits(['refresh', 'toggleFullscreen']);

// 新增：跳转到主页方法
const goHome = () => {
  router.push('/home');
};
</script>

<style scoped lang="scss">
.cyber-header {
  height: 60px;
  background: rgba(10, 25, 47, 0.95);
  border-bottom: 1px solid rgba(0, 242, 255, 0.3);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  position: relative;
  z-index: 100;
  box-shadow: 0 2px 20px rgba(0, 0, 0, 0.5);

  .header-left {
    display: flex;
    align-items: center;
    gap: 32px;

    .logo-pulse {
      display: flex;
      align-items: center;
      gap: 12px;
      
      .logo-icon {
        font-size: 24px;
        color: #00f2ff;
        animation: pulse 2s infinite;
        text-shadow: 0 0 10px #00f2ff;
      }

      h1 {
        font-size: 20px;
        font-weight: 600;
        margin: 0;
        background: linear-gradient(90deg, #e6f1ff, #00c6ff);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        letter-spacing: 2px;
      }
    }
  }

  .header-center {
    text-align: center;
    
    .digital-clock {
      font-size: 18px;
      font-weight: 600;
      color: #00f2ff;
      font-family: 'Courier New', monospace;
      letter-spacing: 2px;
      text-shadow: 0 0 10px rgba(0, 242, 255, 0.5);
    }

    .location-tag {
      font-size: 12px;
      color: #8896b3;
      margin-top: 2px;
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 4px;
    }
  }

  .header-right {
    display: flex;
    gap: 12px;
  }
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.6; }
}

.cyber-btn {
  background: linear-gradient(90deg, rgba(0,242,255,0.2), rgba(0,198,255,0.2));
  border: 1px solid #00f2ff;
  color: #00f2ff;
  transition: all 0.3s;
  
  &:hover {
    background: rgba(0,242,255,0.3);
    box-shadow: 0 0 20px rgba(0,242,255,0.4);
    transform: translateY(-1px);
  }
}

.cyber-btn-secondary {
  background: rgba(255,255,255,0.05);
  border: 1px solid rgba(255,255,255,0.2);
  color: #8896b3;
  
  &:hover {
    border-color: #e6f1ff;
    color: #e6f1ff;
  }
}

// 新增：主页按钮样式
.cyber-btn-home {
  background: linear-gradient(90deg, rgba(103, 194, 58, 0.2), rgba(133, 206, 97, 0.2));
  border: 1px solid #67c23a;
  color: #67c23a;
  transition: all 0.3s;
  
  &:hover {
    background: rgba(103, 194, 58, 0.3);
    box-shadow: 0 0 20px rgba(103, 194, 58, 0.4);
    transform: translateY(-1px);
  }
}
</style>