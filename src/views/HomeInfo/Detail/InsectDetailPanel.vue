<template>
    <div class="insect-panel">
      <section class="card">
        <h3>🔍 最新识别结果</h3>
        <div class="latest-result">
          <img 
            :src="insectData.recentImage" 
            alt="最新虫情图片"
            class="result-image"
          />
          <div class="result-info">
            <h4>{{ insectData.mainInsect }}</h4>
            <p>置信度: {{ insectData.confidence }}%</p>
            <p>数量: {{ insectData.count }} 只</p>
            <p>时间: {{ insectData.detectTime }}</p>
          </div>
        </div>
      </section>
  
      <section class="card">
        <h3>📊 虫害统计分析</h3>
        <div class="statistics">
          <div class="chart-summary">
            <div 
              v-for="item in insectData.statistics" 
              :key="item.name"
              class="summary-item"
            >
              <div 
                class="color-bar"
                :style="{ backgroundColor: item.color }"
              ></div>
              <span class="insect-name">{{ item.name }}</span>
              <span class="insect-count">{{ item.count }}</span>
            </div>
          </div>
        </div>
      </section>
  
      <section class="card">
        <h3>🚨 预警阈值设置</h3>
        <div class="threshold-settings">
          <div 
            v-for="threshold in insectData.thresholds" 
            :key="threshold.id"
            class="setting-item"
          >
            <div class="setting-info">
              <span class="insect-type">{{ threshold.insectType }}</span>
              <span class="current-count">当前: {{ threshold.current }}/{{ threshold.max }} 只</span>
            </div>
            <div class="progress-bar">
              <div 
                class="progress-fill"
                :style="{ 
                  width: (threshold.current / threshold.max * 100) + '%',
                  backgroundColor: threshold.current >= threshold.max ? '#e53e1e' : '#38a169'
                }"
              ></div>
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
  
  const insectData = ref({
    recentImage: '/api/images/latest.jpg',
    mainInsect: '稻飞虱',
    confidence: 95.6,
    count: 23,
    detectTime: '2024-01-17 14:30:25',
    statistics: [
      { name: '稻飞虱', count: 156, color: '#e53e1e' },
      { name: '二化螟', count: 42, color: '#dd6b20' },
      { name: '稻纵卷叶螟', count: 18, color: '#38a169' }
    ],
    thresholds: [
      { id: 1, insectType: '稻飞虱', current: 23, max: 50 },
      { id: 2, insectType: '二化螟', current: 5, max: 20 }
    ]
  })
  </script>
  
  <style scoped>
  .latest-result {
    display: flex;
    gap: 20px;
    align-items: center;
  }
  
  .result-image {
    width: 200px;
    height: 150px;
    object-fit: cover;
    border-radius: 8px;
  }
  
  .result-info h4 {
    margin: 0 0 12px 0;
    color: #2d3748;
  }
  
  .statistics {
    padding: 16px;
  }
  
  .summary-item {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 12px;
  }
  
  .color-bar {
    width: 20px;
    height: 20px;
    border-radius: 4px;
  }
  
  .threshold-settings {
    display: flex;
    flex-direction: column;
    gap: 16px;
  }
  
  .setting-item {
    padding: 12px;
    background: #f8f9fa;
    border-radius: 8px;
  }
  
  .setting-info {
    display: flex;
    justify-content: space-between;
    margin-bottom: 8px;
  }
  </style>