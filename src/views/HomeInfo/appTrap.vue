<template>
    <div class="device-management">
      <!-- 头部区域 -->
      <header class="header">
        <div class="logo-section">
          <div class="logo-text">
            <h1>设备监控管理系统</h1>
            <p>实时监控与管理所有设备状态</p>
          </div>
        </div>
        
        <!-- 统计卡片 -->
        <div class="stats-container">
          <div class="stat-card">
            <h3>{{ totalDevices }}</h3>
            <p>总设备数</p>
          </div>
          <div class="stat-card online">
            <h3>{{ onlineDevices }}</h3>
            <p>在线设备</p>
          </div>
          <div class="stat-card offline">
            <h3>{{ offlineDevices }}</h3>
            <p>离线设备</p>
          </div>
          <div class="stat-card warning">
            <h3>{{ warningDevices }}</h3>
            <p>警告设备</p>
          </div>
        </div>
      </header>
      
      <!-- 主要内容区 -->
      <main class="main-content">
        <!-- 设备网格 -->
        <div class="device-grid">
          <div 
            v-for="device in devices" 
            :key="device.id" 
            class="device-card"
            @click="goToDeviceDetail(device.id)"
          >
            <!-- 设备图片与状态 -->
            <div class="device-header">
              <div class="device-image-wrapper">
                <img 
                  :src="imageAssets[device.imageKey] || imageAssets.default" 
                  :alt="device.name"
                  class="device-img"
                  @error="(e) => handleImageError(e, device)"
                />
                <div class="status-badge" :class="device.status">
                  {{ getStatusText(device.status) }}
                </div>
              </div>
            </div>
            
            <!-- 设备基本信息 -->
            <div class="device-info">
              <h3 class="device-name">{{ device.name }}</h3>
              <div class="info-row">
                <i class="icon-device-type"></i>
                <span>{{ device.type }}</span>
              </div>
              <div class="info-row">
                <i class="icon-location"></i>
                <span>{{ device.location }}</span>
              </div>
            </div>
            
            <!-- 设备状态详情 -->
            <div class="device-status-details">
              <div class="detail-row">
                <span class="label">状态:</span>
                <span class="value" :class="device.status">{{ getStatusText(device.status) }}</span>
              </div>
              <div class="detail-row">
                <span class="label">CPU使用率:</span>
                <span class="value">{{ device.cpuUsage.toFixed(1) }}%</span>
              </div>
              <div class="detail-row">
                <span class="label">内存使用率:</span>
                <span class="value">{{ device.memoryUsage.toFixed(1) }}%</span>
              </div>
              <div class="detail-row">
                <span class="label">最后在线:</span>
                <span class="value">{{ device.lastOnline }}</span>
              </div>
            </div>
            
            <!-- 设备底部 -->
            <div class="device-footer">
              <span class="device-id">ID: {{ device.id }}</span>
              <button class="detail-button" @click.stop="goToDeviceDetail(device.id)">
                查看详情
              </button>
            </div>
          </div>
        </div>
        
        <!-- 空状态提示 -->
        <div v-if="devices.length === 0" class="empty-state">
          <h3>暂无设备数据</h3>
          <p>请添加设备或检查数据连接</p>
        </div>
      </main>
    </div>
  </template>
  
  <script setup lang="ts">
  import { ref, computed, onMounted, onUnmounted } from 'vue'
  import { useRouter } from 'vue-router'
  
  // 导入静态图片资源 (Vite 正确方式)
  import defaultImage from '@/assets/photos/Tndevice.png'
  
  
  // 定义图片资源映射
  const imageAssets = {
    default: defaultImage,
    homeBg: defaultImage,
   
  }
  
  // 设备类型接口
  interface Device {
    id: string
    name: string
    type: string
    location: string
    status: 'online' | 'offline' | 'warning'
    cpuUsage: number
    memoryUsage: number
    lastOnline: string
    ip: string
    mac: string
    imageKey: keyof typeof imageAssets // 使用图片key而非路径
  }
  
  // 初始化设备数据
  const devices = ref<Device[]>([
    {
      id: "DEV-001",
      name: "测报灯1",
      type: "测报灯",
      location: "农业园区A区",
      status: "online",
      cpuUsage: 42.0,
      memoryUsage: 68.0,
      lastOnline: "刚刚",
      ip: "192.168.1.101",
      mac: "00:1A:2B:3C:4D:5E",
      imageKey: "homeBg"
    },
    {
      id: "DEV-002",
      name: "测报灯2",
      type: "测报灯",
      location: "农业园区B区",
      status: "online",
      cpuUsage: 12.5,
      memoryUsage: 24.3,
      lastOnline: "2分钟前",
      ip: "192.168.1.102",
      mac: "00:1A:2B:3C:4D:5F",
      imageKey: "homeBg"
    },
    {
      id: "DEV-003",
      name: "测报灯3",
      type: "测报灯",
      location: "农业园区C区",
      status: "warning",
      cpuUsage: 78.8,
      memoryUsage: 65.2,
      lastOnline: "5分钟前",
      ip: "192.168.1.103",
      mac: "00:1A:2B:3C:4D:60",
      imageKey: "homeBg"
    },
    {
      id: "DEV-004",
      name: "测报灯4",
      type: "测报灯",
      location: "农业园区D区",
      status: "online",
      cpuUsage: 22.1,
      memoryUsage: 45.7,
      lastOnline: "1小时前",
      ip: "192.168.1.104",
      mac: "00:1A:2B:3C:4D:61",
      imageKey: "homeBg"
    },
    {
      id: "DEV-005",
      name: "测报灯5",
      type: "测报灯",
      location: "农业园区E区",
      status: "offline",
      cpuUsage: 0.0,
      memoryUsage: 0.0,
      lastOnline: "3天前",
      ip: "192.168.1.105",
      mac: "00:1A:2B:3C:4D:62",
      imageKey: "homeBg"
    },
    {
      id: "DEV-006",
      name: "测报灯6",
      type: "测报灯",
      location: "农业园区F区",
      status: "online",
      cpuUsage: 8.9,
      memoryUsage: 12.4,
      lastOnline: "30分钟前",
      ip: "192.168.1.106",
      mac: "00:1A:2B:3C:4D:63",
      imageKey: "homeBg"
    },
    {
      id: "DEV-007",
      name: "测报灯7",
      type: "测报灯",
      location: "农业园区G区",
      status: "online",
      cpuUsage: 35.2,
      memoryUsage: 40.8,
      lastOnline: "10分钟前",
      ip: "192.168.1.107",
      mac: "00:1A:2B:3C:4D:64",
      imageKey: "homeBg"
    },
    {
      id: "DEV-008",
      name: "测报灯8",
      type: "测报灯",
      location: "农业园区H区",
      status: "warning",
      cpuUsage: 65.7,
      memoryUsage: 80.1,
      lastOnline: "15分钟前",
      ip: "192.168.1.108",
      mac: "00:1A:2B:3C:4D:65",
      imageKey: "homeBg"
    }
  ])
  
  // 路由实例
  const router = useRouter()
  
  // 计算属性 - 设备统计
  const totalDevices = computed(() => devices.value.length)
  const onlineDevices = computed(() => devices.value.filter(d => d.status === 'online').length)
  const offlineDevices = computed(() => devices.value.filter(d => d.status === 'offline').length)
  const warningDevices = computed(() => devices.value.filter(d => d.status === 'warning').length)
  
  // 方法 - 获取状态文本
  const getStatusText = (status: string): string => {
    const statusMap = {
      online: '在线',
      offline: '离线',
      warning: '警告'
    }
    return statusMap[status as keyof typeof statusMap] || '未知'
  }
  
  // 方法 - 跳转到设备详情
  const goToDeviceDetail = (deviceId: string): void => {
    try {
      router.push(`/device/${deviceId}`)
    } catch (error) {
      console.error('跳转设备详情失败:', error)
      // 降级处理 - 如果路由不存在则提示
      alert(`无法跳转到设备 ${deviceId} 的详情页面，请检查路由配置`)
    }
  }
  
  // 方法 - 处理图片加载错误
  const handleImageError = (event: Event, device: Device): void => {
    const imgElement = event.target as HTMLImageElement
    imgElement.src = imageAssets.default
    imgElement.alt = `${device.name} - 图片加载失败`
    console.warn(`设备 ${device.id} 的图片加载失败，已替换为默认图片`)
  }
  
  // 方法 - 模拟设备状态更新
  const updateDeviceStatus = (): void => {
    devices.value.forEach(device => {
      // 跳过离线设备
      if (device.status === 'offline') return
      
      // 随机改变状态
      const randomValue = Math.random()
      
      // 在线 -> 警告 (10% 概率)
      if (device.status === 'online' && randomValue > 0.9) {
        device.status = 'warning'
        device.cpuUsage = Math.min(100, device.cpuUsage + 20 + Math.random() * 10)
        device.memoryUsage = Math.min(100, device.memoryUsage + 15 + Math.random() * 5)
      }
      // 警告 -> 在线 (30% 概率)
      else if (device.status === 'warning' && randomValue > 0.7) {
        device.status = 'online'
        device.cpuUsage = Math.max(5, device.cpuUsage - 15 - Math.random() * 5)
        device.memoryUsage = Math.max(10, device.memoryUsage - 10 - Math.random() * 3)
      }
      
      // 轻微波动
      if (device.status !== 'offline') {
        device.cpuUsage = Math.max(5, Math.min(100, device.cpuUsage + (Math.random() * 4 - 2)))
        device.memoryUsage = Math.max(10, Math.min(100, device.memoryUsage + (Math.random() * 3 - 1.5)))
      }
    })
  }
  
  // 生命周期 - 挂载时启动定时器
  let statusInterval: number | null = null
  let timeUpdateInterval: number | null = null
  
  onMounted(() => {
    // 每5秒更新一次设备状态
    statusInterval = window.setInterval(updateDeviceStatus, 5000)
    
    console.log('设备监控系统已启动，开始实时更新设备状态')
  })
  
  // 生命周期 - 卸载时清理定时器
  onUnmounted(() => {
    if (statusInterval) clearInterval(statusInterval)
    if (timeUpdateInterval) clearInterval(timeUpdateInterval)
    
    console.log('设备监控系统已停止，定时器已清理')
  })
  </script>
  
  <style scoped>
  /* 全局样式重置与基础样式 */
  .device-management {
    width: 100%;
    min-height: 100vh;
    padding: 20px;
    box-sizing: border-box;
    background-color: #f5f7fa;
    font-family: 'Helvetica Neue', Arial, sans-serif;
    max-width: 1400px;
    margin: 0 auto;
  }
  
  /* 头部样式 */
  .header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 20px 0;
    margin-bottom: 30px;
    border-bottom: 1px solid #e1e4e8;
    flex-wrap: wrap;
    gap: 20px;
  }
  
  .logo-section {
    flex: 1;
    min-width: 280px;
  }
  
  .logo-text h1 {
    font-size: 24px;
    color: #2d3748;
    margin: 0 0 8px 0;
    font-weight: 600;
  }
  
  .logo-text p {
    font-size: 14px;
    color: #718096;
    margin: 0;
  }
  
  /* 统计卡片样式 */
  .stats-container {
    display: flex;
    gap: 15px;
    flex-wrap: wrap;
    justify-content: flex-end;
  }
  
  .stat-card {
    background: white;
    border-radius: 8px;
    padding: 15px 20px;
    min-width: 100px;
    text-align: center;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
    transition: transform 0.2s ease;
  }
  
  .stat-card:hover {
    transform: translateY(-3px);
  }
  
  .stat-card h3 {
    font-size: 24px;
    margin: 0 0 5px 0;
    font-weight: 700;
  }
  
  .stat-card p {
    font-size: 13px;
    color: #718096;
    margin: 0;
  }
  
  .stat-card.online h3 {
    color: #38a169; /* 绿色 - 在线 */
  }
  
  .stat-card.offline h3 {
    color: #e53e3e; /* 红色 - 离线 */
  }
  
  .stat-card.warning h3 {
    color: #dd6b20; /* 橙色 - 警告 */
  }
  
  /* 主要内容区 */
  .main-content {
    width: 100%;
  }
  
  /* 设备网格 */
  .device-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
    gap: 24px;
  }
  
  /* 设备卡片 */
  .device-card {
    background: white;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
    transition: all 0.3s ease;
    cursor: pointer;
    position: relative;
  }
  
  .device-card:hover {
    transform: translateY(-6px);
    box-shadow: 0 10px 15px rgba(0, 0, 0, 0.1);
  }
  
  /* 设备头部 - 图片区域 */
  .device-header {
    height: 180px;
    width: 100%;
    position: relative;
    overflow: hidden;
  }
  
  .device-image-wrapper {
    width: 100%;
    height: 100%;
    position: relative;
  }
  
  .device-img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    transition: transform 0.5s ease;
  }
  
  .device-card:hover .device-img {
    transform: scale(1.05);
  }
  
  /* 状态徽章 */
  .status-badge {
    position: absolute;
    top: 12px;
    right: 12px;
    padding: 4px 12px;
    border-radius: 16px;
    font-size: 12px;
    font-weight: 600;
    background: rgba(255, 255, 255, 0.9);
    backdrop-filter: blur(4px);
    z-index: 10;
  }
  
  .status-badge.online {
    color: #38a169;
    border: 1px solid #38a169;
  }
  
  .status-badge.offline {
    color: #e53e3e;
    border: 1px solid #e53e3e;
  }
  
  .status-badge.warning {
    color: #dd6b20;
    border: 1px solid #dd6b20;
  }
  
  /* 设备信息 */
  .device-info {
    padding: 16px;
    border-bottom: 1px solid #f0f0f0;
  }
  
  .device-name {
    font-size: 18px;
    font-weight: 600;
    color: #2d3748;
    margin: 0 0 12px 0;
  }
  
  .info-row {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 14px;
    color: #4a5568;
    margin-bottom: 8px;
  }
  
  .info-row:last-child {
    margin-bottom: 0;
  }
  
  .icon-device-type, .icon-location {
    width: 16px;
    height: 16px;
    color: #667eea;
  }
  
  /* 设备状态详情 */
  .device-status-details {
    padding: 16px;
    background-color: #f8f9fa;
    border-bottom: 1px solid #f0f0f0;
  }
  
  .detail-row {
    display: flex;
    justify-content: space-between;
    font-size: 13px;
    margin-bottom: 8px;
  }
  
  .detail-row:last-child {
    margin-bottom: 0;
  }
  
  .detail-row .label {
    color: #718096;
  }
  
  .detail-row .value {
    font-weight: 500;
  }
  
  .detail-row .value.online {
    color: #38a169;
  }
  
  .detail-row .value.offline {
    color: #e53e3e;
  }
  
  .detail-row .value.warning {
    color: #dd6b20;
  }
  
  /* 设备底部 */
  .device-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 16px;
    background-color: #f8f9fa;
  }
  
  .device-id {
    font-size: 12px;
    color: #718096;
  }
  
  .detail-button {
    background-color: #4299e1;
    color: white;
    border: none;
    border-radius: 6px;
    padding: 6px 12px;
    font-size: 13px;
    cursor: pointer;
    transition: background-color 0.2s ease;
  }
  
  .detail-button:hover {
    background-color: #3182ce;
  }
  
  /* 空状态 */
  .empty-state {
    text-align: center;
    padding: 60px 20px;
    color: #718096;
  }
  
  .empty-state h3 {
    font-size: 20px;
    margin-bottom: 8px;
  }
  
  /* 响应式适配 */
  @media (max-width: 768px) {
    .header {
      flex-direction: column;
      align-items: flex-start;
    }
    
    .stats-container {
      width: 100%;
      justify-content: space-between;
    }
    
    .device-grid {
      grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
      gap: 16px;
    }
    
    .device-header {
      height: 150px;
    }
  }
  
  @media (max-width: 480px) {
    .device-management {
      padding: 10px;
    }
    
    .device-grid {
      grid-template-columns: 1fr;
    }
    
    .stats-container {
      flex-wrap: wrap;
    }
    
    .stat-card {
      flex: 1;
      min-width: 80px;
    }
  }
  </style>