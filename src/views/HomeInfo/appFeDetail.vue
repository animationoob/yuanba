<template>
  <div class="fe-device-detail">
    <!-- 头部保持不变 -->
    <header class="detail-header">
      <el-button @click="$router.back()" type="primary" link>
        <el-icon><ArrowLeft /></el-icon> 返回设备列表
      </el-button>
      <h1>飞蛾设备监测中心: {{ deviceInfo.name }}</h1>
      <div class="header-actions">
        <el-button type="primary" @click="goToWeatherDetail">
          <el-icon><TrendCharts /></el-icon> 气象数据分析
        </el-button>
        <el-button type="success" @click="refreshAll" :loading="loading">
          <el-icon><Refresh /></el-icon> 刷新数据
        </el-button>
      </div>
    </header>

    <!-- 设备核心信息卡片保持不变 -->
    <el-card class="core-info-card">
      <template #header>
        <span>设备核心信息</span>
      </template>
      <el-descriptions :column="4" border>
        <el-descriptions-item label="设备ID">{{ deviceId }}</el-descriptions-item>
        <el-descriptions-item label="设备编码">{{ deviceInfo.code }}</el-descriptions-item>
        <el-descriptions-item label="设备名称">{{ deviceInfo.name }}</el-descriptions-item>
        <el-descriptions-item label="最新检测">
          <el-tag v-if="latestData" type="success">
            {{ formatTime(latestData.time) }}
          </el-tag>
          <el-tag v-else type="info">暂无数据</el-tag>
        </el-descriptions-item>
      </el-descriptions>
      
      <div class="today-stats">
        <div class="stat-item">
          <div class="stat-label">今日最高温</div>
          <div class="stat-value temp">{{ todayMaxTemp }}°C</div>
        </div>
        <div class="stat-item">
          <div class="stat-label">今日平均湿</div>
          <div class="stat-value hum">{{ todayAvgHum }}%</div>
        </div>
        <div class="stat-item">
          <div class="stat-label">总捕捉数</div>
          <div class="stat-value quantity">{{ totalQuantity }}只</div>
        </div>
        <div class="stat-item">
          <div class="stat-label">检测图片</div>
          <div class="stat-value image">{{ images.length }}张</div>
        </div>
      </div>
    </el-card>

    <!-- 检测图片库 - 修改为分页显示 -->
    <el-card class="images-card">
      <template #header>
        <div class="card-header">
          <span class="title">检测图片库</span>
          <div class="header-extra">
            <el-tag type="info" size="large">共 {{ images.length }} 张图片</el-tag>
            <el-button type="primary" size="small" @click="openImageTable">
              <el-icon><Grid /></el-icon> 管理图片
            </el-button>
          </div>
        </div>
      </template>
      
      <div class="image-grid" v-loading="imageLoading">
        <div 
          v-for="img in paginatedImages" 
          :key="img.imageid" 
          class="image-item"
          @click="openPreview(img)"
        >
          <div class="image-wrapper">
            <el-image 
              :src="getImagePath(img.imgpath)"
              fit="cover"
              class="detection-image"
              lazy
            />
            
            <div class="quantity-badge">
              <el-tag :type="img.quantity > 0 ? 'danger' : 'info'" size="large" effect="dark">
                <el-icon><Check /></el-icon> {{ img.quantity }}只
              </el-tag>
            </div>
            
            <div class="annotation-status">
              <el-tag 
                :type="img.quantity > 0 ? 'success' : 'warning'" 
                size="small"
                effect="dark"
              >
                {{ img.quantity > 0 ? '已标注' : '待标注' }}
              </el-tag>
            </div>
          </div>
          
          <div class="image-info">
            <div class="info-row">
              <el-icon><Clock /></el-icon>
              <span class="value">{{ formatTime(img.time) }}</span>
            </div>
            <div class="info-row">
              <el-icon><Crop /></el-icon>
              <span class="value">框数: {{ parseBoxes(img.box_coords).length }}</span>
            </div>
          </div>
        </div>
      </div>
      
      <!-- 分页控件 -->
      <div class="pagination-container" v-if="images.length > pageSize">
        <el-pagination
          v-model:current-page="currentPage"
          :page-size="pageSize"
          :total="images.length"
          layout="total, prev, pager, next, jumper"
          :background="true"
          @current-change="handlePageChange"
        />
      </div>
      
      <el-empty 
        v-if="!imageLoading && images.length === 0" 
        description="暂无检测图片"
        class="empty-image"
      />
    </el-card>

    <!-- 24小时电击趋势图保持不变 -->
    <el-card class="hour-chart-card">
      <template #header>
        <div class="card-header">
          <span>24小时电击趋势</span>
          <el-tag type="danger">电击数据</el-tag>
        </div>
      </template>
      <div id="hourChart" class="chart-container-large"></div>
    </el-card>

    <!-- 捕捉数量趋势分析保持不变 -->
    <el-card class="quantity-chart-card">
      <template #header>
        <div class="card-header">
          <span>捕捉数量趋势分析</span>
          <el-tag type="warning">天数据</el-tag>
        </div>
      </template>
      <div id="quantityChart" class="chart-container"></div>
    </el-card>

    <!-- 每小时捕捉详情表格保持不变 -->
    <el-card class="hour-data-card">
      <template #header>
        <div class="card-header">
          <span>每小时捕捉详情</span>
          <div class="header-right">
            <el-date-picker
              v-model="selectedDate"
              type="date"
              placeholder="选择日期"
              format="YYYY-MM-DD"
              value-format="YYYY-MM-DD"
              @change="loadHourData"
              style="margin-right: 10px"
            />
            <el-button type="primary" size="small" @click="loadHourData" :loading="hourLoading">
              <el-icon><Refresh /></el-icon> 刷新
            </el-button>
          </div>
        </div>
      </template>
      
      <div v-loading="hourLoading">
        <div class="hour-stats" v-if="hourData.length > 0">
          <div class="stat-item">
            <div class="stat-label">总电击次数</div>
            <div class="stat-value shock">{{ totalShockCount }}次</div>
          </div>
          <div class="stat-item">
            <div class="stat-label">平均温度</div>
            <div class="stat-value temp">{{ avgTemperature }}°C</div>
          </div>
          <div class="stat-item">
            <div class="stat-label">平均湿度</div>
            <div class="stat-value hum">{{ avgHumidity }}%</div>
          </div>
          <div class="stat-item">
            <div class="stat-label">数据点数</div>
            <div class="stat-value">{{ hourData.length }}个</div>
          </div>
        </div>

        <el-table 
          :data="hourData" 
          border 
          stripe 
          style="width: 100%; margin-top: 15px"
          max-height="500"
        >
          <el-table-column prop="time" label="时间" width="180">
            <template #default="{ row }">
              {{ formatHourTime(row.time) }}
            </template>
          </el-table-column>
          <el-table-column prop="temperature" label="温度(°C)" width="120">
            <template #default="{ row }">
              <el-tag :type="getTempTagType(row.temperature)" size="small">
                {{ row.temperature.toFixed(1) }}°C
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="humidity" label="湿度(%)" width="120">
            <template #default="{ row }">
              <el-tag :type="getHumTagType(row.humidity)" size="small">
                {{ row.humidity.toFixed(1) }}%
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="quantity" label="电击次数" min-width="150">
            <template #default="{ row }">
              <div class="shock-count">
                <el-icon class="shock-icon"><Lightning /></el-icon>
                <span class="count-text">{{ row.quantity }}次</span>
              </div>
            </template>
          </el-table-column>
        </el-table>

        <el-empty 
          v-if="!hourLoading && hourData.length === 0" 
          description="暂无该日期的小时数据"
          class="empty-hour"
        />
      </div>
    </el-card>

    <!-- 图片预览弹窗保持不变 -->
    <el-dialog 
      v-model="previewVisible" 
      :title="`图片预览 - ${previewImage?.imageid}`"
      width="90%"
      top="5vh"
      destroy-on-close
      class="preview-dialog"
    >
      <div class="preview-toolbar">
        <div class="toolbar-info">
          <el-tag type="info" size="large">框数: {{ previewBoxes.length }}</el-tag>
          <el-tag type="warning" size="large">
            数量: {{ previewImage?.quantity || 0 }}只
          </el-tag>
          <span class="image-id">
            ID: {{ previewImage?.imageid?.substring(0, 8) }}...
          </span>
          <span class="capture-time">
            {{ formatTime(previewImage?.time) }}
          </span>
        </div>
      </div>
      
      <div class="debug-info" v-if="previewImage?.box_coords">
        <el-alert 
          :title="`原始坐标数据: ${previewImage.box_coords}`" 
          type="info" 
          :closable="false"
        />
      </div>
      
      <div class="preview-container" ref="previewContainerRef">
        <v-stage 
          :config="stageConfig" 
          ref="stageRef"
          class="konva-stage"
        >
          <v-layer>
            <v-image 
              :config="imageConfig"
              @load="onKonvaImageLoad"
            />
            <template v-for="(box, index) in previewBoxes" :key="'box-group-' + index">
              <v-rect 
                :config="getBoxConfig(box, index)"
              />
              <v-label :config="getLabelGroupConfig(box, index)">
                <v-tag :config="getTagConfig()" />
                <v-text :config="getTextConfig(box, index)" />
              </v-label>
            </template>
          </v-layer>
        </v-stage>
      </div>
    </el-dialog>

    <!-- 图片数据表格弹窗保持不变 -->
    <el-dialog 
      v-model="tableDialogVisible" 
      title="检测图片数据管理（全部）"
      width="90%"
      top="5vh"
      destroy-on-close
    >
      <ImageDataTable 
        :device-id="deviceId" 
        :device-code="deviceInfo.code"
        @download-complete="handleDownloadComplete"
      />
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed, nextTick, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'
import { 
  Stage as VStage, 
  Layer as VLayer, 
  Image as VImage, 
  Rect as VRect, 
  Label as VLabel, 
  Tag as VTag, 
  Text as VText 
} from 'vue-konva'
import { generalDeviceAPI } from '@/api/generalDevice'
import ImageDataTable from '@/components/HomeComponents/ImageDataTable.vue'
import { 
  ArrowLeft, 
  TrendCharts, 
  Refresh, 
  Grid, 
  Check, 
  Clock, 
  Crop,
  Lightning
} from '@element-plus/icons-vue'

interface Box {
  x1: number
  y1: number
  x2: number
  y2: number
  label: string
}

const route = useRoute()
const router = useRouter()
const deviceId = route.params.id as string

const deviceInfo = ref({
  code: '',
  name: '',
})

const loading = ref(false)
const imageLoading = ref(false)
const historyData = ref<any[]>([])
const todayData = ref<any[]>([])
const images = ref<any[]>([])
const latestData = ref<any | null>(null)
const tableDialogVisible = ref(false)

const hourData = ref<any[]>([])
const hourLoading = ref(false)
const selectedDate = ref<string>('')

const previewVisible = ref(false)
const previewImage = ref<any>(null)
const previewBoxes = ref<Box[]>([])

const previewContainerRef = ref<HTMLElement>()
const stageRef = ref<any>(null)
const konvaImage = ref<any>(null)
const konvaImageSize = ref({ width: 0, height: 0 })

// 分页相关
const currentPage = ref(1)
const pageSize = ref(8) // 每页8张图片

// 计算当前页显示的图片
const paginatedImages = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return images.value.slice(start, end)
})

let quantityChart: any = null
let hourChart: any = null

const todayMaxTemp = computed(() => {
  if (todayData.value.length === 0) return '--'
  return Math.max(...todayData.value.map(d => d.maxt)).toFixed(1)
})

const todayAvgHum = computed(() => {
  if (todayData.value.length === 0) return '--'
  const sum = todayData.value.reduce((acc, d) => acc + d.avgh, 0)
  return (sum / todayData.value.length).toFixed(1)
})

const totalQuantity = computed(() => {
  return images.value.reduce((sum, img) => sum + (img.quantity || 0), 0)
})

const totalShockCount = computed(() => {
  return hourData.value.reduce((sum, item) => sum + (item.quantity || 0), 0)
})

const avgTemperature = computed(() => {
  if (hourData.value.length === 0) return 0
  const sum = hourData.value.reduce((acc, item) => acc + item.temperature, 0)
  return (sum / hourData.value.length).toFixed(1)
})

const avgHumidity = computed(() => {
  if (hourData.value.length === 0) return 0
  const sum = hourData.value.reduce((acc, item) => acc + item.humidity, 0)
  return (sum / hourData.value.length).toFixed(1)
})

const stageConfig = computed(() => {
  const container = previewContainerRef.value
  const width = container?.clientWidth || 800
  const height = container?.clientHeight || 600
  
  return {
    width,
    height,
    draggable: false,
  }
})

const imageConfig = computed(() => {
  return {
    image: konvaImage.value,
    width: stageConfig.value.width,
    height: stageConfig.value.height,
  }
})

const formatTime = (timeStr: string) => {
  if (!timeStr) return '--'
  const date = new Date(timeStr)
  return date.toLocaleString('zh-CN', {
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const formatHourTime = (timeStr: string) => {
  if (!timeStr) return '--'
  const date = new Date(timeStr)
  return date.toLocaleString('zh-CN', {
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const getTempTagType = (temp: number) => {
  if (temp >= 30) return 'danger'
  if (temp >= 20) return 'warning'
  if (temp >= 10) return 'success'
  return 'info'
}

const getHumTagType = (hum: number) => {
  if (hum >= 80) return 'danger'
  if (hum >= 60) return 'warning'
  if (hum >= 40) return 'success'
  return 'info'
}

const parseBoxes = (boxCoords: string | any[]): Box[] => {
  if (!boxCoords) return []
  
  let parsedArray: any[] = []
  
  if (typeof boxCoords === 'string' && boxCoords.trim()) {
    try {
      parsedArray = JSON.parse(boxCoords.trim())
    } catch (e) {
      return []
    }
  } else if (Array.isArray(boxCoords)) {
    parsedArray = boxCoords
  } else {
    return []
  }
  
  if (!Array.isArray(parsedArray)) return []
  
  return parsedArray
    .filter((item) => Array.isArray(item) && item.length >= 5)
    .map((item) => ({
      x1: Math.min(parseFloat(item[0]), parseFloat(item[2])),
      y1: Math.min(parseFloat(item[1]), parseFloat(item[3])),
      x2: Math.max(parseFloat(item[0]), parseFloat(item[2])),
      y2: Math.max(parseFloat(item[1]), parseFloat(item[3])),
      label: String(item[4] || 'unknown')
    }))
    .filter(box => !isNaN(box.x1) && !isNaN(box.y1) && !isNaN(box.x2) && !isNaN(box.y2))
}

const getImagePath = (imgPath: string) => {
  if (!imgPath) return ''
  if (imgPath.startsWith('http')) return imgPath
  if (imgPath.startsWith('/data/images')) return `/yuanbaApi${imgPath}`
  return `/yuanbaApi/data/images${imgPath.startsWith('/') ? '' : '/'}${imgPath}`
}

const getBoxConfig = (box: Box, index: number) => {
  const width = konvaImageSize.value.width || stageConfig.value.width
  const height = konvaImageSize.value.height || stageConfig.value.height
  
  return {
    x: box.x1 * width,
    y: box.y1 * height,
    width: (box.x2 - box.x1) * width,
    height: (box.y2 - box.y1) * height,
    stroke: '#ff0000',
    strokeWidth: 3,
    fill: 'rgba(255, 0, 0, 0.1)',
    listening: false,
  }
}

const getLabelGroupConfig = (box: Box, index: number) => {
  const width = konvaImageSize.value.width || stageConfig.value.width
  
  return {
    x: box.x1 * width,
    y: box.y1 * height - 28,
    listening: false,
  }
}

const getTagConfig = () => ({
  fill: 'rgba(255, 0, 0, 0.8)',
  pointerDirection: 'down',
  pointerWidth: 6,
  pointerHeight: 6,
  lineJoin: 'round',
  cornerRadius: 4,
})

const getTextConfig = (box: Box, index: number) => ({
  text: `[${index + 1}]${box.label}`,
  fontSize: 14,
  fontFamily: 'Arial, "Microsoft YaHei"',
  fill: 'white',
  padding: 6,
  fontStyle: 'bold',
})

const onKonvaImageLoad = () => {
  const image = konvaImage.value
  if (image) {
    konvaImageSize.value = { width: image.width, height: image.height }
  }
  stageRef.value?.getNode()?.batchDraw()
}

const openPreview = async (img: any) => {
  previewImage.value = img
  previewBoxes.value = parseBoxes(img.box_coords || '')
  previewVisible.value = true
  
  const image = new Image()
  image.src = getImagePath(img.imgpath)
  image.onload = () => {
    konvaImage.value = image
    nextTick(() => {
      stageRef.value?.getNode()?.batchDraw()
    })
  }
}

const goToWeatherDetail = () => {
  router.push({
    path: `/home/Fe/${deviceId}/weather`,
    query: {
      deviceName: deviceInfo.value.name,
      deviceCode: deviceInfo.value.code
    }
  })
}

const handleDownloadComplete = (count: number) => {
  ElMessage.success(`成功下载 ${count} 张原图`)
  tableDialogVisible.value = false
}

const openImageTable = () => {
  tableDialogVisible.value = true
}

// 分页切换
const handlePageChange = (page: number) => {
  currentPage.value = page
  const imageCard = document.querySelector('.images-card')
  if (imageCard) {
    imageCard.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }
}

const initQuantityChart = () => {
  if (images.value.length === 0) return

  const chartDom = document.getElementById('quantityChart')
  if (!chartDom) return
  quantityChart = echarts.init(chartDom)
  
  const sortedImages = [...images.value].sort((a, b) => 
    new Date(a.time).getTime() - new Date(b.time).getTime()
  )
  
  const dates = sortedImages.map(img => 
    new Date(img.time).toLocaleDateString('zh-CN', { 
      month: '2-digit', 
      day: '2-digit' 
    })
  )
  const quantities = sortedImages.map(img => img.quantity)

  const dataCount = dates.length
  const shouldRotate = dataCount > 7

  const option = {
    title: { 
      text: '捕捉数量趋势', 
      left: 'center', 
      textStyle: { fontSize: 16, fontWeight: 'bold' } 
    },
    tooltip: { 
      trigger: 'axis', 
      formatter: '{b}<br/>捕捉数量: {c}只',
      axisPointer: { type: 'line' }
    },
    dataZoom: dataCount > 10 ? [
      {
        type: 'inside',
        start: Math.max(0, 100 - (10 / dataCount * 100)),
        end: 100
      },
      {
        start: Math.max(0, 100 - (10 / dataCount * 100)),
        end: 100,
        height: 20,
        bottom: 0
      }
    ] : undefined,
    grid: { 
      left: '3%', 
      right: '4%', 
      bottom: shouldRotate ? '15%' : '10%', 
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: dates,
      boundaryGap: true,
      axisLabel: { 
        interval: 'auto',
        rotate: shouldRotate ? 45 : 0,
        color: '#606266'
      },
      axisTick: { alignWithLabel: true }
    },
    yAxis: { 
      type: 'value', 
      name: '捕捉数量(只)',
      axisLabel: { formatter: '{value}只' }
    },
    series: [{
      name: '捕捉数量',
      type: 'line',
      data: quantities,
      smooth: true,
      symbol: 'circle',
      symbolSize: 8,
      lineStyle: { color: '#ff6b6b', width: 3 },
      itemStyle: { color: '#ff6b6b', borderWidth: 2, borderColor: '#fff' },
      areaStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: 'rgba(255, 107, 107, 0.4)' },
          { offset: 1, color: 'rgba(255, 107, 107, 0.05)' }
        ])
      },
      label: {
        show: dataCount <= 15,
        position: 'top',
        formatter: '{c}',
        fontSize: 11,
        color: '#ff6b6b'
      }
    }]
  }
  
  quantityChart.setOption(option)
}

const initHourChart = () => {
  if (hourData.value.length === 0) return

  const chartDom = document.getElementById('hourChart')
  if (!chartDom) return
  
  if (hourChart) {
    hourChart.dispose()
  }
  
  hourChart = echarts.init(chartDom)

  const times = hourData.value.map(item => {
    const date = new Date(item.time)
    return `${date.getHours().toString().padStart(2, '0')}:00`
  })
  const shocks = hourData.value.map(item => item.quantity)

  const dataCount = times.length
  const shouldRotate = dataCount > 8

  const option = {
    title: {
      text: `${selectedDate.value} 24小时电击趋势`,
      left: 'center',
      textStyle: { fontSize: 16, fontWeight: 'bold' }
    },
    tooltip: {
      trigger: 'axis',
      formatter: '{b}<br/>电击次数: {c}次'
    },
    grid: { 
      left: '3%', 
      right: '4%', 
      bottom: shouldRotate ? '15%' : '10%', 
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: times,
      boundaryGap: true,
      axisLabel: { 
        interval: dataCount > 12 ? 1 : 'auto',
        rotate: shouldRotate ? 45 : 0,
        color: '#606266'
      },
      axisTick: { alignWithLabel: true }
    },
    yAxis: { 
      type: 'value', 
      name: '电击次数(次)',
      axisLabel: { formatter: '{value}次' },
      splitLine: { show: true, lineStyle: { type: 'dashed' } }
    },
    series: [{
      name: '电击次数',
      type: 'line',
      data: shocks,
      smooth: true,
      symbol: 'circle',
      symbolSize: 8,
      lineStyle: { 
        color: '#ff4757',
        width: 3 
      },
      itemStyle: { 
        color: '#ff4757', 
        borderWidth: 2, 
        borderColor: '#fff' 
      },
      areaStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: 'rgba(255, 71, 87, 0.4)' },
          { offset: 1, color: 'rgba(255, 71, 87, 0.05)' }
        ])
      },
      label: {
        show: dataCount <= 12,
        position: 'top',
        formatter: '{c}',
        fontSize: 11,
        color: '#ff4757'
      }
    }]
  }

  hourChart.setOption(option)
}

const loadDeviceInfo = async () => {
  try {
    const response = await generalDeviceAPI.getFeDataByList([deviceId])
    if (response.code === 0 && response.data && response.data.length > 0) {
      const data = response.data[0]
      deviceInfo.value = {
        code: data.code,
        name: data.name,
      }
    } else {
      ElMessage.warning('未找到设备信息')
    }
  } catch (error: any) {
    ElMessage.error('加载设备信息失败: ' + (error.message || '未知错误'))
  }
}

const loadImages = async () => {
  imageLoading.value = true
  try {
    const response = await generalDeviceAPI.getFeImages({
      xx_id: deviceId,
      page_size: 100,
      page_no: 1
    })
    
    if (response.code === 0) {
      images.value = response.data || []
      currentPage.value = 1 // 重置到第一页
    } else {
      images.value = []
    }
  } catch (error: any) {
    ElMessage.error('加载图片失败: ' + (error.message || '未知错误'))
  } finally {
    imageLoading.value = false
    nextTick(() => initQuantityChart())
  }
}

const loadHourData = async () => {
  if (!selectedDate.value) {
    const today = new Date()
    selectedDate.value = today.toISOString().split('T')[0]
  }

  hourLoading.value = true
  try {
    const startTime = `${selectedDate.value}T00:00:00`
    const endTime = `${selectedDate.value}T23:59:59`

    const response = await generalDeviceAPI.getFeHourData({
      xx_id: deviceId,
      start_time: startTime,
      end_time: endTime
    })

    if (response.code === 0) {
      hourData.value = (response.data || []).sort((a: any, b: any) => 
        new Date(a.time).getTime() - new Date(b.time).getTime()
      )
      
      if (hourData.value.length === 0) {
        ElMessage.info('该日期暂无小时数据')
      } else {
        nextTick(() => initHourChart())
      }
    } else {
      hourData.value = []
      ElMessage.warning('获取小时数据失败')
    }
  } catch (error: any) {
    ElMessage.error('加载小时数据失败: ' + (error.message || '未知错误'))
    hourData.value = []
  } finally {
    hourLoading.value = false
  }
}

const refreshAll = async () => {
  loading.value = true
  await Promise.all([
    loadDeviceInfo(),
    loadImages(),
    loadHourData()
  ])
  loading.value = false
  ElMessage.success('数据刷新完成')
}

const handleResize = () => {
  quantityChart && quantityChart.resize()
  hourChart && hourChart.resize()
  stageRef.value?.getNode()?.batchDraw()
}

onMounted(async () => {
  await loadDeviceInfo()
  await loadImages()
  await loadHourData()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  quantityChart && quantityChart.dispose()
  hourChart && hourChart.dispose()
})
</script>

<style scoped lang="scss">
.fe-device-detail {
  padding: 20px;
  max-width: 1800px;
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
    
    .header-actions {
      display: flex;
      gap: 10px;
    }
  }
  
  .core-info-card {
    margin-bottom: 20px;
    
    :deep(.el-descriptions) {
      margin-bottom: 20px;
    }
    
    .today-stats {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
      gap: 15px;
      padding: 15px;
      background: linear-gradient(135deg, #e3f2fd 0%, #f3e5f5 100%);
      border-radius: 8px;
      
      .stat-item {
        text-align: center;
        background: rgba(255, 255, 255, 0.7);
        padding: 15px;
        border-radius: 8px;
        
        .stat-label {
          font-size: 12px;
          color: #5f6368;
          margin-bottom: 8px;
          font-weight: 500;
        }
        
        .stat-value {
          font-size: 24px;
          font-weight: bold;
          
          &.temp { color: #ff6b6b; }
          &.hum { color: #4d96ff; }
          &.quantity { color: #f5222d; }
          &.image { color: #52c41a; }
        }
      }
    }
  }
  
  .images-card {
    margin-bottom: 20px;
    
    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      
      .title {
        font-size: 18px;
        font-weight: 600;
        color: #2d3748;
      }
      
      .header-extra {
        display: flex;
        align-items: center;
        gap: 15px;
      }
    }
    
    // 修改图片网格为固定8张布局：4列 x 2行
    .image-grid {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      grid-template-rows: repeat(2, 1fr);
      gap: 20px;
      min-height: 520px;
      
      .image-item {
        background: #fff;
        border-radius: 12px;
        overflow: hidden;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
        transition: all 0.3s ease;
        cursor: pointer;
        aspect-ratio: 4/3;
        
        &:hover {
          transform: translateY(-6px);
          box-shadow: 0 8px 20px rgba(0, 0, 0, 0.15);
        }
        
        .image-wrapper {
          position: relative;
          width: 100%;
          height: 70%;
          overflow: hidden;
          
          .detection-image {
            width: 100%;
            height: 100%;
            object-fit: cover;
            transition: transform 0.5s ease;
          }
          
          .quantity-badge {
            position: absolute;
            top: 12px;
            right: 12px;
            z-index: 10;
            :deep(.el-tag) {
              font-size: 14px;
              font-weight: bold;
              padding: 8px 12px;
              border-radius: 20px;
            }
          }
          
          .annotation-status {
            position: absolute;
            top: 12px;
            left: 12px;
            z-index: 10;
          }
        }
        
        .image-info {
          padding: 12px;
          height: 30%;
          display: flex;
          flex-direction: column;
          justify-content: center;
          
          .info-row {
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 13px;
            margin-bottom: 4px;
            
            &:last-child {
              margin-bottom: 0;
            }
            
            .el-icon {
              color: #4d96ff;
            }
            
            .value {
              color: #2d3748;
              font-weight: 500;
            }
          }
        }
      }
    }
    
    // 分页容器样式
    .pagination-container {
      display: flex;
      justify-content: center;
      margin-top: 20px;
      padding-top: 20px;
      border-top: 1px solid #e4e7ed;
    }
    
    .empty-image {
      padding: 60px 0;
    }
  }
  
  .hour-chart-card {
    margin-bottom: 20px;
    
    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
    
    .chart-container-large {
      width: 100%;
      height: 400px;
    }
  }
  
  .quantity-chart-card {
    margin-bottom: 20px;
    
    .chart-container {
      width: 100%;
      height: 400px;
    }
  }
  
  .hour-data-card {
    margin-bottom: 20px;
    
    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      
      .header-right {
        display: flex;
        align-items: center;
      }
    }
    
    .hour-stats {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
      gap: 15px;
      margin-bottom: 15px;
      
      .stat-item {
        text-align: center;
        background: linear-gradient(135deg, #f5f7fa 0%, #e4e7ed 100%);
        padding: 15px;
        border-radius: 8px;
        
        .stat-label {
          font-size: 12px;
          color: #5f6368;
          margin-bottom: 8px;
          font-weight: 500;
        }
        
        .stat-value {
          font-size: 24px;
          font-weight: bold;
          
          &.shock { color: #ff4757; }
          &.temp { color: #ff6b6b; }
          &.hum { color: #4d96ff; }
        }
      }
    }
    
    .shock-count {
      display: flex;
      align-items: center;
      gap: 8px;
      
      .shock-icon {
        color: #ff4757;
        font-size: 16px;
        animation: pulse 2s infinite;
      }
      
      .count-text {
        font-weight: bold;
        font-size: 16px;
        color: #2d3748;
      }
    }
    
    .empty-hour {
      padding: 40px 0;
    }
  }
}

:global(.preview-dialog) {
  .el-dialog__body {
    padding: 0;
  }
  
  .debug-info {
    padding: 8px 20px;
    background: #fff3e0;
    border-bottom: 1px solid #ff9800;
    
    .el-alert {
      background-color: transparent;
      
      .el-alert__description {
        word-break: break-all;
        font-family: 'Courier New', monospace;
        font-size: 12px;
        color: #e65100;
      }
    }
  }
  
  .preview-toolbar {
    padding: 12px 20px;
    background: #f5f7fa;
    border-bottom: 1px solid #e4e7ed;
    display: flex;
    justify-content: space-between;
    align-items: center;
    
    .toolbar-info {
      display: flex;
      gap: 12px;
      align-items: center;
      
      .el-tag {
        font-weight: 600;
      }
      
      .image-id,
      .capture-time {
        font-size: 13px;
        color: #606266;
        font-weight: 500;
      }
    }
  }
  
  .preview-container {
    position: relative;
    background: #000;
    min-height: 70vh;
    overflow: hidden;
    
    .konva-stage {
      display: block;
    }
  }
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

// 响应式调整
@media (max-width: 1200px) {
  .fe-device-detail {
    .images-card {
      .image-grid {
        grid-template-columns: repeat(2, 1fr);
        grid-template-rows: repeat(4, 1fr);
      }
    }
  }
}

@media (max-width: 768px) {
  .fe-device-detail {
    padding: 10px;
    
    .detail-header {
      flex-wrap: wrap;
      
      h1 {
        font-size: 20px;
      }
    }
    
    .today-stats {
      grid-template-columns: repeat(2, 1fr) !important;
    }
    
    .images-card {
      .image-grid {
        grid-template-columns: 1fr;
        grid-template-rows: auto;
        min-height: auto;
      }
    }
    
    .hour-data-card,
    .hour-chart-card {
      .card-header {
        flex-direction: column;
        gap: 10px;
        align-items: flex-start;
      }
      
      .hour-stats {
        grid-template-columns: repeat(2, 1fr);
      }
      
      .chart-container-large,
      .chart-container {
        height: 350px;
      }
    }
  }
}
</style>