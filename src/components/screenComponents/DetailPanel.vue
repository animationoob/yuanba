<template>
  <transition name="slide-up">
    <div class="detail-panel" v-if="show">
      <div class="detail-header">
        <div class="device-info-main">
          <h2>{{ device?.name }}</h2>
          <span class="device-code">{{ device?.code }}</span>
        </div>
        <div class="detail-actions">
          <el-button type="primary" @click="$emit('viewDetail')">
            <el-icon><ZoomIn /></el-icon>
            查看详情
          </el-button>
          <el-button circle @click="$emit('update:show', false)">
            <el-icon><Close /></el-icon>
          </el-button>
        </div>
      </div>

      <div class="detail-content" :class="{ 
        'weather-mode': isWeatherDevice, 
        'image-only-mode': !isWeatherDevice && isImageDevice 
      }">
        <!-- 仅气象设备显示指标卡片 -->
        <div 
          v-if="isWeatherDevice"
          class="metric-cards" 
          :class="{ 'weather-full': isWeatherDevice }"
        >
          <div 
            class="metric-card" 
            v-for="(metric, idx) in metrics" 
            :key="idx"
            :class="{ 'wind-card': metric.isWindDirection }"
          >
            <div class="metric-main">
              <div class="metric-icon" :style="{ color: metric.color }">
                <el-icon :size="24">
                  <component :is="metric.icon" />
                </el-icon>
              </div>
              <div class="metric-data">
                <div class="metric-value" :style="{ color: metric.color }">
                  <template v-if="metric.isWindDirection && metric.value !== '--'">
                    <span class="wind-number">{{ metric.value }}</span>
                    <span class="wind-text">{{ getWindDirectionText(metric.value) }}</span>
                  </template>
                  <template v-else>
                    {{ metric.value }}
                  </template>
                  <small v-if="!metric.isWindDirection">{{ metric.unit }}</small>
                </div>
                <div class="metric-label">{{ metric.label }}</div>
              </div>
            </div>
            
            <div v-if="metric.isWindDirection" class="wind-compass">
              <svg viewBox="0 0 100 100" class="compass-svg">
                <circle cx="50" cy="50" r="45" fill="none" stroke="rgba(0,242,255,0.3)" stroke-width="2"/>
                <g v-for="n in 8" :key="n" :transform="`rotate(${n * 45} 50 50)`">
                  <line x1="50" y1="8" x2="50" y2="15" stroke="rgba(0,242,255,0.5)" stroke-width="2"/>
                </g>
                <text x="50" y="18" text-anchor="middle" fill="#00f2ff" font-size="8" font-weight="bold">N</text>
                <text x="82" y="52" text-anchor="middle" fill="#8896b3" font-size="6">E</text>
                <text x="50" y="88" text-anchor="middle" fill="#8896b3" font-size="6">S</text>
                <text x="18" y="52" text-anchor="middle" fill="#8896b3" font-size="6">W</text>
                <g class="compass-needle" :transform="`rotate(${getWindRotation(metric.value)} 50 50)`">
                  <polygon points="50,15 45,50 50,45 55,50" fill="#67c23a" opacity="0.8"/>
                  <polygon points="50,85 45,50 50,55 55,50" fill="#f56c6c" opacity="0.6"/>
                  <circle cx="50" cy="50" r="3" fill="#00f2ff"/>
                </g>
              </svg>
            </div>
            
            <div v-else class="metric-trend" :class="metric.trend">
              {{ metric.trend === 'up' ? '↑' : '↓' }} {{ metric.change }}%
            </div>
          </div>
        </div>

        <!-- 非气象设备（白蛾、天牛、测报灯）仅显示图片轮播，且占据全宽 -->
        <div v-if="!isWeatherDevice" class="image-carousel" :class="{ 'image-only': isImageDevice }">
          <h4>最新拍摄</h4>
          <el-carousel 
            :height="isImageDevice ? '280px' : '200px'" 
            :type="isImageDevice ? '' : 'card'" 
            :interval="5000"
          >
            <el-carousel-item v-for="img in images" :key="img.imageid">
              <div class="carousel-image" @click="$emit('previewImage', img)">
                <img :src="getImagePath(img.imgpath)" :alt="img.time" />
                <div class="image-overlay">
                  <span>{{ formatTime(img.time) }}</span>
                  <span class="count-badge">数量: {{ img.quantity }}</span>
                </div>
              </div>
            </el-carousel-item>
          </el-carousel>
        </div>
      </div>
    </div>
  </transition>
</template>

<script setup lang="ts">
import { computed } from 'vue';
import { ZoomIn, Close } from '@element-plus/icons-vue';

const props = defineProps<{
  show: boolean;
  device: any;
  metrics: any[];
  images: any[];
}>();

defineEmits(['update:show', 'viewDetail', 'previewImage']);

const isWeatherDevice = computed(() => {
  return props.device?.type === 'wt_device' || 
         props.device?.deviceType === 'wt_device';
});

const isYbDevice = computed(() => {
  return props.device?.type === 'yb_device' || 
         props.device?.deviceType === 'yb_device';
});

// 新增：判断是否为纯图片设备（白蛾、天牛、测报灯）
const isImageDevice = computed(() => {
  const type = props.device?.type || props.device?.deviceType || '';
  return ['fe_device', 'tn_device', 'yb_device'].includes(type);
});

const getWindRotation = (value: number | string): number => {
  if (value === '--' || value === undefined || value === null) return 0;
  const num = Number(value);
  if (isNaN(num)) return 0;
  if (num > 8) return num;
  if (num >= 1 && num <= 8) {
    const directions = [0, 45, 90, 135, 180, 225, 270, 315];
    return directions[num - 1] || 0;
  }
  return 0;
};

const getWindDirectionText = (value: number | string): string => {
  if (value === '--' || value === undefined || value === null) return '';
  const num = Number(value);
  if (isNaN(num)) return '';
  if (num > 8) {
    const directions = ['北', '东北', '东', '东南', '南', '西南', '西', '西北'];
    const index = Math.round(num / 45) % 8;
    return directions[index];
  }
  const directions = ['北', '东北', '东', '东南', '南', '西南', '西', '西北'];
  return directions[num - 1] || '';
};

const getImagePath = (imgPath: string) => {
  if (!imgPath) return ''
  if (imgPath.startsWith('http')) return imgPath
  
  // YB 设备：使用提取 /data/images 关键部分的逻辑
  if (isYbDevice.value) {
    if (imgPath.includes('/data/images')) {
      const index = imgPath.indexOf('/data/images')
      const relativePath = imgPath.substring(index)
      return `/yuanbaApi${relativePath}`
    }
    if (imgPath.startsWith('/data/images')) return `/yuanbaApi${imgPath}`
    return `/yuanbaApi/data/images${imgPath.startsWith('/') ? '' : '/'}${imgPath}`
  }
  
  // FE/TN 设备：保持原来的处理方式
  if (imgPath.startsWith('/data/images')) return `/yuanbaApi${imgPath}`
  return `/yuanbaApi/data/images${imgPath.startsWith('/') ? '' : '/'}${imgPath}`
};

const formatTime = (time: string) => {
  return new Date(time).toLocaleString('zh-CN');
};
</script>

<style scoped lang="scss">
.detail-panel {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 40%;
  background: linear-gradient(to top, rgba(10,25,47,0.98), rgba(17,34,64,0.95));
  border-top: 2px solid #00f2ff;
  box-shadow: 0 -10px 40px rgba(0,0,0,0.8);
  z-index: 50;
  display: flex;
  flex-direction: column;
  backdrop-filter: blur(20px);

  .detail-header {
    padding: 16px 24px;
    border-bottom: 1px solid rgba(0, 242, 255, 0.2);
    display: flex;
    justify-content: space-between;
    align-items: center;
    
    .device-info-main {
      display: flex;
      align-items: center;
      gap: 16px;
      
      h2 {
        margin: 0;
        font-size: 20px;
        color: #00f2ff;
      }

      .device-code {
        color: #8896b3;
        font-family: monospace;
        font-size: 14px;
      }
    }

    .detail-actions {
      display: flex;
      gap: 12px;
    }
  }

  .detail-content {
    flex: 1;
    padding: 20px;
    display: flex;
    gap: 24px;
    overflow: hidden;
    
    &.weather-mode {
      flex-direction: column;
      
      .metric-cards {
        flex: 1;
        margin-bottom: 0;
      }
    }

    // 新增：纯图片模式样式
    &.image-only-mode {
      .image-carousel {
        flex: 1;
        max-width: 100%;
        width: 100%;
        
        :deep(.el-carousel) {
          width: 100%;
        }
        
        :deep(.el-carousel__container) {
          height: 280px !important;
        }
        
        .carousel-image {
          height: 280px;
          
          img {
            object-fit: contain;
            background: rgba(0,0,0,0.5);
          }
        }
      }
    }
  }
}

.metric-cards {
  display: flex;
  gap: 16px;
  margin-bottom: 20px;
  flex: 1;
  
  &.weather-full {
    .metric-card {
      flex: 1;
      min-height: 120px;
    }
  }
  
  .metric-card {
    flex: 1;
    background: rgba(0,0,0,0.3);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 10px;
    padding: 16px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    position: relative;
    overflow: hidden;
    
    &::before {
      content: '';
      position: absolute;
      top: 0;
      left: 0;
      width: 100%;
      height: 2px;
      background: linear-gradient(90deg, transparent, currentColor, transparent);
      opacity: 0.5;
    }

    &.wind-card {
      background: rgba(103, 194, 58, 0.05);
      border-color: rgba(103, 194, 58, 0.3);
      
      .metric-main {
        flex-direction: column;
        align-items: flex-start;
        gap: 8px;
      }
      
      .metric-data {
        .metric-value {
          display: flex;
          align-items: baseline;
          gap: 8px;
          
          .wind-number {
            font-size: 32px;
            font-weight: 700;
            font-family: 'Courier New', monospace;
          }
          
          .wind-text {
            font-size: 14px;
            opacity: 0.8;
          }
        }
      }
    }
    
    .metric-main {
      display: flex;
      align-items: center;
      gap: 12px;
      z-index: 1;
    }

    .metric-data {
      flex: 1;
      
      .metric-value {
        font-size: 28px;
        font-weight: 700;
        font-family: 'Courier New', monospace;
        
        small {
          font-size: 14px;
          opacity: 0.8;
          margin-left: 4px;
        }
      }

      .metric-label {
        font-size: 12px;
        color: #8896b3;
        margin-top: 4px;
      }
    }

    .metric-trend {
      font-size: 12px;
      font-weight: 600;
      align-self: flex-end;
      
      &.up { color: #f56c6c; }
      &.down { color: #67c23a; }
    }
    
    .wind-compass {
      position: absolute;
      right: 12px;
      top: 50%;
      transform: translateY(-50%);
      width: 80px;
      height: 80px;
      
      .compass-svg {
        width: 100%;
        height: 100%;
        animation: fadeIn 0.5s ease-in;
        
        .compass-needle {
          transition: transform 0.8s cubic-bezier(0.4, 0, 0.2, 1);
          transform-origin: center;
        }
      }
    }
  }
}

@keyframes fadeIn {
  from { opacity: 0; transform: scale(0.8); }
  to { opacity: 1; transform: scale(1); }
}

.image-carousel {
  flex: 1;
  max-width: 60%;
  
  h4 {
    margin: 0 0 12px 0;
    font-size: 14px;
    color: #8896b3;
  }
  
  &.image-only {
    max-width: 100%;
    
    h4 {
      font-size: 16px;
      color: #00f2ff;
      margin-bottom: 16px;
      padding-left: 8px;
      border-left: 3px solid #00f2ff;
    }
    
    :deep(.el-carousel__item) {
      border-radius: 8px;
      overflow: hidden;
      box-shadow: 0 4px 20px rgba(0,0,0,0.5);
    }
  }
  
  .carousel-image {
    position: relative;
    height: 100%;
    border-radius: 8px;
    overflow: hidden;
    cursor: pointer;
    
    img {
      width: 100%;
      height: 100%;
      object-fit: cover;
    }
    
    .image-overlay {
      position: absolute;
      bottom: 0;
      left: 0;
      right: 0;
      background: linear-gradient(to top, rgba(0,0,0,0.8), transparent);
      padding: 20px 12px 12px;
      color: white;
      font-size: 12px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      
      .count-badge {
        background: #ff3860;
        padding: 2px 8px;
        border-radius: 10px;
        font-weight: 600;
      }
    }
  }
}

.slide-up-enter-active, .slide-up-leave-active {
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.slide-up-enter-from, .slide-up-leave-to {
  transform: translateY(100%);
  opacity: 0;
}
</style>