<template>
  <div class="tn-device-detail">
    <!-- 头部保持不变 -->
    <header class="detail-header">
      <el-button @click="$router.back()" type="primary" link>
        <el-icon><ArrowLeft /></el-icon> 返回设备列表
      </el-button>
      <h1>天牛设备监测中心: {{ device?.name || deviceId || '未知设备' }}</h1>
      <div class="header-actions">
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
        <el-descriptions-item label="设备编码">{{ device?.code || '--' }}</el-descriptions-item>
        <el-descriptions-item label="设备名称">{{ device?.name || '--' }}</el-descriptions-item>
        <el-descriptions-item label="最新检测">
          <el-tag v-if="latestData" type="success">
            {{ formatTime(latestData.time) }}
          </el-tag>
          <el-tag v-else type="info">暂无数据</el-tag>
        </el-descriptions-item>
      </el-descriptions>
      
      <div class="capture-stats">
        <div class="stat-item highlight">
          <div class="stat-label">总捕捉数</div>
          <div class="stat-value quantity">{{ totalQuantity }}只</div>
        </div>
        <div class="stat-item">
          <div class="stat-label">检测图片</div>
          <div class="stat-value image">{{ images.length }}张</div>
        </div>
        <div class="stat-item" v-if="labelSummary.total !== undefined">
          <div class="stat-label">最近7天捕捉</div>
          <div class="stat-value recent">{{ labelSummary.total }}只</div>
        </div>
        <div class="stat-item" v-if="availableLabels.length > 0">
          <div class="stat-label">识别虫类种类</div>
          <div class="stat-value types">{{ availableLabels.length }}种</div>
        </div>
      </div>
    </el-card>

    <!-- 标签汇总卡片保持不变 -->
    <el-row :gutter="20" style="margin-top: 20px;" v-if="labelSummary.details && Object.keys(labelSummary.details).length > 0">
      <el-col :xs="24" :sm="12" :md="8" :lg="6" v-for="(count, label) in labelSummary.details" :key="label">
        <el-card class="label-summary-card" :class="getLabelClass(label)">
          <div class="label-icon">
            <el-icon><Check /></el-icon>
          </div>
          <div class="label-info">
            <div class="label-name">{{ formatLabelName(label) }}</div>
            <div class="label-count">{{ count }}只</div>
            <div class="label-desc">最近7天统计</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 检测图片库 - 修改为分页显示 -->
    <el-card class="images-card" style="margin-top: 20px;">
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
          :key="img.id" 
          class="image-item"
          @click="openPreview(img)"
        >
          <div class="image-wrapper">
            <el-image 
              :src="getImagePath(img.imgpath || img.image_url)"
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
              <span class="value">{{ formatTime(img.time || img.capture_time) }}</span>
            </div>
            <div class="info-row">
              <el-icon><Crop /></el-icon>
              <span class="value">框数: {{ parseBoxes(img.box_coords || '', 0, 0).length }}</span>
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

    <!-- 历史捕捉记录图表区保持不变 -->
    <el-card class="chart-card" style="margin-top: 20px;">
      <template #header>
        <div class="card-header">
          <h2>历史捕捉记录</h2>
          <div class="time-filter">
            <el-radio-group v-model="timeRange" size="small" @change="handleTimeRangeChange">
              <el-radio-button label="7">最近7天</el-radio-button>
              <el-radio-button label="14">最近14天</el-radio-button>
              <el-radio-button label="30">最近30天</el-radio-button>
            </el-radio-group>
            <el-date-picker
              v-model="customDateRange"
              type="daterange"
              range-separator="至"
              start-placeholder="开始日期"
              end-placeholder="结束日期"
              size="small"
              style="margin-left: 10px;"
              @change="handleCustomDateChange"
              value-format="YYYY-MM-DD"
            />
          </div>
        </div>
      </template>
      
      <el-empty 
        v-if="labelStats.length === 0 && !tableLoading" 
        description="暂无捕捉记录数据"
        style="margin: 40px 0;"
      />
      
      <div v-else>
        <div ref="trendChartRef" style="height: 400px; margin-bottom: 20px;"></div>
        
        <el-divider>详细分布</el-divider>
        
        <el-row :gutter="20">
          <el-col :xs="24" :md="12">
            <div ref="pieChartRef" style="height: 350px;"></div>
          </el-col>
          <el-col :xs="24" :md="12">
            <div class="label-table-wrapper">
              <h3>每日捕捉明细</h3>
              <el-table 
                :data="labelTableData" 
                style="width: 100%" 
                max-height="300" 
                border
                v-loading="tableLoading"
              >
                <el-table-column prop="date" label="日期" width="120" sortable />
                <el-table-column prop="label" label="虫类" width="120">
                  <template #default="{ row }">
                    <el-tag :type="getLabelTagType(row.label)" size="small">
                      {{ formatLabelName(row.label) }}
                    </el-tag>
                  </template>
                </el-table-column>
                <el-table-column prop="count" label="数量" width="100" sortable />
                <el-table-column label="占比" width="120">
                  <template #default="{ row }">
                    <el-progress 
                      :percentage="calculatePercentage(row.count, row.total)" 
                      :color="getProgressColor(row.label)"
                      :stroke-width="8"
                    />
                  </template>
                </el-table-column>
              </el-table>
            </div>
          </el-col>
        </el-row>
      </div>
    </el-card>

    <!-- 图片预览弹窗保持不变 -->
    <el-dialog 
      v-model="previewVisible" 
      :title="`图片预览 - ${previewImage?.imageid || previewImage?.id}`"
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
            ID: {{ (previewImage?.imageid || previewImage?.id || '').substring(0, 8) }}...
          </span>
          <span class="capture-time">
            {{ formatTime(previewImage?.time || previewImage?.capture_time) }}
          </span>
        </div>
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
        :device-code="device?.code || ''"
        device-type="tn"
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
  Refresh, 
  Grid, 
  Check, 
  Clock, 
  Crop
} from '@element-plus/icons-vue'
import type { TnDataItem, TnImageItem, LabelStatsItem, LabelSummaryResponse } from '@/api/types'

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

const device = ref<{
  id: string;
  code: string;
  name: string;
} | null>(null)

const loading = ref(false)
const imageLoading = ref(false)
const tableLoading = ref(false)
const images = ref<TnImageItem[]>([])
const latestData = ref<TnDataItem | null>(null)
const tableDialogVisible = ref(false)

// 分页相关
const currentPage = ref(1)
const pageSize = ref(8) // 每页8张图片

const labelStats = ref<LabelStatsItem[]>([])
const labelSummary = ref<Partial<LabelSummaryResponse>>({})
const availableLabels = ref<string[]>([])
const timeRange = ref('7')
const customDateRange = ref<string[]>([])

const previewVisible = ref(false)
const previewImage = ref<any>(null)
const previewBoxes = ref<Box[]>([])

const previewContainerRef = ref<HTMLElement>()
const stageRef = ref<any>(null)
const konvaImage = ref<any>(null)
const konvaImageSize = ref({ width: 0, height: 0 })

const trendChartRef = ref<HTMLDivElement>()
const pieChartRef = ref<HTMLDivElement>()
let trendChartInstance: any = null
let pieChartInstance: any = null

// 计算当前页显示的图片
const paginatedImages = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return images.value.slice(start, end)
})

const totalQuantity = computed(() => {
  return images.value.reduce((sum, img) => sum + (img.quantity || 0), 0)
})

const labelTableData = computed(() => {
  const data: Array<{
    date: string;
    label: string;
    count: number;
    total: number;
  }> = []
  
  if (labelStats.value.length === 0) {
    return data
  }
  
  const dateMap = new Map<string, { total: number; labels: Map<string, number> }>()
  
  labelStats.value.forEach((item) => {
    if (!item.date || !item.class_name) return
    
    if (!dateMap.has(item.date)) {
      dateMap.set(item.date, { total: 0, labels: new Map() })
    }
    const dateInfo = dateMap.get(item.date)!
    dateInfo.total += item.total || 0
    dateInfo.labels.set(item.class_name, (dateInfo.labels.get(item.class_name) || 0) + (item.total || 0))
  })
  
  dateMap.forEach((info, date) => {
    info.labels.forEach((count, label) => {
      data.push({
        date,
        label,
        count,
        total: info.total
      })
    })
  })
  
  return data.sort((a, b) => new Date(b.date).getTime() - new Date(a.date).getTime())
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

const formatLabelName = (label: string) => {
  const nameMap: Record<string, string> = {
    'beetle': '天牛',
    'moth': '飞蛾',
    'larva': '幼虫',
    'adult': '成虫',
    'pupa': '蛹',
    'egg': '卵',
    'unknown': '未知',
    'other': '其他',
    '松墨天牛': '松墨天牛'
  }
  return nameMap[label] || label
}

const getLabelClass = (label: string) => {
  const classMap: Record<string, string> = {
    'beetle': 'label-beetle',
    'moth': 'label-moth',
    'larva': 'label-larva',
    'adult': 'label-adult',
    'unknown': 'label-unknown',
    '松墨天牛': 'label-beetle'
  }
  return classMap[label] || 'label-default'
}

const getLabelTagType = (label: string): any => {
  const typeMap: Record<string, any> = {
    'beetle': 'danger',
    'moth': 'warning',
    'larva': 'success',
    'adult': 'primary',
    'unknown': 'info',
    '松墨天牛': 'danger'
  }
  return typeMap[label] || 'info'
}

const getProgressColor = (label: string) => {
  const colorMap: Record<string, string> = {
    'beetle': '#f56c6c',
    'moth': '#e6a23c',
    'larva': '#67c23a',
    'adult': '#409eff',
    'unknown': '#909399',
    '松墨天牛': '#f56c6c'
  }
  return colorMap[label] || '#409eff'
}

const calculatePercentage = (count: number, total: number) => {
  if (total === 0) return 0
  return Math.round((count / total) * 100)
}

const parseBoxes = (boxCoords: string | any[]): Box[] => {
  let parsedArray: any[] = []
  
  if (typeof boxCoords === 'string' && boxCoords.trim()) {
    const trimmed = boxCoords.trim()
    if (!trimmed.startsWith('[')) return []
    try {
      parsedArray = JSON.parse(trimmed)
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
    .map((item) => {
      const x1 = parseFloat(item[0])
      const y1 = parseFloat(item[1])
      const x2 = parseFloat(item[2])
      const y2 = parseFloat(item[3])
      const label = String(item[4] || 'unknown')
      
      if ([x1, y1, x2, y2].some(v => isNaN(v) || v < 0)) return null
      
      return {
        x1: Math.min(x1, x2),
        y1: Math.min(y1, y2),
        x2: Math.max(x1, x2),
        y2: Math.max(y1, y2),
        label: label
      }
    })
    .filter(Boolean) as Box[]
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
  
  const x = box.x1 * width
  const y = box.y1 * height
  const w = (box.x2 - box.x1) * width
  const h = (box.y2 - box.y1) * height
  
  return {
    x,
    y,
    width: w,
    height: h,
    stroke: '#ff0000',
    strokeWidth: 3,
    fill: 'rgba(255, 0, 0, 0.1)',
    listening: false,
  }
}

const getLabelGroupConfig = (box: Box, index: number) => {
  const width = konvaImageSize.value.width || stageConfig.value.width
  const height = konvaImageSize.value.height || stageConfig.value.height
  
  const x = box.x1 * width
  const y = box.y1 * height
  
  return {
    x,
    y: y - 28,
    listening: false,
  }
}

const getTagConfig = () => {
  return {
    fill: 'rgba(255, 0, 0, 0.8)',
    pointerDirection: 'down',
    pointerWidth: 6,
    pointerHeight: 6,
    lineJoin: 'round',
    cornerRadius: 4,
  }
}

const getTextConfig = (box: Box, index: number) => {
  return {
    text: `[${index + 1}]${box.label}`,
    fontSize: 14,
    fontFamily: 'Arial, "Microsoft YaHei"',
    fill: 'white',
    padding: 6,
    fontStyle: 'bold',
  }
}

const onKonvaImageLoad = () => {
  const image = konvaImage.value
  if (image) {
    konvaImageSize.value = { width: image.width, height: image.height }
  }
  stageRef.value?.getNode()?.batchDraw()
}

const openPreview = async (img: any) => {
  previewImage.value = img
  previewBoxes.value = parseBoxes(img.box_coords || '', 0, 0)
  previewVisible.value = true
  
  const image = new Image()
  image.src = getImagePath(img.imgpath || img.image_url)
  image.onload = () => {
    konvaImage.value = image
    nextTick(() => {
      stageRef.value?.getNode()?.batchDraw()
    })
  }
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
  // 滚动到图片区域顶部
  const imageCard = document.querySelector('.images-card')
  if (imageCard) {
    imageCard.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }
}

const getDateRange = (days: number) => {
  const end = new Date()
  const start = new Date()
  start.setDate(start.getDate() - days + 1)
  return {
    start: start.toISOString().split('T')[0] + 'T00:00:00',
    end: end.toISOString().split('T')[0] + 'T23:59:59'
  }
}

const loadLabelStats = async () => {
  tableLoading.value = true
  
  if (!device.value?.code) {
    tableLoading.value = false
    return
  }
  
  try {
    let startTime, endTime
    
    if (customDateRange.value && customDateRange.value.length === 2) {
      startTime = customDateRange.value[0] + 'T00:00:00'
      endTime = customDateRange.value[1] + 'T23:59:59'
    } else {
      const range = getDateRange(parseInt(timeRange.value))
      startTime = range.start
      endTime = range.end
    }
    
    const statsResponse = await generalDeviceAPI.getTnLabelStats({
      device_code: device.value.code,
      start_time: startTime,
      end_time: endTime
    })
    
    if (statsResponse.code === 0) {
      labelStats.value = statsResponse.data || []
      if (labelStats.value.length > 0) {
        initTrendChart()
        initPieChart()
      }
    } else {
      ElMessage.error('获取标签统计失败: ' + statsResponse.msg)
    }
    
    const summaryResponse = await generalDeviceAPI.getTnLabelSummary({
      device_code: device.value.code,
      days: 7
    })
    
    if (summaryResponse.code === 0) {
      labelSummary.value = summaryResponse.data || {}
    }
    
    const labelsResponse = await generalDeviceAPI.getDeviceLabels(device.value.code)
    if (labelsResponse.code === 0) {
      availableLabels.value = labelsResponse.data?.labels || []
    }
    
  } catch (error: any) {
    ElMessage.error('加载标签统计失败: ' + (error.message || '未知错误'))
  } finally {
    tableLoading.value = false
  }
}

const initTrendChart = () => {
  if (!trendChartRef.value) return
  
  if (trendChartInstance) {
    trendChartInstance.dispose()
  }
  
  trendChartInstance = echarts.init(trendChartRef.value)
  
  const labels = [...new Set(labelStats.value.map(item => item.class_name))]
  const dates = [...new Set(labelStats.value.map(item => item.date))].sort()
  
  const series = labels.map(label => {
    return {
      name: formatLabelName(label),
      type: 'line',
      smooth: true,
      symbol: 'circle',
      symbolSize: 8,
      data: dates.map(date => {
        const item = labelStats.value.find(d => d.date === date && d.class_name === label)
        return item ? item.total : 0
      }),
      emphasis: {
        focus: 'series'
      },
      lineStyle: {
        width: 3
      }
    }
  })
  
  const option = {
    title: {
      text: '各类虫子捕捉趋势',
      left: 'center',
      textStyle: { fontSize: 16, fontWeight: 'bold' }
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'cross' },
      formatter: function(params: any[]) {
        let result = `<strong>${params[0].axisValue}</strong><br/>`
        params.forEach(param => {
          if (param.value > 0) {
            result += `${param.marker} ${param.seriesName}: ${param.value}只<br/>`
          }
        })
        return result
      }
    },
    legend: {
      data: labels.map(formatLabelName),
      bottom: 0
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '10%',
      top: '15%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: dates,
      axisLabel: {
        formatter: (value: string) => {
          return value.substring(5)
        }
      }
    },
    yAxis: {
      type: 'value',
      name: '捕捉数量（只）',
      axisLabel: {
        formatter: '{value}只'
      }
    },
    color: ['#f56c6c', '#e6a23c', '#67c23a', '#409eff', '#909399', '#8e44ad'],
    series
  }
  
  trendChartInstance.setOption(option)
}

const initPieChart = () => {
  if (!pieChartRef.value) return
  
  if (pieChartInstance) {
    pieChartInstance.dispose()
  }
  
  pieChartInstance = echarts.init(pieChartRef.value)
  
  const labelTotals: Record<string, number> = {}
  labelStats.value.forEach(item => {
    labelTotals[item.class_name] = (labelTotals[item.class_name] || 0) + item.total
  })
  
  const pieData = Object.entries(labelTotals).map(([name, value]) => ({
    name: formatLabelName(name),
    value,
    originalName: name
  })).filter(item => item.value > 0)
  
  const option = {
    title: {
      text: '虫类分布占比',
      left: 'center',
      textStyle: { fontSize: 16, fontWeight: 'bold' }
    },
    tooltip: {
      trigger: 'item',
      formatter: '{b}: {c}只 ({d}%)'
    },
    legend: {
      orient: 'vertical',
      left: 'left',
      top: 'middle'
    },
    color: ['#f56c6c', '#e6a23c', '#67c23a', '#409eff', '#909399', '#8e44ad'],
    series: [
      {
        name: '虫类分布',
        type: 'pie',
        radius: ['40%', '70%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 10,
          borderColor: '#fff',
          borderWidth: 2
        },
        label: {
          show: true,
          formatter: '{b}\n{c}只'
        },
        emphasis: {
          label: {
            show: true,
            fontSize: 16,
            fontWeight: 'bold'
          }
        },
        data: pieData
      }
    ]
  }
  
  pieChartInstance.setOption(option)
}

const handleTimeRangeChange = () => {
  customDateRange.value = []
  loadLabelStats()
}

const handleCustomDateChange = () => {
  if (customDateRange.value && customDateRange.value.length === 2) {
    timeRange.value = ''
    loadLabelStats()
  }
}

const loadDeviceDetail = async () => {
  loading.value = true
  
  try {
    const deviceInfoResponse = await generalDeviceAPI.getTnDataByList([deviceId])
    
    if (deviceInfoResponse.code === 0 && deviceInfoResponse.data && deviceInfoResponse.data.length > 0) {
      const deviceInfo = deviceInfoResponse.data[0]
      device.value = {
        id: deviceId,
        code: deviceInfo.code || deviceId,
        name: deviceInfo.name || '未命名设备'
      }
    } else {
      if (route.state?.device) {
        device.value = {
          id: deviceId,
          code: route.state.device.device_code || deviceId,
          name: route.state.device.device_name || '未命名设备'
        }
      } else {
        device.value = {
          id: deviceId,
          code: deviceId,
          name: '未知设备'
        }
      }
    }

    await loadImages()
    await loadLabelStats()
    
    const endTime = new Date()
    const startTime = new Date()
    startTime.setDate(startTime.getDate() - 1)
    
    const response = await generalDeviceAPI.getTnDataById({
      xx_id: deviceId,
      start_time: startTime.toISOString(),
      end_time: endTime.toISOString()
    })
    
    if (response.code === 0 && response.data && response.data.length > 0) {
      latestData.value = response.data[response.data.length - 1]
    }
    
  } catch (error: any) {
    ElMessage.error('加载设备详情失败: ' + (error.message || '未知错误'))
  } finally {
    loading.value = false
  }
}

const loadImages = async () => {
  imageLoading.value = true
  
  try {
    const response = await generalDeviceAPI.getTnImages({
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
  }
}

const refreshAll = async () => {
  loading.value = true
  await Promise.all([
    loadDeviceDetail(),
    loadImages()
  ])
  loading.value = false
  ElMessage.success('数据刷新完成')
}

const handleResize = () => {
  trendChartInstance && trendChartInstance.resize()
  pieChartInstance && pieChartInstance.resize()
  stageRef.value?.getNode()?.batchDraw()
}

onMounted(async () => {
  await loadDeviceDetail()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  trendChartInstance && trendChartInstance.dispose()
  pieChartInstance && pieChartInstance.dispose()
})
</script>

<style scoped lang="scss">
.tn-device-detail {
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
    
    .capture-stats {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
      gap: 15px;
      padding: 15px;
      background: linear-gradient(135deg, #e8f5e9 0%, #fff3e0 100%);
      border-radius: 8px;
      
      .stat-item {
        text-align: center;
        background: rgba(255, 255, 255, 0.7);
        padding: 15px;
        border-radius: 8px;
        transition: all 0.3s ease;
        
        &:hover {
          transform: translateY(-2px);
          box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        }
        
        &.highlight {
          background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
          color: white;
          
          .stat-label {
            color: rgba(255,255,255,0.9);
          }
          
          .stat-value {
            color: white;
          }
        }
        
        .stat-label {
          font-size: 12px;
          color: #5f6368;
          margin-bottom: 8px;
          font-weight: 500;
        }
        
        .stat-value {
          font-size: 24px;
          font-weight: bold;
          
          &.quantity { color: #f5222d; }
          &.image { color: #52c41a; }
          &.recent { color: #1890ff; }
          &.types { color: #722ed1; }
        }
      }
    }
  }
  
  .label-summary-card {
    margin-bottom: 20px;
    display: flex;
    align-items: center;
    padding: 10px;
    transition: all 0.3s ease;
    
    &:hover {
      transform: translateY(-2px);
      box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    }
    
    &.label-beetle {
      border-left: 4px solid #f56c6c;
      .label-icon { background: #fef0f0; color: #f56c6c; }
    }
    &.label-moth {
      border-left: 4px solid #e6a23c;
      .label-icon { background: #fdf6ec; color: #e6a23c; }
    }
    &.label-larva {
      border-left: 4px solid #67c23a;
      .label-icon { background: #f0f9eb; color: #67c23a; }
    }
    &.label-adult {
      border-left: 4px solid #409eff;
      .label-icon { background: #ecf5ff; color: #409eff; }
    }
    &.label-unknown {
      border-left: 4px solid #909399;
      .label-icon { background: #f4f4f5; color: #909399; }
    }
    &.label-default {
      border-left: 4px solid #409eff;
      .label-icon { background: #ecf5ff; color: #409eff; }
    }
    
    .label-icon {
      width: 50px;
      height: 50px;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      margin-right: 15px;
      font-size: 24px;
    }
    
    .label-info {
      flex: 1;
      
      .label-name {
        font-size: 14px;
        color: #606266;
        margin-bottom: 4px;
      }
      
      .label-count {
        font-size: 24px;
        font-weight: bold;
        color: #303133;
        margin-bottom: 4px;
      }
      
      .label-desc {
        font-size: 12px;
        color: #909399;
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
      grid-template-columns: repeat(4, 1fr); // 4列
      grid-template-rows: repeat(2, 1fr);    // 2行
      gap: 20px;
      min-height: 520px; // 确保即使不满也有足够高度
      
      .image-item {
        background: #fff;
        border-radius: 12px;
        overflow: hidden;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
        transition: all 0.3s ease;
        cursor: pointer;
        aspect-ratio: 4/3; // 保持宽高比
        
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
  
  .chart-card {
    margin-bottom: 20px;
    
    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 15px;
      
      h2 {
        margin: 0;
        font-size: 18px;
        font-weight: 600;
        color: #2d3748;
      }
      
      .time-filter {
        display: flex;
        align-items: center;
        gap: 10px;
      }
    }
    
    .label-table-wrapper {
      h3 {
        margin: 0 0 15px 0;
        font-size: 16px;
        color: #2d3748;
        font-weight: 600;
      }
    }
  }
}

:global(.preview-dialog) {
  .el-dialog__body {
    padding: 0;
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

// 响应式调整
@media (max-width: 1200px) {
  .tn-device-detail {
    .images-card {
      .image-grid {
        grid-template-columns: repeat(2, 1fr); // 中等屏幕2列
        grid-template-rows: repeat(4, 1fr);    // 4行
      }
    }
  }
}

@media (max-width: 768px) {
  .tn-device-detail {
    padding: 10px;
    
    .detail-header {
      flex-wrap: wrap;
      
      h1 {
        font-size: 20px;
      }
    }
    
    .capture-stats {
      grid-template-columns: repeat(2, 1fr) !important;
    }
    
    .images-card {
      .image-grid {
        grid-template-columns: 1fr; // 小屏幕1列
        grid-template-rows: auto;
        min-height: auto;
      }
    }
    
    .chart-card {
      .card-header {
        flex-direction: column;
        align-items: flex-start;
        
        .time-filter {
          width: 100%;
          flex-wrap: wrap;
        }
      }
    }
  }
}
</style>