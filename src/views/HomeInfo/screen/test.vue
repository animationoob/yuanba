<template>
    <div class="data-screen">
      <!-- 顶部标题栏 -->
      <header class="screen-header">
        <div class="header-left">
          <el-icon class="header-icon"><Monitor /></el-icon>
          <span class="header-title">智慧林业测报平台数据大屏</span>
        </div>
        <div class="header-center">
          <div class="header-time">
            <el-icon><Clock /></el-icon>
            <span>{{ currentTime }}</span>
          </div>
        </div>
        <div class="header-right">
          <el-tag type="success" effect="dark" size="large">
            <el-icon><CircleCheck /></el-icon>
            系统运行正常
          </el-tag>
        </div>
      </header>
  
      <!-- 主体内容区 -->
      <main class="screen-main">
        <!-- 左侧栏 -->
        <aside class="left-panel">
          <!-- 设备统计卡片 -->
          <div class="panel-section">
            <div class="section-title">
              <el-icon><DataLine /></el-icon>
              <span>设备总览</span>
            </div>
            <div class="stats-grid">
              <div class="stat-card total">
                <div class="stat-icon"><el-icon><Cpu /></el-icon></div>
                <div class="stat-info">
                  <div class="stat-value">{{ deviceStats.total }}</div>
                  <div class="stat-label">总设备数</div>
                </div>
              </div>
              <div class="stat-card online">
                <div class="stat-icon"><el-icon><CircleCheck /></el-icon></div>
                <div class="stat-info">
                  <div class="stat-value">{{ deviceStats.online }}</div>
                  <div class="stat-label">在线设备</div>
                </div>
              </div>
              <div class="stat-card offline">
                <div class="stat-icon"><el-icon><Warning /></el-icon></div>
                <div class="stat-info">
                  <div class="stat-value">{{ deviceStats.offline }}</div>
                  <div class="stat-label">离线设备</div>
                </div>
              </div>
              <div class="stat-card warning">
                <div class="stat-icon"><el-icon><Bell /></el-icon></div>
                <div class="stat-info">
                  <div class="stat-value">{{ unreadNotices }}</div>
                  <div class="stat-label">未读告警</div>
                </div>
              </div>
            </div>
          </div>
  
          <!-- 设备类型分布 -->
          <div class="panel-section">
            <div class="section-title">
              <el-icon><PieChart /></el-icon>
              <span>设备类型分布</span>
            </div>
            <div ref="deviceTypeChartRef" class="chart-box"></div>
          </div>
  
          <!-- 设备状态分布 -->
          <div class="panel-section">
            <div class="section-title">
              <el-icon><SetUp /></el-icon>
              <span>设备状态分布</span>
            </div>
            <div ref="deviceStatusChartRef" class="chart-box"></div>
          </div>
        </aside>
  
        <!-- 中间栏 -->
        <section class="center-panel">
          <!-- 地图区域 -->
          <div class="map-section">
            <div class="section-title">
              <el-icon><MapLocation /></el-icon>
              <span>设备地理分布</span>
            </div>
            <div ref="mapContainerRef" class="map-container"></div>
          </div>
  
          <!-- 实时数据趋势 -->
          <div class="trend-section">
            <div class="section-title">
              <el-icon><TrendCharts /></el-icon>
              <span>实时监测数据趋势</span>
              <el-radio-group v-model="trendType" size="small" class="trend-selector">
                <el-radio-button label="temperature">温度</el-radio-button>
                <el-radio-button label="humidity">湿度</el-radio-button>
                <el-radio-button label="quantity">虫情数量</el-radio-button>
              </el-radio-group>
            </div>
            <div ref="trendChartRef" class="chart-box-large"></div>
          </div>
        </section>
  
        <!-- 右侧栏 -->
        <aside class="right-panel">
          <!-- 设备列表 -->
          <div class="panel-section">
            <div class="section-title">
              <el-icon><List /></el-icon>
              <span>设备列表</span>
              <el-tag type="info" size="small">{{ deviceList.length }}个</el-tag>
            </div>
            <div class="device-list">
              <div 
                v-for="device in deviceList" 
                :key="device.id" 
                class="device-item"
                :class="{ online: device.status === 'online', offline: device.status === 'offline' }"
              >
                <div class="device-header">
                  <div class="device-name">{{ device.name }}</div>
                  <el-tag 
                    :type="device.status === 'online' ? 'success' : 'danger'" 
                    size="small"
                    effect="dark"
                  >
                    {{ device.status === 'online' ? '在线' : '离线' }}
                  </el-tag>
                </div>
                <div class="device-info">
                  <span class="device-type">{{ getDeviceTypeName(device.type) }}</span>
                  <span class="device-code">{{ device.code }}</span>
                </div>
                <div v-if="device.data" class="device-data">
                  <template v-if="device.type === 'wt'">
                    <span><el-icon><Sunny /></el-icon> {{ device.data.temperature }}°C</span>
                    <span><el-icon><Drizzling /></el-icon> {{ device.data.humidity }}%</span>
                    <span><el-icon><WindPower /></el-icon> {{ device.data.windSpeed }}m/s</span>
                  </template>
                  <template v-else-if="device.type === 'tn'">
                    <span><el-icon><Sunny /></el-icon> {{ device.data.avgTemp }}°C</span>
                    <span><el-icon><Drizzling /></el-icon> {{ device.data.avgHumidity }}%</span>
                    <span><el-icon><Warning /></el-icon> {{ device.data.quantity }}只</span>
                  </template>
                </div>
              </div>
            </div>
          </div>
  
          <!-- 系统公告 -->
          <div class="panel-section">
            <div class="section-title">
              <el-icon><Notification /></el-icon>
              <span>系统公告</span>
              <el-badge :value="unreadNotices" v-if="unreadNotices > 0" type="danger" />
            </div>
            <div class="notice-list">
              <div 
                v-for="notice in noticeList" 
                :key="notice.id" 
                class="notice-item"
                :class="notice.level"
              >
                <div class="notice-header">
                  <el-tag :type="getNoticeLevelType(notice.level)" size="small" effect="dark">
                    {{ getNoticeLevelName(notice.level) }}
                  </el-tag>
                  <span class="notice-date">{{ notice.date }}</span>
                </div>
                <div class="notice-title">{{ notice.title }}</div>
                <div class="notice-content">{{ notice.content }}</div>
              </div>
            </div>
          </div>
  
          <!-- 实时气象数据 -->
          <div class="panel-section">
            <div class="section-title">
              <el-icon><PartlyCloudy /></el-icon>
              <span>实时气象</span>
            </div>
            <div v-if="weatherData" class="weather-info">
              <div class="weather-main">
                <div class="weather-temp">{{ weatherData.temperature }}°C</div>
                <div class="weather-desc">{{ weatherData.description }}</div>
              </div>
              <div class="weather-details">
                <div class="weather-item">
                  <el-icon><Drizzling /></el-icon>
                  <span>湿度 {{ weatherData.humidity }}%</span>
                </div>
                <div class="weather-item">
                  <el-icon><WindPower /></el-icon>
                  <span>风速 {{ weatherData.windSpeed }}m/s</span>
                </div>
                <div class="weather-item">
                  <el-icon><Compass /></el-icon>
                  <span>气压 {{ weatherData.pressure }}hPa</span>
                </div>
              </div>
            </div>
          </div>
        </aside>
      </main>
    </div>
  </template>
  
  <script setup lang="ts">
  import { ref, onMounted, onUnmounted, watch, nextTick } from 'vue'
  import * as echarts from 'echarts'
  import {
    Monitor,
    Clock,
    CircleCheck,
    DataLine,
    Cpu,
    Warning,
    Bell,
    PieChart,
    SetUp,
    MapLocation,
    TrendCharts,
    List,
    Notification,
    PartlyCloudy,
    Sunny,
    Drizzling,
    WindPower,
    Compass
  } from '@element-plus/icons-vue'
  import { generalDeviceAPI } from '@/api/generalDevice'
  import type { DeviceTreeNode, TnDataItem, WtDataItem } from '@/api/types'
  
  // ==================== 响应式数据 ====================
  const currentTime = ref('')
  const deviceStats = ref({
    total: 0,
    online: 0,
    offline: 0
  })
  const unreadNotices = ref(3)
  const trendType = ref('temperature')
  const deviceList = ref<any[]>([])
  const noticeList = ref([
    {
      id: 1,
      level: 'warning',
      title: '系统维护通知',
      content: '系统将于今晚 02:00-04:00 进行例行维护，期间部分功能可能无法使用。',
      date: '2月13日'
    },
    {
      id: 2,
      level: 'urgent',
      title: '设备离线告警',
      content: '设备 TN-2024-001（天牛监测点）已连续离线 2 小时，请及时检查设备状态。',
      date: '2月13日'
    },
    {
      id: 3,
      level: 'warning',
      title: '温度传感器校准提醒',
      content: '气象站 WT-003 温度传感器建议进行月度校准，上次校准日期：2026-01-15。',
      date: '2月11日'
    },
    {
      id: 4,
      level: 'success',
      title: '新功能上线',
      content: '昆虫识别图鉴功能已正式上线，支持多种害虫的AI智能识别。',
      date: '2月12日'
    },
    {
      id: 5,
      level: 'info',
      title: '数据备份完成',
      content: '系统已完成每日自动数据备份，备份文件保存至云端存储。',
      date: '2月12日'
    }
  ])
  const weatherData = ref({
    temperature: 15.3,
    humidity: 52.6,
    windSpeed: 0.4,
    pressure: 1013,
    description: '多云'
  })
  
  // ==================== 图表引用 ====================
  const deviceTypeChartRef = ref<HTMLDivElement>()
  const deviceStatusChartRef = ref<HTMLDivElement>()
  const trendChartRef = ref<HTMLDivElement>()
  const mapContainerRef = ref<HTMLDivElement>()
  
  // ==================== 图表实例 ====================
  let deviceTypeChart: echarts.ECharts | null = null
  let deviceStatusChart: echarts.ECharts | null = null
  let trendChart: echarts.ECharts | null = null
  let mapChart: echarts.ECharts | null = null
  
  // ==================== 定时器 ====================
  let timeTimer: NodeJS.Timeout | null = null
  let dataTimer: NodeJS.Timeout | null = null
  
  // ==================== 方法 ====================
  
  // 更新当前时间
  const updateTime = () => {
    const now = new Date()
    currentTime.value = now.toLocaleString('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit'
    })
  }
  
  // 获取设备类型名称
  const getDeviceTypeName = (type: string) => {
    const typeMap: Record<string, string> = {
      tn: '天牛设备',
      fe: '白蛾设备',
      wt: '气象设备',
      yb: '测报灯设备'
    }
    return typeMap[type] || type
  }
  
  // 获取公告级别类型
  const getNoticeLevelType = (level: string) => {
    const levelMap: Record<string, string> = {
      urgent: 'danger',
      warning: 'warning',
      success: 'success',
      info: 'info'
    }
    return levelMap[level] || 'info'
  }
  
  // 获取公告级别名称
  const getNoticeLevelName = (level: string) => {
    const levelMap: Record<string, string> = {
      urgent: '紧急',
      warning: '警告',
      success: '成功',
      info: '信息'
    }
    return levelMap[level] || '信息'
  }
  
  // 初始化设备类型分布图表
  const initDeviceTypeChart = () => {
    if (!deviceTypeChartRef.value) return
    
    deviceTypeChart = echarts.init(deviceTypeChartRef.value)
    const option = {
      tooltip: {
        trigger: 'item',
        formatter: '{b}: {c} ({d}%)'
      },
      legend: {
        orient: 'vertical',
        right: '5%',
        top: 'center',
        textStyle: { color: '#fff', fontSize: 12 }
      },
      series: [
        {
          type: 'pie',
          radius: ['40%', '70%'],
          center: ['35%', '50%'],
          avoidLabelOverlap: false,
          itemStyle: {
            borderRadius: 8,
            borderColor: '#0a1a3a',
            borderWidth: 2
          },
          label: {
            show: false
          },
          emphasis: {
            label: {
              show: true,
              fontSize: 14,
              fontWeight: 'bold',
              color: '#fff'
            }
          },
          data: [
            { value: 4, name: '天牛设备', itemStyle: { color: '#409eff' } },
            { value: 1, name: '气象设备', itemStyle: { color: '#67c23a' } },
            { value: 1, name: '测报灯设备', itemStyle: { color: '#e6a23c' } },
            { value: 0, name: '白蛾设备', itemStyle: { color: '#909399' } }
          ]
        }
      ]
    }
    deviceTypeChart.setOption(option)
  }
  
  // 初始化设备状态分布图表
  const initDeviceStatusChart = () => {
    if (!deviceStatusChartRef.value) return
    
    deviceStatusChart = echarts.init(deviceStatusChartRef.value)
    const option = {
      tooltip: {
        trigger: 'item',
        formatter: '{b}: {c} ({d}%)'
      },
      series: [
        {
          type: 'pie',
          radius: ['40%', '70%'],
          center: ['50%', '50%'],
          itemStyle: {
            borderRadius: 8,
            borderColor: '#0a1a3a',
            borderWidth: 2
          },
          label: {
            show: true,
            color: '#fff',
            formatter: '{b}\n{c}个'
          },
          data: [
            { value: 6, name: '在线', itemStyle: { color: '#67c23a' } },
            { value: 0, name: '离线', itemStyle: { color: '#f56c6c' } }
          ]
        }
      ]
    }
    deviceStatusChart.setOption(option)
  }
  
  // 初始化趋势图表
  const initTrendChart = () => {
    if (!trendChartRef.value) return
    
    trendChart = echarts.init(trendChartRef.value)
    updateTrendChart()
  }
  
  // 更新趋势图表
  const updateTrendChart = () => {
    if (!trendChart) return
    
    const hours = ['00:00', '04:00', '08:00', '12:00', '16:00', '20:00', '24:00']
    let seriesData: number[] = []
    let seriesName = ''
    let seriesColor = ''
    
    switch (trendType.value) {
      case 'temperature':
        seriesData = [18, 19, 22, 26, 28, 25, 21]
        seriesName = '温度'
        seriesColor = '#f56c6c'
        break
      case 'humidity':
        seriesData = [55, 58, 62, 65, 60, 58, 56]
        seriesName = '湿度'
        seriesColor = '#409eff'
        break
      case 'quantity':
        seriesData = [12, 15, 28, 35, 42, 38, 25]
        seriesName = '虫情数量'
        seriesColor = '#e6a23c'
        break
    }
    
    const option = {
      tooltip: {
        trigger: 'axis',
        axisPointer: { type: 'cross' }
      },
      grid: {
        left: '3%',
        right: '4%',
        bottom: '3%',
        top: '10%',
        containLabel: true
      },
      xAxis: {
        type: 'category',
        data: hours,
        axisLine: { lineStyle: { color: 'rgba(255,255,255,0.3)' } },
        axisLabel: { color: '#fff' }
      },
      yAxis: {
        type: 'value',
        axisLine: { show: false },
        axisTick: { show: false },
        splitLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } },
        axisLabel: { color: '#fff' }
      },
      series: [
        {
          name: seriesName,
          type: 'line',
          smooth: true,
          data: seriesData,
          itemStyle: { color: seriesColor },
          areaStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: seriesColor + '4D' },
              { offset: 1, color: seriesColor + '0D' }
            ])
          }
        }
      ]
    }
    trendChart.setOption(option)
  }
  
  // 初始化地图
  const initMapChart = () => {
    if (!mapContainerRef.value) return
    
    mapChart = echarts.init(mapContainerRef.value)
    
    // 模拟设备位置数据
    const deviceLocations = [
      { name: '天牛设备测试', value: [118.7988, 32.0591, 1], type: 'tn' },
      { name: '气象测试', value: [117.0009, 36.6758, 1], type: 'wt' },
      { name: '天牛设备', value: [120.1551, 30.2741, 1], type: 'tn' },
      { name: '江苏南京', value: [118.6467, 32.1122, 1], type: 'yb' },
      { name: '测试用', value: [119.1619, 31.8284, 1], type: 'tn' }
    ]
    
    const option = {
      tooltip: {
        trigger: 'item',
        formatter: (params: any) => {
          return `${params.name}<br/>类型: ${getDeviceTypeName(params.data.type)}`
        }
      },
      geo: {
        map: 'china',
        roam: true,
        zoom: 1.2,
        label: {
          show: true,
          color: '#fff'
        },
        itemStyle: {
          areaColor: 'rgba(20, 60, 120, 0.6)',
          borderColor: '#409eff',
          borderWidth: 1
        },
        emphasis: {
          itemStyle: {
            areaColor: 'rgba(64, 158, 255, 0.4)'
          }
        }
      },
      series: [
        {
          type: 'scatter',
          coordinateSystem: 'geo',
          data: deviceLocations,
          symbolSize: 15,
          itemStyle: {
            color: (params: any) => {
              const colorMap: Record<string, string> = {
                tn: '#409eff',
                wt: '#67c23a',
                yb: '#e6a23c'
              }
              return colorMap[params.data.type] || '#fff'
            },
            shadowBlur: 10,
            shadowColor: '#fff'
          },
          emphasis: {
            scale: 1.5
          }
        }
      ]
    }
    
    // 由于没有中国地图数据，使用简化版本
    const simpleOption = {
      tooltip: {
        trigger: 'item'
      },
      series: [
        {
          type: 'scatter',
          data: deviceLocations.map(d => ({
            name: d.name,
            value: d.value,
            type: d.type
          })),
          symbolSize: 20,
          itemStyle: {
            color: (params: any) => {
              const colorMap: Record<string, string> = {
                tn: '#409eff',
                wt: '#67c23a',
                yb: '#e6a23c'
              }
              return colorMap[params.data.type] || '#fff'
            }
          },
          label: {
            show: true,
            formatter: '{b}',
            position: 'top',
            color: '#fff'
          }
        }
      ],
      xAxis: {
        type: 'value',
        min: 115,
        max: 122,
        axisLine: { lineStyle: { color: 'rgba(255,255,255,0.3)' } },
        axisLabel: { color: '#fff' },
        splitLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } }
      },
      yAxis: {
        type: 'value',
        min: 30,
        max: 37,
        axisLine: { lineStyle: { color: 'rgba(255,255,255,0.3)' } },
        axisLabel: { color: '#fff' },
        splitLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } }
      },
      grid: {
        left: '10%',
        right: '10%',
        top: '10%',
        bottom: '10%'
      }
    }
    
    mapChart.setOption(simpleOption)
  }
  
  // 加载设备数据
  const loadDeviceData = async () => {
    try {
      // 获取设备树
      const response = await generalDeviceAPI.getDevicesListTree()
      if (response.code === 0 && response.data) {
        const devices = flattenDeviceTree(response.data)
        deviceList.value = devices.map(d => ({
          id: d.device_id || d.id,
          name: d.device_name || d.name,
          code: d.device_code || '',
          type: d.device_type || 'tn',
          status: 'online',
          data: null
        }))
        
        // 更新统计
        deviceStats.value.total = deviceList.value.length
        deviceStats.value.online = deviceList.value.length
        deviceStats.value.offline = 0
        
        // 加载设备实时数据
        await loadDeviceRealtimeData()
      }
    } catch (error) {
      console.error('加载设备数据失败:', error)
      // 使用默认数据
      deviceList.value = [
        { id: '1', name: '天牛设备测试', code: 'Tn026', type: 'tn', status: 'online', data: null },
        { id: '2', name: '气象测试', code: '气象测试', type: 'wt', status: 'online', data: { temperature: 15.3, humidity: 52.6, windSpeed: 0.4 } },
        { id: '3', name: '天牛设备', code: 'Tn030', type: 'tn', status: 'online', data: null },
        { id: '4', name: '江苏南京', code: '633ae4b43a994698bda5ba1e8473de91', type: 'yb', status: 'online', data: null },
        { id: '5', name: '测试用', code: 'Tn022', type: 'tn', status: 'online', data: null }
      ]
      deviceStats.value.total = 6
      deviceStats.value.online = 6
      deviceStats.value.offline = 0
    }
  }
  
  // 扁平化设备树
  const flattenDeviceTree = (tree: DeviceTreeNode[]): any[] => {
    const result: any[] = []
    
    const traverse = (nodes: DeviceTreeNode[]) => {
      nodes.forEach(node => {
        if (node.devices && node.devices.length > 0) {
          result.push(...node.devices)
        }
        if (node.children && node.children.length > 0) {
          traverse(node.children)
        }
      })
    }
    
    traverse(tree)
    return result
  }
  
  // 加载设备实时数据
  const loadDeviceRealtimeData = async () => {
    const endTime = new Date()
    const startTime = new Date()
    startTime.setDate(startTime.getDate() - 1)
    
    for (const device of deviceList.value) {
      try {
        if (device.type === 'tn') {
          const response = await generalDeviceAPI.getTnLatestData(device.id)
          if (response.code === 0 && response.data) {
            device.data = {
              avgTemp: response.data.avgt,
              avgHumidity: response.data.avg,
              quantity: response.data.quantity
            }
          }
        } else if (device.type === 'wt') {
          const response = await generalDeviceAPI.getWtLatestData(device.id)
          if (response.code === 0 && response.data) {
            device.data = {
              temperature: response.data.temperature,
              humidity: response.data.humidity,
              windSpeed: response.data.wind_speed
            }
          }
        }
      } catch (error) {
        console.error(`加载设备 ${device.name} 数据失败:`, error)
      }
    }
  }
  
  // 窗口大小改变时重新调整图表
  const handleResize = () => {
    deviceTypeChart?.resize()
    deviceStatusChart?.resize()
    trendChart?.resize()
    mapChart?.resize()
  }
  
  // ==================== 生命周期 ====================
  onMounted(() => {
    // 更新时间
    updateTime()
    timeTimer = setInterval(updateTime, 1000)
    
    // 加载数据
    loadDeviceData()
    
    // 初始化图表
    nextTick(() => {
      initDeviceTypeChart()
      initDeviceStatusChart()
      initTrendChart()
      initMapChart()
    })
    
    // 定时刷新数据
    dataTimer = setInterval(() => {
      loadDeviceRealtimeData()
    }, 60000)
    
    // 监听窗口大小变化
    window.addEventListener('resize', handleResize)
  })
  
  onUnmounted(() => {
    if (timeTimer) clearInterval(timeTimer)
    if (dataTimer) clearInterval(dataTimer)
    window.removeEventListener('resize', handleResize)
    deviceTypeChart?.dispose()
    deviceStatusChart?.dispose()
    trendChart?.dispose()
    mapChart?.dispose()
  })
  
  // 监听趋势类型变化
  watch(trendType, () => {
    updateTrendChart()
  })
  </script>
  
  <style scoped lang="scss">
  .data-screen {
    width: 100vw;
    height: 100vh;
    background: linear-gradient(135deg, #0a1a3a 0%, #1a3a6a 50%, #0a1a3a 100%);
    display: flex;
    flex-direction: column;
    overflow: hidden;
    color: #fff;
  }
  
  // 顶部标题栏
  .screen-header {
    height: 60px;
    background: rgba(0, 20, 60, 0.8);
    backdrop-filter: blur(10px);
    border-bottom: 1px solid rgba(64, 158, 255, 0.3);
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 24px;
    
    .header-left {
      display: flex;
      align-items: center;
      gap: 12px;
      
      .header-icon {
        font-size: 28px;
        color: #409eff;
      }
      
      .header-title {
        font-size: 22px;
        font-weight: 600;
        background: linear-gradient(90deg, #fff, #409eff);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
      }
    }
    
    .header-center {
      .header-time {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 16px;
        color: rgba(255, 255, 255, 0.8);
        
        .el-icon {
          color: #409eff;
        }
      }
    }
    
    .header-right {
      .el-tag {
        font-size: 14px;
        padding: 8px 16px;
      }
    }
  }
  
  // 主体内容区
  .screen-main {
    flex: 1;
    display: flex;
    gap: 16px;
    padding: 16px;
    overflow: hidden;
  }
  
  // 面板通用样式
  .panel-section {
    background: rgba(0, 20, 60, 0.5);
    border: 1px solid rgba(64, 158, 255, 0.2);
    border-radius: 12px;
    padding: 16px;
    
    .section-title {
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 16px;
      font-weight: 600;
      color: #fff;
      margin-bottom: 16px;
      padding-bottom: 12px;
      border-bottom: 1px solid rgba(64, 158, 255, 0.2);
      
      .el-icon {
        color: #409eff;
        font-size: 18px;
      }
      
      .trend-selector {
        margin-left: auto;
      }
    }
  }
  
  // 左侧栏
  .left-panel {
    width: 320px;
    display: flex;
    flex-direction: column;
    gap: 16px;
    
    .stats-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 12px;
      
      .stat-card {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 16px;
        border-radius: 8px;
        background: rgba(255, 255, 255, 0.05);
        
        &.total { border-left: 3px solid #409eff; }
        &.online { border-left: 3px solid #67c23a; }
        &.offline { border-left: 3px solid #f56c6c; }
        &.warning { border-left: 3px solid #e6a23c; }
        
        .stat-icon {
          width: 40px;
          height: 40px;
          border-radius: 8px;
          display: flex;
          align-items: center;
          justify-content: center;
          background: rgba(64, 158, 255, 0.2);
          
          .el-icon {
            font-size: 20px;
            color: #409eff;
          }
        }
        
        .stat-info {
          .stat-value {
            font-size: 24px;
            font-weight: 700;
            color: #fff;
          }
          
          .stat-label {
            font-size: 12px;
            color: rgba(255, 255, 255, 0.6);
            margin-top: 4px;
          }
        }
      }
    }
    
    .chart-box {
      height: 200px;
    }
  }
  
  // 中间栏
  center-panel {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 16px;
    
    .map-section {
      flex: 1;
      background: rgba(0, 20, 60, 0.5);
      border: 1px solid rgba(64, 158, 255, 0.2);
      border-radius: 12px;
      padding: 16px;
      display: flex;
      flex-direction: column;
      
      .map-container {
        flex: 1;
        min-height: 0;
      }
    }
    
    .trend-section {
      height: 280px;
      background: rgba(0, 20, 60, 0.5);
      border: 1px solid rgba(64, 158, 255, 0.2);
      border-radius: 12px;
      padding: 16px;
      display: flex;
      flex-direction: column;
      
      .chart-box-large {
        flex: 1;
        min-height: 0;
      }
    }
  }
  
  // 右侧栏
  .right-panel {
    width: 360px;
    display: flex;
    flex-direction: column;
    gap: 16px;
    
    .device-list {
      max-height: 300px;
      overflow-y: auto;
      
      .device-item {
        padding: 12px;
        border-radius: 8px;
        background: rgba(255, 255, 255, 0.05);
        margin-bottom: 8px;
        border-left: 3px solid transparent;
        
        &.online { border-left-color: #67c23a; }
        &.offline { border-left-color: #f56c6c; }
        
        .device-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 8px;
          
          .device-name {
            font-size: 14px;
            font-weight: 600;
            color: #fff;
          }
        }
        
        .device-info {
          display: flex;
          gap: 12px;
          font-size: 12px;
          color: rgba(255, 255, 255, 0.6);
          margin-bottom: 8px;
          
          .device-type {
            color: #409eff;
          }
        }
        
        .device-data {
          display: flex;
          gap: 16px;
          font-size: 12px;
          color: rgba(255, 255, 255, 0.8);
          
          span {
            display: flex;
            align-items: center;
            gap: 4px;
            
            .el-icon {
              font-size: 14px;
            }
          }
        }
      }
    }
    
    .notice-list {
      max-height: 280px;
      overflow-y: auto;
      
      .notice-item {
        padding: 12px;
        border-radius: 8px;
        background: rgba(255, 255, 255, 0.05);
        margin-bottom: 8px;
        
        &.urgent { border-left: 3px solid #f56c6c; }
        &.warning { border-left: 3px solid #e6a23c; }
        &.success { border-left: 3px solid #67c23a; }
        &.info { border-left: 3px solid #909399; }
        
        .notice-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 8px;
          
          .notice-date {
            font-size: 12px;
            color: rgba(255, 255, 255, 0.5);
          }
        }
        
        .notice-title {
          font-size: 14px;
          font-weight: 600;
          color: #fff;
          margin-bottom: 4px;
        }
        
        .notice-content {
          font-size: 12px;
          color: rgba(255, 255, 255, 0.6);
          line-height: 1.5;
        }
      }
    }
    
    .weather-info {
      .weather-main {
        text-align: center;
        padding: 16px 0;
        border-bottom: 1px solid rgba(255, 255, 255, 0.1);
        margin-bottom: 16px;
        
        .weather-temp {
          font-size: 48px;
          font-weight: 700;
          color: #fff;
        }
        
        .weather-desc {
          font-size: 16px;
          color: rgba(255, 255, 255, 0.7);
          margin-top: 8px;
        }
      }
      
      .weather-details {
        display: flex;
        justify-content: space-around;
        
        .weather-item {
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: 8px;
          
          .el-icon {
            font-size: 24px;
            color: #409eff;
          }
          
          span {
            font-size: 12px;
            color: rgba(255, 255, 255, 0.7);
          }
        }
      }
    }
  }
  
  // 滚动条样式
  ::-webkit-scrollbar {
    width: 6px;
    height: 6px;
  }
  
  ::-webkit-scrollbar-track {
    background: transparent;
  }
  
  ::-webkit-scrollbar-thumb {
    background: rgba(64, 158, 255, 0.3);
    border-radius: 3px;
  }
  
  ::-webkit-scrollbar-thumb:hover {
    background: rgba(64, 158, 255, 0.5);
  }
  </style>