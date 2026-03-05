<template>
  <div class="wt-device-detail">
    <!-- 头部 -->
    <header class="detail-header">
      <el-button @click="$router.back()" type="primary" link>
        <el-icon><ArrowLeft /></el-icon> 返回设备列表
      </el-button>
      <h1>气象监测详情: {{ deviceInfo.name }}</h1>
      <div class="header-actions">
        <el-button type="success" @click="refreshAll" :loading="loading">
          <el-icon><Refresh /></el-icon> 刷新数据
        </el-button>
      </div>
    </header>

    <!-- 设备核心信息卡片 -->
    <el-card class="core-info-card">
      <template #header>
        <span>设备基础信息</span>
      </template>
      <el-descriptions :column="4" border>
        <el-descriptions-item label="设备ID">{{ deviceId }}</el-descriptions-item>
        <el-descriptions-item label="设备编码">{{ deviceInfo.code }}</el-descriptions-item>
        <el-descriptions-item label="设备名称">{{ deviceInfo.name }}</el-descriptions-item>
        <el-descriptions-item label="最新数据时间">
          <el-tag v-if="latestData" type="success">
            {{ formatTime(latestData.time) }}
          </el-tag>
          <el-tag v-else type="info">暂无数据</el-tag>
        </el-descriptions-item>
      </el-descriptions>
    </el-card>

    <!-- 今日统计数据卡片 -->
    <el-row :gutter="20" class="stats-row">
      <el-col :xs="24" :sm="12" :md="6" v-for="stat in todayStats" :key="stat.label">
        <el-card class="stat-card" :class="stat.type">
          <div class="stat-content">
            <div class="stat-icon">
              <el-icon :size="32"><component :is="stat.icon" /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stat.value }}{{ stat.unit }}</div>
              <div class="stat-label">{{ stat.label }}</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 时间筛选区域 -->
    <el-card class="filter-card">
      <template #header>
        <div class="card-header">
          <span>历史数据查询</span>
          <el-button type="primary" @click="handleQuery" :loading="loading">
            <el-icon><Search /></el-icon> 查询数据
          </el-button>
        </div>
      </template>
      
      <el-form :inline="true" :model="queryForm" class="query-form">
        <el-form-item label="开始时间">
          <el-date-picker
            v-model="queryForm.startTime"
            type="datetime"
            placeholder="选择开始时间"
            format="YYYY-MM-DD HH:mm:ss"
            value-format="YYYY-MM-DDTHH:mm:ss"
            style="width: 220px"
          />
        </el-form-item>
        <el-form-item label="结束时间">
          <el-date-picker
            v-model="queryForm.endTime"
            type="datetime"
            placeholder="选择结束时间"
            format="YYYY-MM-DD HH:mm:ss"
            value-format="YYYY-MM-DDTHH:mm:ss"
            style="width: 220px"
          />
        </el-form-item>
        <el-form-item label="快速选择">
          <el-radio-group v-model="quickRange" @change="handleQuickRangeChange">
            <el-radio-button value="today">今天</el-radio-button>
            <el-radio-button value="week">近7天</el-radio-button>
            <el-radio-button value="month">近30天</el-radio-button>
          </el-radio-group>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 图表区域 -->
    <el-row :gutter="20">
      <el-col :xs="24" :lg="12">
        <el-card class="chart-card">
          <template #header>
            <span>温度 & 湿度趋势</span>
          </template>
          <div id="tempHumChart" class="chart-container"></div>
        </el-card>
      </el-col>
      <el-col :xs="24" :lg="12">
        <el-card class="chart-card">
          <template #header>
            <span>降雨量趋势</span>
          </template>
          <div id="windRainChart" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="chart-row">
      <el-col :xs="24" :lg="12">
        <el-card class="chart-card">
          <template #header>
            <span>气压变化趋势</span>
          </template>
          <div id="pressureChart" class="chart-container"></div>
        </el-card>
      </el-col>
      <el-col :xs="24" :lg="12">
        <el-card class="chart-card">
          <template #header>
            <span>光照强度趋势</span>
          </template>
          <div id="lightChart" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 新增：风速风向趋势图（替换原来的表格） -->
    <el-row :gutter="20" class="chart-row">
      <el-col :span="24">
        <el-card class="chart-card">
          <template #header>
            <div class="card-header">
              <span>风速风向趋势</span>
              <el-tag type="info">箭头指向风吹来的方向</el-tag>
            </div>
          </template>
          <div id="windDirectionChart" class="chart-container-large"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 按日期汇总表格（精简版，移除降雨量） -->
    <el-card class="data-card">
      <template #header>
        <div class="card-header">
          <span>按日期汇总（温湿度）</span>
          <el-button link type="primary" @click="exportData">
            <el-icon><Download /></el-icon> 导出Excel
          </el-button>
        </div>
      </template>
      <el-table :data="dailySummary" border stripe style="width: 100%">
        <el-table-column prop="date" label="日期" width="150" sortable />
        <el-table-column prop="recordCount" label="记录数" width="100" align="center" />
        <el-table-column label="温度范围(°C)" align="center" width="150">
          <template #default="{row}">
            {{ row.minTemp }} ~ {{ row.maxTemp }}
          </template>
        </el-table-column>
        <el-table-column prop="avgTemp" label="平均温度" align="center" width="120" />
        <el-table-column prop="avgHum" label="平均湿度(%)" align="center" width="120" />
        <el-table-column label="极值时间" align="center" width="220">
          <template #default="{row}">
            <div class="time-info">高温: {{ formatTime(row.maxTempTime) }}</div>
            <div class="time-info">低温: {{ formatTime(row.minTempTime) }}</div>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 新增：降雨量分析表格 -->
    <el-card class="data-card">
      <template #header>
        <div class="card-header">
          <span>降雨量分析</span>
          <el-tag type="info">日统计</el-tag>
        </div>
      </template>
      <el-table :data="rainfallAnalysis" border stripe style="width: 100%">
        <el-table-column prop="date" label="日期" width="150" sortable />
        <el-table-column prop="totalRain" label="日降雨量(mm)" align="center" width="130">
          <template #default="{row}">
            <span :class="getRainfallClass(row.totalRain)">
              <strong>{{ row.totalRain }}</strong>
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="rainDuration" label="降雨时长(小时)" align="center" width="130">
          <template #default="{row}">
            <el-tag v-if="row.rainDuration > 0" type="primary">{{ row.rainDuration }}h</el-tag>
            <span v-else>--</span>
          </template>
        </el-table-column>
        <el-table-column prop="rainCount" label="降雨次数" align="center" width="100" />
        <el-table-column prop="maxRainIntensity" label="最大雨强(mm/h)" align="center" width="140">
          <template #default="{row}">
            {{ row.maxRainIntensity > 0 ? row.maxRainIntensity : '--' }}
          </template>
        </el-table-column>
        <el-table-column prop="rainLevel" label="降雨等级" align="center" width="120">
          <template #default="{row}">
            <el-tag v-if="row.rainLevel === '无雨'" type="info">无雨</el-tag>
            <el-tag v-else-if="row.rainLevel === '小雨'" type="success">小雨</el-tag>
            <el-tag v-else-if="row.rainLevel === '中雨'" type="warning">中雨</el-tag>
            <el-tag v-else-if="row.rainLevel === '大雨'" type="danger">大雨</el-tag>
            <el-tag v-else type="danger" effect="dark">暴雨</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="降雨时段" align="center" min-width="200">
          <template #default="{row}">
            <span v-if="row.rainPeriods.length === 0">--</span>
            <el-tooltip v-else :content="row.rainPeriods.join('、')" placement="top">
              <span class="rain-periods">{{ row.rainPeriods.slice(0, 2).join('、') }}
                <span v-if="row.rainPeriods.length > 2">等{{ row.rainPeriods.length }}个时段</span>
              </span>
            </el-tooltip>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 数据统计汇总表格 -->
    <el-card class="data-card">
      <template #header>
        <div class="card-header">
          <span>数据统计分析</span>
          <el-tag type="warning">本时段</el-tag>
        </div>
      </template>
      <el-table :data="[statistics]" border style="width: 100%" :show-header="true">
        <el-table-column label="指标" align="center">
          <template #default>
            <strong>最高/最低/平均</strong>
          </template>
        </el-table-column>
        <el-table-column label="温度(°C)" align="center">
          <template #default="{row}">
            <div>高: {{ row.maxTemp }}</div>
            <div>低: {{ row.minTemp }}</div>
            <div class="avg-text">均: {{ row.avgTemp }}</div>
          </template>
        </el-table-column>
        <el-table-column label="湿度(%)" align="center">
          <template #default="{row}">
            <div>高: {{ row.maxHum }}</div>
            <div>低: {{ row.minHum }}</div>
            <div class="avg-text">均: {{ row.avgHum }}</div>
          </template>
        </el-table-column>
        <el-table-column label="风速(m/s)" align="center">
          <template #default="{row}">
            <div>最大: {{ row.maxWind }}</div>
            <div class="avg-text">平均: {{ row.avgWind }}</div>
          </template>
        </el-table-column>
        <el-table-column label="气压(hPa)" align="center">
          <template #default="{row}">
            <div>高: {{ row.maxPressure }}</div>
            <div>低: {{ row.minPressure }}</div>
          </template>
        </el-table-column>
        <el-table-column label="光照(lux)" align="center">
          <template #default="{row}">
            <div>最大: {{ row.maxLight }}</div>
            <div class="avg-text">平均: {{ row.avgLight }}</div>
          </template>
        </el-table-column>
        <el-table-column label="降雨量(mm)" align="center">
          <template #default="{row}">
            <div class="rain-total">累计: {{ row.totalRain }}</div>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 实时数据表格（最新一条） -->
    <el-card class="data-card" v-if="latestData">
      <template #header>
        <div class="card-header">
          <span>实时监测数据</span>
          <el-tag type="danger" effect="dark">最新</el-tag>
        </div>
      </template>
      <el-table :data="[latestData]" border style="width: 100%" :header-cell-style="{background:'#f5f7fa'}">
        <el-table-column prop="time" label="时间" width="180">
          <template #default="{row}">
            {{ formatTime(row.time) }}
          </template>
        </el-table-column>
        <el-table-column prop="temperature" label="温度(°C)" align="center">
          <template #default="{row}">
            <span :class="getTempClass(row.temperature)">{{ row.temperature || '--' }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="humidity" label="湿度(%)" align="center" />
        <el-table-column prop="wind_speed" label="风速(m/s)" align="center" />
        <el-table-column prop="wind_direction" label="风向(°)" align="center" />
        <el-table-column prop="pressure" label="气压(hPa)" align="center" />
        <el-table-column prop="light_intensity" label="光照(lux)" align="center" />
        <el-table-column prop="rainfall" label="降雨量(mm)" align="center" />
      </el-table>
    </el-card>

    <!-- 历史数据明细表格 -->
    <el-card class="data-card" v-loading="loading">
      <template #header>
        <div class="card-header">
          <span>历史数据明细</span>
          <span class="header-desc">共 {{ historyData.length }} 条记录</span>
        </div>
      </template>
      
      <el-table 
        :data="paginatedData" 
        border 
        stripe
        style="width: 100%"
        :header-cell-style="{background:'#f5f7fa', color: '#606266'}"
        height="400"
      >
        <el-table-column type="index" label="序号" width="70" align="center" />
        <el-table-column prop="time" label="时间" width="180" sortable>
          <template #default="{row}">
            <el-icon><Clock /></el-icon>
            {{ formatTime(row.time) }}
          </template>
        </el-table-column>
        <el-table-column label="温度(°C)" align="center">
          <template #default="{row}">
            <el-tag :type="getTempTagType(row.temperature)" size="small">
              {{ row.temperature !== null ? row.temperature.toFixed(1) : '--' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="湿度(%)" align="center">
          <template #default="{row}">
            <el-tag :type="getHumidityTagType(row.humidity)" size="small">
              {{ row.humidity !== null ? row.humidity.toFixed(1) : '--' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="风速(m/s)" align="center">
          <template #default="{row}">
            <span :class="getWindClass(row.wind_speed)">
              {{ row.wind_speed !== null ? row.wind_speed.toFixed(1) : '--' }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="风向" align="center" width="100">
          <template #default="{row}">
            <div v-if="row.wind_direction !== null" class="wind-cell">
              <el-icon :style="{ transform: `rotate(${row.wind_direction}deg)` }"><Position /></el-icon>
              <span>{{ degreeToDirection(row.wind_direction) }}</span>
            </div>
            <span v-else>--</span>
          </template>
        </el-table-column>
        <el-table-column label="气压(hPa)" align="center" width="120">
          <template #default="{row}">
            {{ row.pressure !== null ? row.pressure.toFixed(1) : '--' }}
          </template>
        </el-table-column>
        <el-table-column label="光照(lux)" align="center" width="120">
          <template #default="{row}">
            {{ row.light_intensity !== null ? row.light_intensity.toFixed(0) : '--' }}
          </template>
        </el-table-column>
        <el-table-column label="降雨量(mm)" align="center" width="120">
          <template #default="{row}">
            <span :class="row.rainfall > 0 ? 'rain-active' : ''">
              {{ row.rainfall !== null ? row.rainfall.toFixed(1) : '--' }}
            </span>
          </template>
        </el-table-column>
      </el-table>
      
      <!-- 分页 -->
      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :page-sizes="[10, 20, 50, 100]"
        :total="historyData.length"
        layout="total, sizes, prev, pager, next, jumper"
        class="pagination"
        @size-change="handleSizeChange"
        @current-change="handleCurrentChange"
      />
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, nextTick } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  ArrowLeft,
  Refresh,
  Clock,
  Download,
  Search,
  Sunny,
  Cloudy,
  WindPower,
  Umbrella,
  Position
} from '@element-plus/icons-vue'
import * as echarts from 'echarts'
import { generalDeviceAPI } from '@/api/generalDevice'

const route = useRoute()
const deviceId = route.params.id as string

// 设备信息
const deviceInfo = ref({
  code: '',
  name: ''
})

// 数据状态
const loading = ref(false)
const historyData = ref<any[]>([])
const latestData = ref<any>(null)

// 查询表单
const queryForm = ref({
  startTime: '',
  endTime: ''
})
const quickRange = ref('week')

// 分页
const currentPage = ref(1)
const pageSize = ref(20)
const paginatedData = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return historyData.value.slice(start, end)
})

// 图表实例
let tempHumChart: any = null
let windRainChart: any = null
let pressureChart: any = null
let lightChart: any = null
let windDirectionChart: any = null

// 风向编码转文字（支持0-8编码和角度制）
const degreeToDirection = (value: number): string => {
  if (value === null || value === undefined) return '--'
  
  // 0-8 编码（气象标准）：0=静风, 1=北, 2=东北, 3=东, 4=东南, 5=南, 6=西南, 7=西, 8=西北
  if (value >= 0 && value <= 8 && Number.isInteger(value)) {
    const codeMap = ['静风', '北', '东北', '东', '东南', '南', '西南', '西', '西北']
    return codeMap[value] || '--'
  }
  
  // 角度制（0-360度）兜底
  const directions = ['北', '东北', '东', '东南', '南', '西南', '西', '西北']
  const index = Math.round(value / 45) % 8
  return directions[index]
}

// 风向编码转角度（用于图表箭头旋转）
const codeToDegree = (code: number): number => {
  if (code === null || code === undefined || code === 0) return 0 // 0或静风默认朝上
  // 1-8 编码转角度：1=0°, 2=45°, 3=90°, 4=135°, 5=180°, 6=225°, 7=270°, 8=315°
  return (code - 1) * 45
}

// 获取降雨等级
const getRainLevel = (rainfall: number): string => {
  if (rainfall === 0) return '无雨'
  if (rainfall < 10) return '小雨'
  if (rainfall < 25) return '中雨'
  if (rainfall < 50) return '大雨'
  return '暴雨'
}

// 获取降雨样式类
const getRainfallClass = (rain: number) => {
  if (rain === 0) return ''
  if (rain < 10) return 'rain-light'
  if (rain < 25) return 'rain-medium'
  return 'rain-heavy'
}

// 格式化时间
const formatTime = (timeStr: string | undefined) => {
  if (!timeStr) return '--'
  const date = new Date(timeStr)
  return date.toLocaleString('zh-CN', {
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

// 计算统计数据
const todayStats = computed(() => {
  if (!historyData.value.length) {
    return [
      { label: '平均温度', value: '--', unit: '°C', icon: 'Sunny', type: 'temp' },
      { label: '平均湿度', value: '--', unit: '%', icon: 'Cloudy', type: 'hum' },
      { label: '最大风速', value: '--', unit: 'm/s', icon: 'WindPower', type: 'wind' },
      { label: '累计降雨', value: '--', unit: 'mm', icon: 'Umbrella', type: 'rain' }
    ]
  }
  
  const temps = historyData.value.map(d => d.temperature).filter(v => v !== null)
  const hums = historyData.value.map(d => d.humidity).filter(v => v !== null)
  const winds = historyData.value.map(d => d.wind_speed).filter(v => v !== null)
  const rains = historyData.value.map(d => d.rainfall).filter(v => v !== null)
  
  const avgTemp = temps.length ? (temps.reduce((a, b) => a + b, 0) / temps.length).toFixed(1) : '--'
  const avgHum = hums.length ? (hums.reduce((a, b) => a + b, 0) / hums.length).toFixed(1) : '--'
  const maxWind = winds.length ? Math.max(...winds).toFixed(1) : '--'
  const totalRain = rains.length ? rains.reduce((a, b) => a + b, 0).toFixed(1) : '--'
  
  return [
    { label: '平均温度', value: avgTemp, unit: '°C', icon: 'Sunny', type: 'temp' },
    { label: '平均湿度', value: avgHum, unit: '%', icon: 'Cloudy', type: 'hum' },
    { label: '最大风速', value: maxWind, unit: 'm/s', icon: 'WindPower', type: 'wind' },
    { label: '累计降雨', value: totalRain, unit: 'mm', icon: 'Umbrella', type: 'rain' }
  ]
})

// 统计分析对象
const statistics = computed(() => {
  if (!historyData.value.length) {
    return {
      maxTemp: '--', minTemp: '--', avgTemp: '--',
      maxHum: '--', minHum: '--', avgHum: '--',
      maxWind: '--', avgWind: '--',
      maxPressure: '--', minPressure: '--',
      maxLight: '--', avgLight: '--',
      totalRain: '--'
    }
  }
  
  const calcStats = (arr: number[]) => {
    if (!arr.length) return { max: '--', min: '--', avg: '--' }
    return {
      max: Math.max(...arr).toFixed(1),
      min: Math.min(...arr).toFixed(1),
      avg: (arr.reduce((a, b) => a + b, 0) / arr.length).toFixed(1)
    }
  }
  
  const temps = historyData.value.map(d => d.temperature).filter(v => v !== null) as number[]
  const hums = historyData.value.map(d => d.humidity).filter(v => v !== null) as number[]
  const winds = historyData.value.map(d => d.wind_speed).filter(v => v !== null) as number[]
  const pressures = historyData.value.map(d => d.pressure).filter(v => v !== null) as number[]
  const lights = historyData.value.map(d => d.light_intensity).filter(v => v !== null) as number[]
  const rains = historyData.value.map(d => d.rainfall).filter(v => v !== null) as number[]
  
  const tempStats = calcStats(temps)
  const humStats = calcStats(hums)
  const windStats = calcStats(winds)
  const pressureStats = calcStats(pressures)
  const lightStats = calcStats(lights)
  
  return {
    maxTemp: tempStats.max, minTemp: tempStats.min, avgTemp: tempStats.avg,
    maxHum: humStats.max, minHum: humStats.min, avgHum: humStats.avg,
    maxWind: windStats.max, avgWind: windStats.avg,
    maxPressure: pressureStats.max, minPressure: pressureStats.min,
    maxLight: lightStats.max, avgLight: lightStats.avg,
    totalRain: rains.length ? rains.reduce((a, b) => a + b, 0).toFixed(1) : '--'
  }
})

// 按日期汇总（精简版）
const dailySummary = computed(() => {
  const groups: any = {}
  
  historyData.value.forEach(item => {
    const date = new Date(item.time).toLocaleDateString('zh-CN')
    if (!groups[date]) {
      groups[date] = {
        date,
        records: [],
        temps: [],
        hums: []
      }
    }
    groups[date].records.push(item)
    if (item.temperature !== null) groups[date].temps.push(item.temperature)
    if (item.humidity !== null) groups[date].hums.push(item.humidity)
  })
  
  return Object.values(groups).map((day: any) => {
    const maxTemp = Math.max(...day.temps)
    const minTemp = Math.min(...day.temps)
    const maxTempRecord = day.records.find((r: any) => r.temperature === maxTemp)
    const minTempRecord = day.records.find((r: any) => r.temperature === minTemp)
    
    return {
      date: day.date,
      recordCount: day.records.length,
      maxTemp: maxTemp.toFixed(1),
      minTemp: minTemp.toFixed(1),
      avgTemp: (day.temps.reduce((a: number, b: number) => a + b, 0) / day.temps.length).toFixed(1),
      avgHum: (day.hums.reduce((a: number, b: number) => a + b, 0) / day.hums.length).toFixed(1),
      maxTempTime: maxTempRecord?.time,
      minTempTime: minTempRecord?.time
    }
  })
})

// 降雨量分析数据
const rainfallAnalysis = computed(() => {
  const groups: any = {}
  
  historyData.value.forEach(item => {
    const date = new Date(item.time).toLocaleDateString('zh-CN')
    if (!groups[date]) {
      groups[date] = {
        date,
        records: [],
        rains: [],
        rainHours: new Set()
      }
    }
    groups[date].records.push(item)
    if (item.rainfall !== null && item.rainfall > 0) {
      groups[date].rains.push(item.rainfall)
      const hour = new Date(item.time).getHours()
      groups[date].rainHours.add(hour)
    }
  })
  
  return Object.values(groups).map((day: any) => {
    const totalRain = day.rains.reduce((a: number, b: number) => a + b, 0)
    const rainPeriods = Array.from(day.rainHours).sort((a: any, b: any) => a - b).map((h: any) => `${h}:00`)
    
    const hourlyRain: any = {}
    day.records.forEach((r: any) => {
      if (r.rainfall > 0) {
        const hour = new Date(r.time).getHours()
        if (!hourlyRain[hour]) hourlyRain[hour] = 0
        hourlyRain[hour] += r.rainfall
      }
    })
    const maxRainIntensity = Object.values(hourlyRain).length > 0 ? Math.max(...Object.values(hourlyRain) as number[]).toFixed(1) : '0.0'
    
    return {
      date: day.date,
      totalRain: totalRain.toFixed(1),
      rainDuration: day.rainHours.size,
      rainCount: day.rains.length,
      maxRainIntensity,
      rainLevel: getRainLevel(totalRain),
      rainPeriods
    }
  }).sort((a: any, b: any) => new Date(b.date).getTime() - new Date(a.date).getTime())
})

// 快速时间范围选择
const handleQuickRangeChange = (val: string) => {
  const end = new Date()
  const start = new Date()
  
  if (val === 'today') {
    start.setHours(0, 0, 0, 0)
  } else if (val === 'week') {
    start.setDate(start.getDate() - 7)
  } else if (val === 'month') {
    start.setDate(start.getDate() - 30)
  }
  
  queryForm.value.startTime = start.toISOString().slice(0, 19)
  queryForm.value.endTime = end.toISOString().slice(0, 19)
}

// 获取温度样式类
const getTempClass = (temp: number | null) => {
  if (temp === null) return ''
  if (temp >= 35) return 'temp-high'
  if (temp <= 0) return 'temp-low'
  return 'temp-normal'
}

const getTempTagType = (temp: number | null) => {
  if (temp === null) return 'info'
  if (temp >= 35) return 'danger'
  if (temp <= 0) return 'primary'
  return 'success'
}

const getHumidityTagType = (hum: number | null) => {
  if (hum === null) return 'info'
  if (hum >= 80) return 'warning'
  if (hum <= 30) return 'danger'
  return 'success'
}

const getWindClass = (wind: number | null) => {
  if (wind === null) return ''
  if (wind >= 10) return 'wind-strong'
  return ''
}

// 加载设备信息
const loadDeviceInfo = async () => {
  try {
    const response = await generalDeviceAPI.getWtDataByList([deviceId])
    if (response.code === 0 && response.data && response.data.length > 0) {
      const data = response.data[0]
      deviceInfo.value = {
        code: data.code,
        name: data.name
      }
    }
  } catch (error) {
    console.error('加载设备信息失败:', error)
  }
}

// 加载历史数据
const loadHistoryData = async () => {
  loading.value = true
  try {
    const params = {
      xx_id: deviceId,
      start_time: queryForm.value.startTime || new Date(Date.now() - 7 * 24 * 60 * 60 * 1000).toISOString().slice(0, 19),
      end_time: queryForm.value.endTime || new Date().toISOString().slice(0, 19)
    }
    
    const response = await generalDeviceAPI.getWtDataById(params)
    if (response.code === 0) {
      historyData.value = response.data || []
      if (historyData.value.length > 0) {
        latestData.value = historyData.value[0]
      } else {
        latestData.value = null
      }
      
      nextTick(() => {
        initCharts()
      })
    }
  } catch (error: any) {
    ElMessage.error('加载数据失败: ' + error.message)
  } finally {
    loading.value = false
  }
}

// 查询按钮
const handleQuery = () => {
  if (!queryForm.value.startTime || !queryForm.value.endTime) {
    ElMessage.warning('请选择开始和结束时间')
    return
  }
  currentPage.value = 1
  loadHistoryData()
}

// 刷新全部
const refreshAll = async () => {
  loading.value = true
  await Promise.all([
    loadDeviceInfo(),
    loadHistoryData()
  ])
  loading.value = false
  ElMessage.success('数据刷新完成')
}

// 初始化图表
const initCharts = () => {
  if (historyData.value.length === 0) return
  
  // 统一处理数据
  const chartData = historyData.value.map(item => ({
    time: new Date(item.time).toLocaleString('zh-CN', { hour: '2-digit', minute: '2-digit' }),
    temp: item.temperature,
    hum: item.humidity,
    wind: item.wind_speed,
    rain: item.rainfall,
    pressure: item.pressure,
    light: item.light_intensity,
    windDir: item.wind_direction
  })).reverse()
  
  const times = chartData.map(d => d.time)
  const temps = chartData.map(d => d.temp)
  const hums = chartData.map(d => d.hum)
  const winds = chartData.map(d => d.wind)
  const rains = chartData.map(d => d.rain)
  const pressures = chartData.map(d => d.pressure)
  const lights = chartData.map(d => d.light)

  // 温度湿度图表
  if (tempHumChart) tempHumChart.dispose()
  tempHumChart = echarts.init(document.getElementById('tempHumChart'))
  tempHumChart.setOption({
    tooltip: { trigger: 'axis' },
    legend: { data: ['温度', '湿度'] },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: { type: 'category', data: times, axisLabel: { rotate: 45 } },
    yAxis: [
      { type: 'value', name: '温度(°C)', position: 'left' },
      { type: 'value', name: '湿度(%)', position: 'right' }
    ],
    series: [
      {
        name: '温度',
        type: 'line',
        data: temps,
        smooth: true,
        lineStyle: { color: '#ff6b6b', width: 3 },
        itemStyle: { color: '#ff6b6b' }
      },
      {
        name: '湿度',
        type: 'line',
        yAxisIndex: 1,
        data: hums,
        smooth: true,
        lineStyle: { color: '#4d96ff', width: 3 },
        itemStyle: { color: '#4d96ff' }
      }
    ]
  })

  // 降雨量图表（仅显示柱状图，悬浮时显示数值）
  if (windRainChart) windRainChart.dispose()
  windRainChart = echarts.init(document.getElementById('windRainChart'))
  windRainChart.setOption({
    tooltip: { 
      trigger: 'axis',
      formatter: function(params: any) {
        const time = params[0].name
        const rain = params[0].value !== null ? params[0].value.toFixed(1) : '--'
        return `${time}<br/>降雨量: <strong>${rain} mm</strong>`
      }
    },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: { 
      type: 'category', 
      data: times, 
      axisLabel: { rotate: 45 },
      axisTick: { alignWithLabel: true }
    },
    yAxis: [
      { 
        type: 'value', 
        name: '降雨量(mm)', 
        position: 'left',
        axisLabel: { formatter: '{value} mm' },
        splitLine: { lineStyle: { type: 'dashed', color: '#eee' } }
      }
    ],
    series: [
      {
        name: '降雨量',
        type: 'bar',
        data: rains,
        itemStyle: { 
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#1890ff' },
            { offset: 1, color: '#36cfc9' }
          ]),
          borderRadius: [4, 4, 0, 0]
        },
        barWidth: '60%',
        emphasis: {
          itemStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: '#40a9ff' },
              { offset: 1, color: '#1890ff' }
            ])
          }
        }
      }
    ]
  })

  // 气压图表
  if (pressureChart) pressureChart.dispose()
  pressureChart = echarts.init(document.getElementById('pressureChart'))
  pressureChart.setOption({
    tooltip: { trigger: 'axis' },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: { type: 'category', data: times, axisLabel: { rotate: 45 } },
    yAxis: { type: 'value', name: '气压(hPa)', min: 'dataMin', max: 'dataMax' },
    series: [{
      type: 'line',
      data: pressures,
      smooth: true,
      lineStyle: { color: '#722ed1', width: 3 },
      areaStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: 'rgba(114, 46, 209, 0.3)' },
          { offset: 1, color: 'rgba(114, 46, 209, 0.05)' }
        ])
      }
    }]
  })

  // 光照图表
  if (lightChart) lightChart.dispose()
  lightChart = echarts.init(document.getElementById('lightChart'))
  lightChart.setOption({
    tooltip: { trigger: 'axis' },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: { type: 'category', data: times, axisLabel: { rotate: 45 } },
    yAxis: { type: 'value', name: '光照(lux)' },
    series: [{
      type: 'line',
      data: lights,
      smooth: true,
      lineStyle: { color: '#faad14', width: 3 },
      itemStyle: { color: '#faad14' },
      areaStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: 'rgba(250, 173, 20, 0.3)' },
          { offset: 1, color: 'rgba(250, 173, 20, 0.05)' }
        ])
      }
    }]
  })
  
  // 风速风向趋势图（带箭头，使用0-8编码）
  if (windDirectionChart) windDirectionChart.dispose()
  windDirectionChart = echarts.init(document.getElementById('windDirectionChart'))
  
  // 风向箭头数据（使用 0-8 编码转换）
  const arrowData = chartData
    .filter(d => d.wind !== null && d.windDir !== null && d.windDir !== 0) // 过滤掉静风(0)
    .map(d => ({
      value: [d.time, d.wind],
      symbolRotate: codeToDegree(d.windDir) - 180, // 转换编码为角度，再减180让箭头指向来风方向
      symbolSize: Math.max(12, d.wind * 4), // 根据风速调整箭头大小
      itemStyle: {
        color: d.wind > 10 ? '#ff4d4f' : d.wind > 5 ? '#faad14' : '#52c41a'
      },
      windCode: d.windDir,
      directionText: degreeToDirection(d.windDir)
    }))

  windDirectionChart.setOption({
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'cross' },
      formatter: function(params: any) {
        const lineData = params.find((p: any) => p.seriesType === 'line')
        const scatterData = params.find((p: any) => p.seriesType === 'scatter')
        
        if (!lineData) return ''
        
        const time = lineData.name
        const windSpeed = lineData.value !== null ? lineData.value.toFixed(1) : '--'
        
        let windDirStr = '--'
        let dirText = '--'
        if (scatterData && scatterData.data) {
          windDirStr = scatterData.data.windCode
          dirText = scatterData.data.directionText
        }
        
        return `
          <div style="padding: 10px;">
            <div style="font-weight: bold; margin-bottom: 8px; border-bottom: 1px solid #eee; padding-bottom: 5px;">${time}</div>
            <div style="display: flex; align-items: center; gap: 8px; margin: 4px 0;">
              <span style="display: inline-block; width: 10px; height: 10px; background: #52c41a; border-radius: 50%;"></span>
              <span>风速: <strong>${windSpeed} m/s</strong></span>
            </div>
            <div style="display: flex; align-items: center; gap: 8px; margin: 4px 0;">
              <span style="display: inline-block; width: 10px; height: 10px; background: #1890ff; border-radius: 50%;"></span>
              <span>风向: <strong>${dirText} (${windDirStr})</strong></span>
            </div>
          </div>
        `
      }
    },
    legend: {
      data: ['风速', '风向'],
      top: 10
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '15%',
      top: '15%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: times,
      boundaryGap: false,
      axisLabel: { rotate: 45 }
    },
    yAxis: [
      {
        type: 'value',
        name: '风速(m/s)',
        position: 'left',
        axisLine: { show: true, lineStyle: { color: '#52c41a' } },
        axisLabel: { formatter: '{value} m/s' },
        splitLine: { lineStyle: { type: 'dashed' } }
      }
    ],
    series: [
      {
        name: '风速',
        type: 'line',
        data: winds,
        smooth: true,
        lineStyle: { color: '#52c41a', width: 3 },
        itemStyle: { color: '#52c41a' },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(82, 196, 26, 0.3)' },
            { offset: 1, color: 'rgba(82, 196, 26, 0.05)' }
          ])
        },
        markPoint: {
          data: [
            { type: 'max', name: '最大风速' },
            { type: 'min', name: '最小风速' }
          ]
        }
      },
      {
        name: '风向',
        type: 'scatter',
        data: arrowData,
        symbol: 'path://M12 2L15 9L22 9L16 14L18 21L12 17L6 21L8 14L2 9L9 9Z',
        symbolSize: 15,
        itemStyle: {
          color: '#1890ff'
        },
        label: {
          show: true,
          position: 'top',
          formatter: function(params: any) {
            return params.data.directionText
          },
          fontSize: 10,
          color: '#666',
          distance: 5
        },
        tooltip: {
          show: false
        }
      }
    ],
    dataZoom: [
      {
        type: 'inside',
        start: 0,
        end: 100
      },
      {
        start: 0,
        end: 100,
        height: 20,
        bottom: 20,
        handleIcon: 'path://M10.7,11.9v-1.3H9.3v1.3c-4.9,0.3-8.8,4.4-8.8,9.4c0,5,3.9,9.1,8.8,9.4v1.3h1.3v-1.3c4.9-0.3,8.8-4.4,8.8-9.4C19.5,16.3,15.6,12.2,10.7,11.9z M13.3,24.4H6.7V23h6.6V24.4z M13.3,19.6H6.7v-1.4h6.6V19.6z',
        handleSize: '80%',
        handleStyle: {
          color: '#fff',
          shadowBlur: 3,
          shadowColor: 'rgba(0, 0, 0, 0.6)',
          shadowOffsetX: 2,
          shadowOffsetY: 2
        }
      }
    ]
  })
}

// 分页处理
const handleSizeChange = (val: number) => {
  pageSize.value = val
  currentPage.value = 1
}

const handleCurrentChange = (val: number) => {
  currentPage.value = val
}

// 导出数据
const exportData = () => {
  if (historyData.value.length === 0) {
    ElMessage.warning('暂无数据可导出')
    return
  }

  const headers = ['序号', '时间', '温度(°C)', '湿度(%)', '风速(m/s)', '风向', '气压(hPa)', '光照(lux)', '降雨量(mm)']
  
  const rows = historyData.value.map((item, index) => [
    index + 1,
    formatTime(item.time),
    item.temperature !== null ? item.temperature.toFixed(1) : '--',
    item.humidity !== null ? item.humidity.toFixed(1) : '--',
    item.wind_speed !== null ? item.wind_speed.toFixed(1) : '--',
    degreeToDirection(item.wind_direction), // 使用修复后的函数转换风向
    item.pressure !== null ? item.pressure.toFixed(1) : '--',
    item.light_intensity !== null ? item.light_intensity.toFixed(0) : '--',
    item.rainfall !== null ? item.rainfall.toFixed(1) : '--'
  ])

  const csvContent = [
    headers.join(','),
    ...rows.map(row => row.map(cell => `"${cell}"`).join(','))
  ].join('\n')

  const BOM = '\uFEFF'
  const blob = new Blob([BOM + csvContent], { type: 'text/csv;charset=utf-8;' })
  
  const link = document.createElement('a')
  const url = URL.createObjectURL(blob)
  link.href = url
  
  const now = new Date()
  const timestamp = `${now.getFullYear()}${String(now.getMonth()+1).padStart(2,'0')}${String(now.getDate()).padStart(2,'0')}_${String(now.getHours()).padStart(2,'0')}${String(now.getMinutes()).padStart(2,'0')}${String(now.getSeconds()).padStart(2,'0')}`
  const filename = `${deviceInfo.value.name || '气象数据'}_${timestamp}.csv`
  
  link.download = filename
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  URL.revokeObjectURL(url)
  
  ElMessage.success(`成功导出 ${historyData.value.length} 条数据`)
}

// 响应式调整
const handleResize = () => {
  tempHumChart?.resize()
  windRainChart?.resize()
  pressureChart?.resize()
  lightChart?.resize()
  windDirectionChart?.resize()
}

onMounted(() => {
  handleQuickRangeChange('week')
  loadDeviceInfo()
  loadHistoryData()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  tempHumChart?.dispose()
  windRainChart?.dispose()
  pressureChart?.dispose()
  lightChart?.dispose()
  windDirectionChart?.dispose()
})
</script>

<style scoped lang="scss">
.wt-device-detail {
  padding: 20px;
  max-width: 1800px;
  margin: 0 auto;
  background-color: #f5f7fa;
  min-height: 100vh;

  .detail-header {
    display: flex;
    align-items: center;
    gap: 20px;
    margin-bottom: 20px;
    background: #fff;
    padding: 16px 20px;
    border-radius: 8px;
    box-shadow: 0 2px 12px rgba(0,0,0,0.05);

    h1 {
      margin: 0;
      font-size: 24px;
      color: #2d3748;
      flex: 1;
    }

    .header-actions {
      display: flex;
      gap: 10px;
    }
  }

  .core-info-card {
    margin-bottom: 20px;
    
    :deep(.el-descriptions) {
      margin-bottom: 0;
    }
  }

  .stats-row {
    margin-bottom: 20px;

    .stat-card {
      .stat-content {
        display: flex;
        align-items: center;
        gap: 16px;
        
        .stat-icon {
          padding: 16px;
          border-radius: 12px;
          background: rgba(255,255,255,0.3);
          
          .el-icon {
            color: #fff;
          }
        }
        
        .stat-info {
          .stat-value {
            font-size: 28px;
            font-weight: bold;
            color: #fff;
          }
          
          .stat-label {
            font-size: 14px;
            color: rgba(255,255,255,0.9);
            margin-top: 4px;
          }
        }
      }

      &.temp {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      }
      
      &.hum {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
      }
      
      &.wind {
        background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
      }
      
      &.rain {
        background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
      }
    }
  }

  .filter-card {
    margin-bottom: 20px;

    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
    }

    .query-form {
      .el-form-item {
        margin-bottom: 0;
        margin-right: 20px;
      }
    }
  }

  .data-card {
    margin-top: 20px;
    margin-bottom: 20px;

    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      
      .header-desc {
        color: #909399;
        font-size: 14px;
      }
    }

    .pagination {
      margin-top: 16px;
      justify-content: flex-end;
    }
  }

  .chart-row {
    margin-top: 20px;
  }

  .chart-card {
    .chart-container {
      height: 350px;
      width: 100%;
    }
    
    .chart-container-large {
      height: 450px;
      width: 100%;
    }
  }
  
  .chart-card + .chart-card {
    margin-top: 0;
  }

  // 表格样式优化
  :deep(.el-table) {
    .temp-high { color: #ff4d4f; font-weight: bold; }
    .temp-low { color: #1890ff; font-weight: bold; }
    .temp-normal { color: #52c41a; }
    .wind-strong { color: #faad14; font-weight: bold; }
    .wind-danger { color: #ff4d4f; font-weight: bold; }
    .wind-warning { color: #faad14; font-weight: bold; }
    .rain-active { color: #1890ff; font-weight: bold; }
    .rain-light { color: #52c41a; }
    .rain-medium { color: #faad14; font-weight: bold; }
    .rain-heavy { color: #ff4d4f; font-weight: bold; }
    .avg-text { color: #1890ff; font-weight: 600; }
    .rain-total { color: #1890ff; font-weight: bold; font-size: 16px; }
    .time-info { font-size: 12px; color: #909399; margin: 2px 0; }
    
    .rain-periods {
      color: #606266;
      font-size: 13px;
    }
    
    .wind-direction {
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 4px;
      
      .el-icon {
        color: #409eff;
        transition: transform 0.3s;
      }
      
      small {
        color: #909399;
        font-size: 12px;
      }
    }
    
    .wind-cell {
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 2px;
      
      .el-icon {
        color: #409eff;
        font-size: 16px;
      }
      
      span {
        font-size: 12px;
        color: #606266;
      }
    }
    
    .direction-distribution {
      display: flex;
      justify-content: space-around;
      align-items: center;
      padding: 4px 0;
      
      .direction-item {
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 2px;
        padding: 2px 6px;
        border-radius: 4px;
        background: #f0f2f5;
        
        .dir-label {
          font-size: 12px;
          color: #606266;
          font-weight: 500;
        }
        
        .dir-bar {
          height: 4px;
          background: #409eff;
          border-radius: 2px;
          transition: width 0.3s;
          min-width: 4px;
        }
      }
    }
  }
}

@media (max-width: 768px) {
  .wt-device-detail {
    padding: 10px;
    
    .detail-header {
      flex-wrap: wrap;
      
      h1 {
        font-size: 18px;
      }
    }
    
    .stats-row {
      .el-col {
        margin-bottom: 10px;
      }
    }
    
    .chart-container {
      height: 250px !important;
    }
    
    .chart-container-large {
      height: 350px !important;
    }
  }
}
</style>