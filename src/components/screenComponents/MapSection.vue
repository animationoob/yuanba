<template>
    <div class="map-section" :class="{ expanded: showDetail }">
      <div class="section-header glass">
        <span class="section-title">
          <el-icon><Location /></el-icon>
          设备分布地图
        </span>
        <div class="map-tools">
          <el-radio-group :model-value="layer" @update:model-value="$emit('update:layer', $event)" size="small">
            <el-radio-button label="satellite">卫星</el-radio-button>
            <el-radio-button label="vector">矢量</el-radio-button>
          </el-radio-group>
          <el-button link @click="$emit('resetView')">
            <el-icon><Aim /></el-icon>
          </el-button>
        </div>
      </div>
      
      <div class="map-container">
        <slot name="map"></slot>
        
        <div class="map-overlay top-left">
          <div class="data-card mini">
            <div class="card-label">当前视野设备</div>
            <div class="card-value">{{ visibleDevicesCount }}</div>
          </div>
        </div>
      </div>
    </div>
  </template>
  
  <script setup lang="ts">
  import { Location, Aim } from '@element-plus/icons-vue';
  
  defineProps<{
    showDetail: boolean;
    layer: string;
    visibleDevicesCount: number;
  }>();
  
  defineEmits(['update:layer', 'resetView']);
  </script>
  
  <style scoped lang="scss">
  .map-section {
    flex: 1.2;
    min-height: 0;
    background: rgba(17, 34, 64, 0.7);
    border: 1px solid rgba(0, 242, 255, 0.2);
    border-radius: 12px;
    display: flex;
    flex-direction: column;
    position: relative;
    
    &.expanded {
      flex: 1;
    }
  
    .section-header {
      padding: 12px 16px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-bottom: 1px solid rgba(0, 242, 255, 0.2);
      border-radius: 12px 12px 0 0;
      
      .section-title {
        font-size: 14px;
        font-weight: 600;
        color: #00f2ff;
        display: flex;
        align-items: center;
        gap: 8px;
      }
  
      .map-tools {
        display: flex;
        gap: 12px;
        align-items: center;
      }
    }
  
    .map-container {
      flex: 1;
      position: relative;
      border-radius: 0 0 12px 12px;
      overflow: hidden;
    }
  
    .map-overlay {
      position: absolute;
      z-index: 10;
      
      &.top-left {
        top: 16px;
        left: 16px;
      }
    }
  }
  
  .data-card {
    background: rgba(0,0,0,0.7);
    border: 1px solid #00f2ff;
    border-radius: 8px;
    padding: 12px 16px;
    backdrop-filter: blur(10px);
    
    &.mini {
      min-width: 120px;
    }
  
    .card-label {
      font-size: 12px;
      color: #8896b3;
      margin-bottom: 4px;
    }
  
    .card-value {
      font-size: 20px;
      font-weight: 700;
      color: #00f2ff;
      font-family: 'Courier New', monospace;
    }
  }
  
  .glass {
    background: rgba(17, 34, 64, 0.7);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(255, 255, 255, 0.1);
  }
  
  :deep(.el-radio-button__inner) {
    background: rgba(0,0,0,0.3);
    border-color: rgba(0,242,255,0.3);
    color: #8896b3;
    
    &:hover {
      color: #00f2ff;
    }
  }
  
  :deep(.el-radio-button__original-radio:checked + .el-radio-button__inner) {
    background: rgba(0,242,255,0.2);
    border-color: #00f2ff;
    color: #00f2ff;
    box-shadow: 0 0 10px rgba(0,242,255,0.3);
  }
  </style>