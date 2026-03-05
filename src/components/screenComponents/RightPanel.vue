<template>
    <aside class="side-panel right-panel" :class="{ collapsed: isCollapsed }">
      <div class="panel-header">
        <span class="panel-title">
          <el-icon><DataAnalysis /></el-icon>
          实时监控
        </span>
        <el-icon class="collapse-btn" @click="toggleCollapse">
          <ArrowRight v-if="!isCollapsed" />
          <ArrowLeft v-else />
        </el-icon>
      </div>
  
      <div class="panel-content" v-show="!isCollapsed">
        <div class="stats-overview">
          <div class="stat-box" v-for="(stat, idx) in stats" :key="idx">
            <div class="stat-icon" :style="{ background: stat.color }">
              <el-icon :size="20" color="#fff">
                <component :is="stat.icon" />
              </el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stat.value }}</div>
              <div class="stat-label">{{ stat.label }}</div>
            </div>
          </div>
        </div>
  
        <div class="device-list-section">
          <h4>设备列表</h4>
          <div class="device-list">
            <div 
              v-for="dev in devices" 
              :key="dev.id"
              class="list-item"
              :class="{ active: selectedDeviceId === dev.id }"
              @click="$emit('deviceClick', dev)"
            >
              <!-- 移除状态指示灯 -->
              <div class="item-content">
                <div class="item-title">{{ dev.name }}</div>
                <div class="item-meta">
                  <span>{{ deviceTypeLabel[dev.type] }}</span>
                  <span class="divider">|</span>

                </div>
              </div>
              <el-icon><ArrowRight /></el-icon>
            </div>
          </div>
        </div>
  
        <div class="log-section">
          <h4>系统动态</h4>
          <div class="log-list">
            <div v-for="(log, idx) in logs" :key="idx" class="log-item">
              <div class="log-time">{{ log.time }}</div>
              <div class="log-content" :class="log.type">
                <el-icon><component :is="log.icon" /></el-icon>
                {{ log.message }}
              </div>
            </div>
          </div>
        </div>
      </div>
    </aside>
  </template>
  
  <script setup lang="ts">
  import { ref } from 'vue';
  import { 
    DataAnalysis, ArrowRight, ArrowLeft 
  } from '@element-plus/icons-vue';
  
  const props = defineProps<{
    stats: any[];
    devices: any[];
    logs: any[];
    selectedDeviceId?: string | number;
  }>();
  
  const emit = defineEmits(['deviceClick', 'collapse']);
  
  const isCollapsed = ref(false);
  
  const deviceTypeLabel: Record<string, string> = {
    'tn_device': '天牛',
    'fe_device': '飞蛾',
    'wt_device': '气象',
    'yb_device': '测报灯'
  };
  
  const toggleCollapse = () => {
    isCollapsed.value = !isCollapsed.value;
    emit('collapse', isCollapsed.value);
  };
  </script>
  
  <style scoped lang="scss">
  .side-panel {
    width: 280px;
    background: rgba(17, 34, 64, 0.7);
    border: 1px solid rgba(0, 242, 255, 0.2);
    border-radius: 12px;
    display: flex;
    flex-direction: column;
    transition: all 0.3s;
    overflow: hidden;
    
    &.collapsed {
      width: 48px;
      
      .panel-header {
        justify-content: center;
        padding: 12px 0;
        
        .panel-title { display: none; }
      }
    }
  
    .panel-header {
      padding: 16px;
      border-bottom: 1px solid rgba(0, 242, 255, 0.2);
      display: flex;
      justify-content: space-between;
      align-items: center;
      
      .panel-title {
        font-size: 14px;
        font-weight: 600;
        color: #00f2ff;
        display: flex;
        align-items: center;
        gap: 8px;
      }
  
      .collapse-btn {
        cursor: pointer;
        color: #8896b3;
        padding: 4px;
        border-radius: 4px;
        transition: all 0.3s;
        
        &:hover {
          color: #00f2ff;
          background: rgba(0, 242, 255, 0.1);
        }
      }
    }
  }
  
  .panel-content {
    flex: 1;
    padding: 16px;
    overflow-y: auto;
    
    .stats-overview {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 12px;
      margin-bottom: 24px;
      
      .stat-box {
        background: rgba(0,0,0,0.3);
        border-radius: 8px;
        padding: 12px;
        display: flex;
        align-items: center;
        gap: 12px;
        border: 1px solid rgba(255,255,255,0.05);
        
        .stat-icon {
          width: 40px;
          height: 40px;
          border-radius: 8px;
          display: flex;
          align-items: center;
          justify-content: center;
        }
  
        .stat-value {
          font-size: 18px;
          font-weight: 700;
          color: #e6f1ff;
        }
  
        .stat-label {
          font-size: 12px;
          color: #8896b3;
          margin-top: 2px;
        }
      }
    }
  }
  
  .device-list-section, .log-section {
    margin-bottom: 24px;
    
    h4 {
      font-size: 13px;
      color: #00f2ff;
      margin-bottom: 12px;
      text-transform: uppercase;
      letter-spacing: 1px;
    }
  }
  
  .device-list-section {
    flex: 1;
    display: flex;
    flex-direction: column;
    min-height: 0;
  }
  
  .device-list {
    display: flex;
    flex-direction: column;
    gap: 8px;
    max-height: 400px;
    overflow-y: auto;
    padding-right: 4px;
    
    &::-webkit-scrollbar {
      width: 4px;
    }
    
    &::-webkit-scrollbar-track {
      background: rgba(0,0,0,0.2);
      border-radius: 2px;
    }
    
    &::-webkit-scrollbar-thumb {
      background: rgba(0, 242, 255, 0.3);
      border-radius: 2px;
      
      &:hover {
        background: rgba(0, 242, 255, 0.5);
      }
    }
    
    .list-item {
      display: flex;
      align-items: center;
      gap: 12px;
      padding: 12px;
      background: rgba(0,0,0,0.2);
      border-radius: 8px;
      cursor: pointer;
      transition: all 0.3s;
      border: 1px solid transparent;
      flex-shrink: 0;
      
      &:hover, &.active {
        background: rgba(0, 242, 255, 0.1);
        border-color: rgba(0, 242, 255, 0.3);
      }
  
      .item-content {
        flex: 1;
        min-width: 0;
        
        .item-title {
          font-size: 13px;
          font-weight: 500;
          color: #e6f1ff;
          margin-bottom: 4px;
        }
  
        .item-meta {
          font-size: 11px;
          color: #8896b3;
          
          .divider {
            margin: 0 6px;
            opacity: 0.3;
          }
        }
      }
    }
  }
  
  .log-list {
    display: flex;
    flex-direction: column;
    gap: 10px;
    
    .log-item {
      font-size: 12px;
      padding: 10px;
      background: rgba(0,0,0,0.2);
      border-radius: 6px;
      border-left: 3px solid transparent;
      
      .log-time {
        color: #8896b3;
        font-size: 11px;
        margin-bottom: 4px;
        font-family: monospace;
      }
  
      .log-content {
        color: #e6f1ff;
        display: flex;
        align-items: center;
        gap: 6px;
        
        &.warning { border-left-color: #e6a23c; color: #e6a23c; }
        &.success { border-left-color: #67c23a; color: #67c23a; }
        &.info { border-left-color: #909399; color: #909399; }
      }
    }
  }
  </style>