<template>
    <div class="weather-detail">
      <header class="detail-header">
        <el-button @click="$router.back()" type="primary" link>
          <el-icon><ArrowLeft /></el-icon> 返回
        </el-button>
        <h1>气象详情 - {{ deviceName }}</h1>
        <el-tag type="warning">设备编码: {{ deviceCode }}</el-tag>
      </header>
  
      <!-- 日期范围查询 -->
      <el-card class="date-picker-card">
        <template #header>
          <span>历史数据查询</span>
        </template>
        <el-row :gutter="20" align="middle">
          <el-col :span="9">
            <el-date-picker
              v-model="dateRange"
              type="datetimerange"
              range-separator="至"
              start-placeholder="开始时间"
              end-placeholder="结束时间"
              format="YYYY-MM-DD HH:mm:ss"
              value-format="YYYY-MM-DDTHH:mm:ss"
              :shortcuts="shortcuts"
              style="width: 100%"
            />
          </el-col>
          <el-col :span="6">
            <el-button type="primary" @click="loadWeatherData" :loading="loading">
              查询历史趋势
            </el-button>
            <el-button @click="resetToDefault">默认7天</el-button>
          </el-col>
        </el-row>
      </el-card>
  
      <!-- 设备完整信息 -->
      <el-card class="info-card">
        <template #header>
          <span>设备完整信息</span>
        </template>
        <el-descriptions :column="2" border>
          <el-descriptions-item label="设备ID">{{ deviceId }}</el-descriptions-item>
          <el-descriptions-item label="设备编码">{{ deviceCode }}</el-descriptions-item>
          <el-descriptions-item label="设备名称">{{ deviceName }}</el-descriptions-item>
          <el-descriptions-item label="查询时间范围">
            <el-tag type="info">{{ queryTimeRange }}</el-tag>
          </el-descriptions-item>
        </el-descriptions>
      </el-card>
  
      <!-- 详细图表 -->
      <el-row :gutter="20" class="chart-row">
        <el-col :span="12">
          <el-card class="chart-card">
            <template #header>
              <span>温度三曲线图</span>
              <el-tag type="danger">最高/平均/最低</el-tag>
            </template>
            <div id="tempDetailChart" class="chart-container"></div>
          </el-card>
        </el-col>
        <el-col :span="12">
          <el-card class="chart-card">
            <template #header>
              <span>湿度三曲线图</span>
              <el-tag type="primary">最高/平均/最低</el-tag>
            </template>
            <div id="humDetailChart" class="chart-container"></div>
          </el-card>
        </el-col>
      </el-row>
  
      <!-- 数据表格 -->
      <el-card class="table-card">
        <template #header>
          <span>历史数据明细</span>
          <el-button size="small" @click="exportData">
            <el-icon><Download /></el-icon> 导出CSV
          </el-button>
        </template>
        <el-table :data="tableData" border stripe max-height="600">
          <el-table-column prop="time" label="时间" width="160" />
          <el-table-column prop="maxt" label="最高温(°C)" width="100" />
          <el-table-column prop="mint" label="最低温(°C)" width="100" />
          <el-table-column prop="avgt" label="平均温(°C)" width="100" />
          <el-table-column prop="maxh" label="最高湿(%)" width="100" />
          <el-table-column prop="minh" label="最低湿(%)" width="100" />
          <el-table-column prop="avgh" label="平均湿(%)" width="100" />
          <el-table-column prop="quantity" label="飞蛾数量" width="100" />
        </el-table>
        <el-pagination
          v-if="total > 0"
          v-model:current-page="pageNo"
          v-model:page-size="pageSize"
          :total="total"
          layout="total, prev, pager, next"
          @current-change="loadWeatherData"
          style="margin-top: 20px; justify-content: center"
        />
      </el-card>
    </div>
  </template>
  
  <script setup lang="ts">
  import { ref, onMounted, onUnmounted, nextTick, watch } from 'vue'
  import { useRoute, useRouter } from 'vue-router'
  import { ElMessage } from 'element-plus'
  import * as echarts from 'echarts'
  import { generalDeviceAPI } from '@/api/generalDevice'
  import { ArrowLeft, Download } from '@element-plus/icons-vue'
  
  const route = useRoute()
  const router = useRouter()
  
  const deviceId = route.params.id as string
  const deviceName = route.query.deviceName as string || '未知设备'
  const deviceCode = route.query.deviceCode as string || '未知编码'
  
  // 数据状态
  const loading = ref(false)
  const weatherData = ref<any[]>([])
  const tableData = ref<any[]>([])
  const total = ref(0)
  const pageNo = ref(1)
  const pageSize = ref(10)
  const queryTimeRange = ref('最近7天')
  
  // 日期范围
  const dateRange = ref<string[]>([])
  
  // 快捷选项
  const shortcuts = [
    {
      text: '最近7天',
      value: () => {
        const end = new Date()
        const start = new Date()
        start.setTime(start.getTime() - 3600 * 1000 * 24 * 7)
        return [start, end]
      }
    },
    {
      text: '最近30天',
      value: () => {
        const end = new Date()
        const start = new Date()
        start.setTime(start.getTime() - 3600 * 1000 * 24 * 30)
        return [start, end]
      }
    }
  ]
  
  // ECharts实例
  let tempDetailChart: any = null
  let humDetailChart: any = null
  
  // 格式化时间
  const formatTime = (timeStr: string) => {
    if (!timeStr) return '--'
    const date = new Date(timeStr)
    return date.toLocaleString('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit'
    })
  }
  
  // 初始化详细图表
  const initDetailCharts = () => {
    if (weatherData.value.length === 0) return
  
    // 温度三曲线
    const tempDom = document.getElementById('tempDetailChart')
    if (!tempDom) return
    tempDetailChart = echarts.init(tempDom)
    
    const tempOption = {
      title: { text: '温度详细变化', left: 'center', textStyle: { fontSize: 14 } },
      tooltip: { trigger: 'axis', axisPointer: { type: 'cross' } },
      legend: { data: ['最高温', '平均温', '最低温'], bottom: 0 },
      grid: { left: '3%', right: '4%', bottom: '10%', containLabel: true },
      xAxis: {
        type: 'category',
        data: weatherData.value.map(d => new Date(d.time).toLocaleString('zh-CN', { month: 'short', day: 'numeric', hour: '2-digit' })),
        axisLabel: { rotate: 45, interval: Math.floor(weatherData.value.length / 8) }
      },
      yAxis: { type: 'value', name: '温度(°C)' },
      series: [
        { name: '最高温', type: 'line', data: weatherData.value.map(d => d.maxt), smooth: true, lineStyle: { color: '#ff6b6b', width: 2 } },
        { name: '平均温', type: 'line', data: weatherData.value.map(d => d.avgt), smooth: true, lineStyle: { color: '#ffa502', width: 2 } },
        { name: '最低温', type: 'line', data: weatherData.value.map(d => d.mint), smooth: true, lineStyle: { color: '#3742fa', width: 2 } }
      ]
    }
    tempDetailChart.setOption(tempOption)
  
    // 湿度三曲线
    const humDom = document.getElementById('humDetailChart')
    if (!humDom) return
    humDetailChart = echarts.init(humDom)
    
    const humOption = {
      title: { text: '湿度详细变化', left: 'center', textStyle: { fontSize: 14 } },
      tooltip: { trigger: 'axis', axisPointer: { type: 'cross' } },
      legend: { data: ['最高湿', '平均湿', '最低湿'], bottom: 0 },
      grid: { left: '3%', right: '4%', bottom: '10%', containLabel: true },
      xAxis: {
        type: 'category',
        data: weatherData.value.map(d => new Date(d.time).toLocaleString('zh-CN', { month: 'short', day: 'numeric', hour: '2-digit' })),
        axisLabel: { rotate: 45, interval: Math.floor(weatherData.value.length / 8) }
      },
      yAxis: { type: 'value', name: '湿度(%)' },
      series: [
        { name: '最高湿', type: 'line', data: weatherData.value.map(d => d.maxh), smooth: true, lineStyle: { color: '#4d96ff', width: 2 } },
        { name: '平均湿', type: 'line', data: weatherData.value.map(d => d.avgh), smooth: true, lineStyle: { color: '#2ed573', width: 2 } },
        { name: '最低湿', type: 'line', data: weatherData.value.map(d => d.minh), smooth: true, lineStyle: { color: '#a4b0be', width: 2 } }
      ]
    }
    humDetailChart.setOption(humOption)
  }
  
  // 加载气象数据
  const loadWeatherData = async () => {
    loading.value = true
    
    // 使用日期控件的值，如果没有则使用默认7天
    let startTime, endTime
    if (dateRange.value && dateRange.value.length === 2) {
      startTime = dateRange.value[0]
      endTime = dateRange.value[1]
      queryTimeRange.value = `${startTime} 至 ${endTime}`
    } else {
      // 默认7天
      const end = new Date()
      const start = new Date()
      start.setTime(start.getTime() - 3600 * 1000 * 24 * 7)
      startTime = start.toISOString().slice(0, 19)
      endTime = end.toISOString().slice(0, 19)
      queryTimeRange.value = '最近7天'
    }
    
    try {
      const response = await generalDeviceAPI.getFeDataById({
        xx_id: deviceId,
        start_time: startTime,
        end_time: endTime
      })
      
      if (response.code === 0) {
        weatherData.value = response.data || []
        total.value = weatherData.value.length
        updateTableData()
        
        nextTick(() => {
          initDetailCharts()
        })
      }
    } catch (error: any) {
      console.error('加载气象数据失败:', error)
      ElMessage.error('加载气象数据失败: ' + (error.response?.data?.detail || error.message))
    } finally {
      loading.value = false
    }
  }
  
  // 重置为默认7天
  const resetToDefault = () => {
    dateRange.value = []
    queryTimeRange.value = '最近7天'
    loadWeatherData()
  }
  
  // 更新表格数据（分页）
  const updateTableData = () => {
    const start = (pageNo.value - 1) * pageSize.value
    const end = start + pageSize.value
    tableData.value = weatherData.value.slice(start, end).map(item => ({
      ...item,
      time: formatTime(item.time)
    }))
  }
  
  // 导出CSV
  const exportData = () => {
    if (weatherData.value.length === 0) {
      ElMessage.warning('暂无数据可导出')
      return
    }
    
    const header = ['时间', '最高温(°C)', '最低温(°C)', '平均温(°C)', '最高湿(%)', '最低湿(%)', '平均湿(%)', '飞蛾数量']
    const rows = weatherData.value.map(d => [
      d.time,
      d.maxt,
      d.mint,
      d.avgt,
      d.maxh,
      d.minh,
      d.avgh,
      d.quantity
    ])
    
    const csvContent = [header, ...rows].map(row => row.join(',')).join('\n')
    const blob = new Blob(['\ufeff' + csvContent], { type: 'text/csv;charset=utf-8;' })
    const link = document.createElement('a')
    link.href = URL.createObjectURL(blob)
    link.download = `气象数据_${deviceCode}_${new Date().toLocaleDateString('zh-CN')}.csv`
    link.click()
    
    ElMessage.success('数据导出成功')
  }
  
  // 响应式处理
  const handleResize = () => {
    tempDetailChart && tempDetailChart.resize()
    humDetailChart && humDetailChart.resize()
  }
  
  // 初始化
  onMounted(async () => {
    console.log('气象详情页初始化', { deviceId, deviceName, deviceCode })
    
    // 设置默认日期范围
    const end = new Date()
    const start = new Date()
    start.setTime(start.getTime() - 3600 * 1000 * 24 * 7)
    dateRange.value = [
      start.toISOString().slice(0, 19),
      end.toISOString().slice(0, 19)
    ]
    
    await loadWeatherData()
    window.addEventListener('resize', handleResize)
  })
  
  // 清理
  onUnmounted(() => {
    window.removeEventListener('resize', handleResize)
    tempDetailChart && tempDetailChart.dispose()
    humDetailChart && humDetailChart.dispose()
  })
  </script>
  
  <style scoped lang="scss">
  .weather-detail {
    padding: 20px;
    max-width: 1600px;
    margin: 0 auto;
    
    .detail-header {
      display: flex;
      align-items: center;
      gap: 20px;
      margin-bottom: 20px;
      
      h1 {
        margin: 0;
        font-size: 24px;
        color: #2d3748;
        flex: 1;
      }
    }
    
    .date-picker-card {
      margin-bottom: 20px;
    }
    
    .info-card {
      margin-bottom: 20px;
    }
    
    .chart-row {
      margin-bottom: 20px;
    }
    
    .chart-card {
      height: 450px;
    }
    
    .chart-container {
      width: 100%;
      height: 400px;
    }
    
    .table-card {
      .el-table {
        width: 100%;
      }
    }
  }
  
  @media (max-width: 768px) {
    .weather-detail {
      padding: 10px;
    }
    
    .chart-row {
      .el-col {
        margin-bottom: 20px;
      }
    }
  }
  </style>