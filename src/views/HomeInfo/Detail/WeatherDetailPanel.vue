<template>
    <div class="weather-panel">
      <section class="card">
        <h3>🌡️ 实时气象数据</h3>
        <div class="weather-grid">
          <div class="weather-item">
            <div class="icon">🌡️</div>
            <div class="info">
              <span class="label">温度</span>
              <span class="value">{{ weatherData.temperature }}°C</span>
            </div>
          </div>
          <div class="weather-item">
            <div class="icon">💧</div>
            <div class="info">
              <span class="label">湿度</span>
              <span class="value">{{ weatherData.humidity }}%</span>
            </div>
          </div>
          <div class="weather-item">
            <div class="icon">💨</div>
            <div class="info">
              <span class="label">风速</span>
              <span class="value">{{ weatherData.windSpeed }} m/s</span>
            </div>
          </div>
          <div class="weather-item">
            <div class="icon">🧭</div>
            <div class="info">
              <span class="label">风向</span>
              <span class="value">{{ weatherData.windDirection }}</span>
            </div>
          </div>
          <div class="weather-item">
            <div class="icon">🌧️</div>
            <div class="info">
              <span class="label">降雨量</span>
              <span class="value">{{ weatherData.rainfall }} mm</span>
            </div>
          </div>
          <div class="weather-item">
            <div class="icon">☀️</div>
            <div class="info">
              <span class="label">光照</span>
              <span class="value">{{ weatherData.sunlight }} lux</span>
            </div>
          </div>
        </div>
      </section>
  
      <section class="card">
        <h3>📊 24小时走势图</h3>
        <div class="trend-chart">
          <div class="chart-placeholder">
            气象数据趋势图表区域
          </div>
        </div>
      </section>
  
      <section class="card">
        <h3>⚠️ 预警信息</h3>
        <div class="alerts">
          <div 
            v-for="alert in weatherData.alerts" 
            :key="alert.id"
            class="alert-item"
            :class="alert.level"
          >
            <span class="alert-icon">⚠️</span>
            <div class="alert-content">
              <h4>{{ alert.title }}</h4>
              <p>{{ alert.description }}</p>
            </div>
          </div>
        </div>
      </section>
    </div>
  </template>
  
  <script setup lang="ts">
  import { ref } from 'vue'
  import type { DeviceInfo } from '@/api/device'
  
  defineProps<{
    deviceData: DeviceInfo
  }>()
  
  const weatherData = ref({
    temperature: 25.6,
    humidity: 68,
    windSpeed: 3.2,
    windDirection: '东北风',
    rainfall: 0,
    sunlight: 45000,
    alerts: [
      { id: 1, level: 'warning', title: '高温预警', description: '预计下午温度将达35°C' }
    ]
  })
  </script>
  
  <style scoped>
  .weather-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: 16px;
  }
  
  .weather-item {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 16px;
    background: #f8f9fa;
    border-radius: 8px;
  }
  
  .icon {
    font-size: 24px;
  }
  
  .info {
    display: flex;
    flex-direction: column;
  }
  
  .label {
    font-size: 12px;
    color: #718096;
  }
  
  .value {
    font-size: 18px;
    font-weight: bold;
    color: #2d3748;
  }
  
  .alerts {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }
  
  .alert-item {
    display: flex;
    gap: 12px;
    padding: 12px;
    border-radius: 8px;
  }
  
  .alert-item.warning {
    background: #fef5e7;
    border-left: 4px solid #dd6b20;
  }
  </style>