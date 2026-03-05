<template>
    <div class="light-panel">
      <section class="card">
        <h3>📊 光照监测数据</h3>
        <div class="data-grid">
          <div class="data-item">
            <span class="label">光照强度</span>
            <span class="value">{{ lightData.intensity }} lux</span>
          </div>
          <div class="data-item">
            <span class="label">光谱分布</span>
            <span class="value">{{ lightData.spectrum }}</span>
          </div>
          <div class="data-item">
            <span class="label">工作时间</span>
            <span class="value">{{ lightData.workHours }} 小时</span>
          </div>
        </div>
      </section>
  
      <section class="card">
        <h3>🦟 诱虫统计</h3>
        <div class="insect-stats">
          <div class="stat-box">
            <h4>今日诱虫</h4>
            <p class="number">{{ lightData.todayInsects }}</p>
          </div>
          <div class="stat-box">
            <h4>本周总计</h4>
            <p class="number">{{ lightData.weeklyInsects }}</p>
          </div>
        </div>
      </section>
  
      <section class="card">
        <h3>📈 趋势图表</h3>
        <div class="chart-container">
          <canvas ref="lightChart"></canvas>
        </div>
      </section>
    </div>
  </template>
  
  <script setup lang="ts">
  import { ref, onMounted } from 'vue'
  import type { DeviceInfo } from '@/api/device'
  
  // 接收基础设备数据
  const props = defineProps<{
    deviceData: DeviceInfo
  }>()
  
  // 测报灯特有数据（实际应从API获取）
  const lightData = ref({
    intensity: 1250,
    spectrum: 'UV-365nm',
    workHours: 8.5,
    todayInsects: 156,
    weeklyInsects: 1023
  })
  
  onMounted(() => {
    // 这里可以调用API获取测报灯专属数据
    console.log('测报灯组件加载:', props.deviceData.id)
  })
  </script>
  
  <style scoped>
  .light-panel {
    display: flex;
    flex-direction: column;
    gap: 20px;
  }
  
  .data-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 16px;
  }
  
  .data-item {
    display: flex;
    justify-content: space-between;
    padding: 12px;
    background: #f8f9fa;
    border-radius: 8px;
  }
  
  .insect-stats {
    display: flex;
    gap: 20px;
  }
  
  .stat-box {
    flex: 1;
    text-align: center;
    padding: 20px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border-radius: 12px;
  }
  
  .stat-box h4 {
    margin: 0 0 8px 0;
    font-size: 14px;
    opacity: 0.9;
  }
  
  .stat-box .number {
    margin: 0;
    font-size: 32px;
    font-weight: bold;
  }
  </style>