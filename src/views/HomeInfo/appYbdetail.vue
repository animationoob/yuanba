<template>
  <div class="yb-device-detail">
    <!-- 头部保持不变 -->
    <header class="detail-header">
      <el-button @click="$router.back()" type="primary" link>
        <el-icon><ArrowLeft /></el-icon> 返回设备列表
      </el-button>
      <h1>测报灯设备监测中心: {{ device?.custom_name || device?.device_name || deviceId || '未知设备' }}</h1>
      <div class="header-actions">
        <el-button type="success" @click="refreshAll" :loading="loading">
          <el-icon><Refresh /></el-icon> 刷新数据
        </el-button>
      </div>
    </header>

    <!-- 调试信息面板保持不变 -->
    <el-card v-if="debugInfo.visible" class="debug-card">
      <template #header>
        <div class="debug-header">
          <span>调试信息</span>
          <div>
            <el-button link type="primary" @click="copyDebugInfo">复制信息</el-button>
            <el-button link type="danger" @click="debugInfo.visible = false">关闭</el-button>
          </div>
        </div>
      </template>
      <el-descriptions :column="2" border size="small">
        <el-descriptions-item label="设备ID">{{ deviceId }}</el-descriptions-item>
        <el-descriptions-item label="API状态">{{ debugInfo.apiStatus }}</el-descriptions-item>
        <el-descriptions-item label="请求URL" :span="2">{{ debugInfo.requestUrl }}</el-descriptions-item>
        <el-descriptions-item label="错误信息" :span="2" v-if="debugInfo.error">
          <pre style="color: red; margin: 0;">{{ debugInfo.error }}</pre>
        </el-descriptions-item>
      </el-descriptions>
    </el-card>

    <!-- 加载状态保持不变 -->
    <div v-if="loading && !device" class="loading-state">
      <el-icon class="is-loading" :size="40"><Loading /></el-icon>
      <p>正在加载设备数据...</p>
    </div>

    <!-- 错误提示保持不变 -->
    <el-alert
      v-else-if="error.visible && !device"
      :title="error.title"
      :description="error.message"
      type="error"
      show-icon
      closable
      class="error-alert"
      @close="error.visible = false"
    >
      <template #default>
        <el-button type="primary" size="small" @click="refreshAll" style="margin-top: 10px;">
          重试
        </el-button>
        <el-button type="warning" size="small" @click="debugInfo.visible = true" style="margin-top: 10px; margin-left: 10px;">
          查看调试信息
        </el-button>
      </template>
    </el-alert>

    <!-- 设备详情内容 -->
    <template v-else-if="device">
      <!-- 设备核心信息卡片 - 添加捕捉统计 -->
      <el-card class="core-info-card">
        <template #header>
          <div class="card-header">
            <span>设备核心信息</span>
            <el-tag :type="device.status === 'on' ? 'success' : 'info'" effect="dark">
              {{ device.status === 'on' ? '● 在线' : '● 离线' }}
            </el-tag>
          </div>
        </template>
        
        <el-descriptions :column="4" border>
          <el-descriptions-item label="设备ID">{{ deviceId }}</el-descriptions-item>
          <el-descriptions-item label="设备编码">{{ device?.device_code || '--' }}</el-descriptions-item>
          <el-descriptions-item label="设备名称">{{ device?.device_name || '--' }}</el-descriptions-item>
          <el-descriptions-item label="自定义名称">{{ device?.custom_name || '--' }}</el-descriptions-item>
          <el-descriptions-item label="安装位置">{{ device?.position || '未设置' }}</el-descriptions-item>
          <el-descriptions-item label="照片数量">
            <el-tag v-if="images.length > 0" type="success">{{ images.length }}张</el-tag>
            <el-tag v-else type="info">暂无照片</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="在线状态" :span="2">
            <el-tag :type="device.status === 'on' ? 'success' : 'info'" size="small">
              {{ device.status === 'on' ? '在线' : '离线' }}
            </el-tag>
          </el-descriptions-item>
        </el-descriptions>
        
        <!-- 新增：捕捉统计区域（仿照TnDetail） -->
        <div class="capture-stats">
          <div class="stat-item highlight">
            <div class="stat-label">总识别数</div>
            <div class="stat-value quantity">{{ totalQuantity }}只</div>
          </div>
          <div class="stat-item">
            <div class="stat-label">检测图片</div>
            <div class="stat-value image">{{ images.length }}张</div>
          </div>
          <div class="stat-item" v-if="labelSummary.total !== undefined">
            <div class="stat-label">最近7天识别</div>
            <div class="stat-value recent">{{ labelSummary.total }}只</div>
          </div>
          <div class="stat-item" v-if="availableLabels.length > 0">
            <div class="stat-label">识别虫类种类</div>
            <div class="stat-value types">{{ availableLabels.length }}种</div>
          </div>
        </div>
        
        <!-- 坐标信息保持不变 -->
        <div class="coord-section" v-if="hasCoord">
          <div class="coord-header">
            <div class="coord-title">
              <el-icon><MapLocation /></el-icon>
              地理位置坐标
            </div>
            <div class="coord-actions">
              <el-button type="primary" link size="small" @click="openInMap">
                <el-icon><Position /></el-icon> 地图查看
              </el-button>
              <el-button type="info" link size="small" @click="copyCoord">
                <el-icon><CopyDocument /></el-icon> 复制坐标
              </el-button>
            </div>
          </div>
          <div class="coord-content">
            <el-tag type="success" size="large" effect="plain" class="coord-tag">
              经度: {{ coordLng }} | 纬度: {{ coordLat }}
            </el-tag>
          </div>
        </div>
      </el-card>

      <!-- 新增：标签汇总卡片（仿照TnDetail） -->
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

      <!-- 检测图片库 - 分页显示 -->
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
                <el-tag :type="getBoxCount(img) > 0 ? 'danger' : 'info'" size="large" effect="dark">
                  <el-icon><Check /></el-icon> {{ getBoxCount(img) }}只
                </el-tag>
              </div>
              
              <div class="annotation-status">
                <el-tag 
                  :type="img.detection_status === 'success' ? 'success' : 'warning'" 
                  size="small"
                  effect="dark"
                >
                  {{ img.detection_status === 'success' ? '已识别' : '待识别' }}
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
                <span class="value">框数: {{ getBoxCount(img) }}</span>
              </div>
              <div class="info-row">
                <el-icon><Document /></el-icon>
                <span class="value">{{ img.imgname }}</span>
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

      <!-- 新增：历史捕捉记录图表区（仿照TnDetail） -->
      <el-card class="chart-card" style="margin-top: 20px;">
        <template #header>
          <div class="card-header">
            <h2>害虫数据详情</h2>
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
          v-if="labelStats.length === 0 && !chartLoading" 
          description="暂无识别记录数据"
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
                <h3>每日识别明细</h3>
                <el-table 
                  :data="labelTableData" 
                  style="width: 100%" 
                  max-height="300" 
                  border
                  v-loading="chartLoading"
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

    </template>

    <!-- 未找到设备保持不变 -->
    <el-card v-else class="not-found-card">
      <el-empty description="未找到该测报灯设备">
        <template #default>
          <p style="color: #909399; margin: 10px 0; font-family: monospace;">
            设备ID: {{ deviceId }}
          </p>
          <el-button type="primary" @click="debugInfo.visible = true">
            查看调试信息
          </el-button>
        </template>
      </el-empty>
    </el-card>

    <!-- 图片预览弹窗保持不变 -->
    <el-dialog 
      v-model="previewVisible" 
      :title="`图片预览 - ${previewImage?.imgname || previewImage?.imageid}`"
      width="90%"
      top="5vh"
      destroy-on-close
      class="preview-dialog"
    >
      <div class="preview-toolbar">
        <div class="toolbar-info">
          <el-tag type="info" size="large">框数: {{ previewBoxes.length }}</el-tag>
          <el-tag type="warning" size="large">
            识别状态: {{ previewImage?.detection_status === 'success' ? '成功' : '待识别' }}
          </el-tag>
          <span class="image-id">
            ID: {{ (previewImage?.imageid || '').substring(0, 8) }}...
          </span>
          <span class="capture-time">
            {{ formatTime(previewImage?.time) }}
          </span>
        </div>
      </div>
      
      <div class="debug-info" v-if="previewImage?.box_coords">
  <el-alert 
    :title="previewDebugTitle" 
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
        :device-code="device?.device_code || ''"
        device-type="yb"
        @download-complete="handleDownloadComplete"
      />
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
// @ts-nocheck
import { ref, computed, onMounted, nextTick, onUnmounted } from 'vue'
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
  MapLocation, 
  Loading,
  Clock,
  Position,
  CopyDocument,
  Grid,
  Check,
  Crop,
  Document
} from '@element-plus/icons-vue'
import type { LabelStatsItem, LabelSummaryResponse } from '@/api/types'

interface Box {
  x1: number
  y1: number
  x2: number
  y2: number
  label: string
}

interface YbImageItem {
  imageid: string
  imgname: string
  imgpath: string
  time: string
  photo_status: string
  box_coords: string | any[] | null
  detection_status: string
}

const route = useRoute()
const router = useRouter()
const deviceId = route.params.id as string

const device = ref<any>(null)
const images = ref<YbImageItem[]>([])

const loading = ref(false)
const imageLoading = ref(false)
const chartLoading = ref(false)
const error = ref({
  visible: false,
  title: '',
  message: ''
})

const previewDebugTitle = computed(() => {
  if (!previewImage.value?.box_coords) return ''
  const coordsStr = JSON.stringify(previewImage.value.box_coords).substring(0, 200)
  return `原始框数据: ${coordsStr}...`
})

const debugInfo = ref({
  visible: false,
  apiStatus: '',
  requestUrl: '',
  error: '',
  rawResponse: ''
})

// 分页相关
const currentPage = ref(1)
const pageSize = ref(8)

// 计算当前页显示的图片
const paginatedImages = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return images.value.slice(start, end)
})

// 新增：标签统计相关数据（仿照TnDetail）
const labelStats = ref<LabelStatsItem[]>([])
const labelSummary = ref<Partial<LabelSummaryResponse & { details?: Record<string, number> }>>({})
const availableLabels = ref<string[]>([])
const timeRange = ref('7')
const customDateRange = ref<string[]>([])

// 新增：图表引用
const trendChartRef = ref<HTMLDivElement>()
const pieChartRef = ref<HTMLDivElement>()
let trendChartInstance: any = null
let pieChartInstance: any = null

// 新增：总识别数计算
const totalQuantity = computed(() => {
  return images.value.reduce((sum, img) => sum + getBoxCount(img), 0)
})

// 新增：标签表格数据计算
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

const previewVisible = ref(false)
const previewImage = ref<YbImageItem | null>(null)
const previewBoxes = ref<Box[]>([])

const previewContainerRef = ref<HTMLElement>()
const stageRef = ref<any>(null)
const konvaImage = ref<any>(null)
const konvaImageSize = ref({ width: 0, height: 0 })

const tableDialogVisible = ref(false)

const hasCoord = computed(() => {
  if (!device.value?.coordi) return false
  if (typeof device.value.coordi === 'string') {
    try {
      const parsed = JSON.parse(device.value.coordi)
      return parsed.lng && parsed.lat
    } catch {
      return false
    }
  }
  return device.value.coordi.lng && device.value.coordi.lat
})

const coordData = computed(() => {
  if (!device.value?.coordi) return { lng: 0, lat: 0 }
  if (typeof device.value.coordi === 'string') {
    try {
      return JSON.parse(device.value.coordi)
    } catch {
      return { lng: 0, lat: 0 }
    }
  }
  return device.value.coordi
})

const coordLng = computed(() => coordData.value.lng?.toFixed(6) || '--')
const coordLat = computed(() => coordData.value.lat?.toFixed(6) || '--')
const coordLngNum = computed(() => coordData.value.lng || 102.7146)
const coordLatNum = computed(() => coordData.value.lat || 25.0664)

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

// 新增：标签名称格式化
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

// 新增：获取标签样式类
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

// 新增：获取标签标签类型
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

// 新增：获取进度条颜色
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

// 新增：计算百分比
const calculatePercentage = (count: number, total: number) => {
  if (total === 0) return 0
  return Math.round((count / total) * 100)
}

const getBoxCount = (img: YbImageItem): number => {
  if (!img.box_coords) return 0
  if (typeof img.box_coords === 'string') {
    return parseBoxes(img.box_coords).length
  }
  if (Array.isArray(img.box_coords)) {
    return img.box_coords.length
  }
  return 0
}

const formatTime = (timeStr: string | null) => {
  if (!timeStr) return '--'
  try {
    const date = new Date(timeStr)
    return date.toLocaleString('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit'
    })
  } catch {
    return timeStr
  }
}

const parseBoxes = (boxCoords: any): Box[] => {
  if (!boxCoords) return []
  
  if (Array.isArray(boxCoords)) {
    return boxCoords
      .filter((item: any) => Array.isArray(item) && item.length >= 5)
      .map((item: any) => ({
        x1: parseFloat(item[0]),
        y1: parseFloat(item[1]),
        x2: parseFloat(item[2]),
        y2: parseFloat(item[3]),
        label: item[4] || '飞蛾'
      }))
  }
  
  if (typeof boxCoords === 'string') {
    const trimmed = boxCoords.trim()
    if (!trimmed) return []
    
    if (trimmed.startsWith('[')) {
      try {
        const parsed = JSON.parse(trimmed)
        if (Array.isArray(parsed)) {
          return parsed
            .filter((item: any) => Array.isArray(item) && item.length >= 5)
            .map((item: any) => ({
              x1: parseFloat(item[0]),
              y1: parseFloat(item[1]),
              x2: parseFloat(item[2]),
              y2: parseFloat(item[3]),
              label: item[4] || '飞蛾'
            }))
        }
      } catch (e) {
        // JSON 解析失败，继续尝试分号分隔格式
      }
    }
    
    if (trimmed.includes(';')) {
      return trimmed
        .split(';')
        .map((box: string) => {
          const parts = box.split(',')
          return {
            x1: parseFloat(parts[0]),
            y1: parseFloat(parts[1]),
            x2: parseFloat(parts[2]),
            y2: parseFloat(parts[3]),
            label: parts[4] || '飞蛾'
          }
        })
        .filter((b: any) => !isNaN(b.x1))
    }
    
    if (trimmed.includes(',')) {
      const parts = trimmed.split(',')
      if (parts.length >= 4) {
        return [{
          x1: parseFloat(parts[0]),
          y1: parseFloat(parts[1]),
          x2: parseFloat(parts[2]),
          y2: parseFloat(parts[3]),
          label: parts[4] || '飞蛾'
        }].filter((b: any) => !isNaN(b.x1))
      }
    }
  }
  
  console.warn('未知的 box_coords 类型:', typeof boxCoords, boxCoords)
  return []
}

const getImagePath = (imgPath: string) => {
  if (!imgPath) return ''
  if (imgPath.startsWith('http')) return imgPath
  
  if (imgPath.includes('/data/images')) {
    const index = imgPath.indexOf('/data/images')
    const relativePath = imgPath.substring(index)
    return `/yuanbaApi${relativePath}`
  }
  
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
  const height = konvaImageSize.value.height || stageConfig.value.height
  
  return {
    x: box.x1 * width,
    y: box.y1 * height - 28,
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

const openPreview = async (img: YbImageItem) => {
  console.log('=== 打开测报灯图片预览 ===')
  console.log('图片对象:', img)
  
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

const openImageTable = () => {
  tableDialogVisible.value = true
}

const handleDownloadComplete = (count: number) => {
  ElMessage.success(`成功处理 ${count} 张照片`)
  tableDialogVisible.value = false
}

const copyCoord = () => {
  const text = `${coordLng.value}, ${coordLat.value}`
  navigator.clipboard.writeText(text)
  ElMessage.success('坐标已复制')
}

const copyDebugInfo = () => {
  navigator.clipboard.writeText(JSON.stringify(debugInfo.value, null, 2))
  ElMessage.success('调试信息已复制')
}

const openInMap = () => {
  ElMessage.info('跳转地图功能开发中...')
}

// 分页切换
const handlePageChange = (page: number) => {
  currentPage.value = page
  const imageCard = document.querySelector('.images-card')
  if (imageCard) {
    imageCard.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }
}

// 新增：获取日期范围
const getDateRange = (days: number) => {
  const end = new Date()
  const start = new Date()
  start.setDate(start.getDate() - days + 1)
  return {
    start: start.toISOString().split('T')[0] + 'T00:00:00',
    end: end.toISOString().split('T')[0] + 'T23:59:59'
  }
}

// 新增：加载标签统计（使用Yb接口）
const loadLabelStats = async () => {
  chartLoading.value = true
  
  if (!device.value?.device_code) {
    chartLoading.value = false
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
    
    // 使用 Yb 接口获取标签统计
    const statsResponse = await generalDeviceAPI.getYbLabelStats({
      device_code: device.value.device_code,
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
    
    // 使用 Yb 接口获取标签汇总
    const summaryResponse = await generalDeviceAPI.getYbLabelSummary({
      device_code: device.value.device_code,
      days: 7
    })
    
    if (summaryResponse.code === 0) {
      // 将汇总数据转换为 details 格式用于卡片显示
      const summaryData = summaryResponse.data || {}
      const details: Record<string, number> = {}
      let total = 0
      
      Object.entries(summaryData).forEach(([key, value]) => {
        if (key !== 'total' && key !== 'days' && typeof value === 'number') {
          details[key] = value
        }
        if (key === 'total') {
          total = value as number
        }
      })
      
      labelSummary.value = {
        ...summaryData,
        details,
        total
      }
    }
    
    // 获取设备支持的标签列表
    const labelsResponse = await generalDeviceAPI.getDeviceLabels(device.value.device_code)
    if (labelsResponse.code === 0) {
      availableLabels.value = labelsResponse.data?.labels || []
    }
    
  } catch (error: any) {
    ElMessage.error('加载标签统计失败: ' + (error.message || '未知错误'))
  } finally {
    chartLoading.value = false
  }
}

// 新增：初始化趋势图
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
      text: '数据曲线',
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
      name: '识别数量（只）',
      axisLabel: {
        formatter: '{value}只'
      }
    },
    color: ['#f56c6c', '#e6a23c', '#67c23a', '#409eff', '#909399', '#8e44ad'],
    series
  }
  
  trendChartInstance.setOption(option)
}

// 新增：初始化饼图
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

// 新增：时间范围变化处理
const handleTimeRangeChange = () => {
  customDateRange.value = []
  loadLabelStats()
}

// 新增：自定义日期变化处理
const handleCustomDateChange = () => {
  if (customDateRange.value && customDateRange.value.length === 2) {
    timeRange.value = ''
    loadLabelStats()
  }
}

const loadDeviceDetail = async () => {
  loading.value = true
  error.value.visible = false
  debugInfo.value.apiStatus = '请求中...'
  
  console.log('========== 加载测报灯设备详情 ==========')
  console.log('设备ID:', deviceId)
  
  try {
    const baseURL = import.meta.env.VITE_API_BASE_URL || '/yuanbaApi'
    debugInfo.value.requestUrl = `${baseURL}/general_device/get_ybdevice_by_id?device_id=${deviceId}`
    
    const response = await generalDeviceAPI.getYbDeviceById(deviceId)
    debugInfo.value.rawResponse = JSON.stringify(response, null, 2)
    
    if (response.code !== 0) {
      throw new Error(response.msg || '获取设备信息失败')
    }
    
    if (!response.data) {
      throw new Error('API返回数据为空')
    }
    
    device.value = response.data
    console.log('设备数据加载成功:', device.value)
    
  } catch (err: any) {
    console.error('加载失败:', err)
    error.value.visible = true
    error.value.title = '获取设备信息失败'
    error.value.message = err.message || '网络请求异常'
    debugInfo.value.error = err.message
    ElMessage.error(err.message)
  } finally {
    loading.value = false
  }
}

const loadImages = async () => {
  imageLoading.value = true
  try {
    console.log('加载测报灯图片列表...')
    
    const response = await generalDeviceAPI.getYbImages({
      xx_id: deviceId,
      page_size: 100,
      page_no: 1
    })
    
    console.log('图片响应:', response)
    if (response.code === 0) {
      images.value = response.data || []
      currentPage.value = 1
      console.log(`图片加载完成，共 ${images.value.length} 张`)
    } else {
      images.value = []
      console.warn('获取图片失败:', response.msg)
    }
  } catch (error: any) {
    console.error('加载图片失败:', error)
    ElMessage.error('加载图片失败: ' + (error.message || '未知错误'))
  } finally {
    imageLoading.value = false
  }
}

const refreshAll = async () => {
  loading.value = true
  await Promise.all([
    loadDeviceDetail(),
    loadImages(),
    loadLabelStats() // 新增：刷新时加载标签统计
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
  await refreshAll()
  window.addEventListener('resize', handleResize)
  
  ;(window as any).debugYbBoxes = (boxString: string) => {
    console.log('=== 手动调试测报灯框 ===')
    const testBoxes = parseBoxes(boxString)
    console.log('解析结果:', testBoxes)
    previewBoxes.value = testBoxes
    nextTick(() => {
      stageRef.value?.getNode()?.batchDraw()
    })
  }
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  // 新增：销毁图表实例
  trendChartInstance && trendChartInstance.dispose()
  pieChartInstance && pieChartInstance.dispose()
})
</script>

<style scoped lang="scss">
.yb-device-detail {
  padding: 20px;
  max-width: 1800px;
  margin: 0 auto;
  min-height: 100vh;
  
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
  
  .debug-card {
    margin-bottom: 20px;
    border: 2px solid #e6a23c;
    
    :deep(.el-card__header) {
      background: #fdf6ec;
      padding: 10px 20px;
    }
    
    .debug-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      color: #e6a23c;
      font-weight: bold;
    }

    pre {
      margin: 0;
      white-space: pre-wrap;
      word-wrap: break-word;
      font-family: 'Courier New', monospace;
      font-size: 12px;
    }
  }
  
  .loading-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 100px;
    color: #909399;
    
    .is-loading {
      margin-bottom: 16px;
    }
  }
  
  .error-alert {
    margin-bottom: 20px;
  }
  
  .core-info-card {
    margin-bottom: 20px;
    
    :deep(.el-descriptions) {
      margin-bottom: 20px;
    }

    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
    }

    // 新增：捕捉统计样式（仿照TnDetail）
    .capture-stats {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
      gap: 15px;
      padding: 15px;
      background: linear-gradient(135deg, #e8f5e9 0%, #fff3e0 100%);
      border-radius: 8px;
      margin-bottom: 20px;
      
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

    .coord-section {
      margin: 20px 0;
      padding: 16px;
      background: linear-gradient(135deg, #f0f7ff 0%, #f5f0ff 100%);
      border-radius: 8px;
      border: 1px solid #e0e7ff;

      .coord-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 12px;
      }

      .coord-title {
        display: flex;
        align-items: center;
        gap: 8px;
        font-weight: 600;
        color: #409eff;
        font-size: 14px;
      }

      .coord-actions {
        display: flex;
        gap: 8px;
      }

      .coord-content {
        .coord-tag {
          font-family: 'Courier New', monospace;
          font-size: 14px;
        }
      }
    }
  }
  
  // 新增：标签汇总卡片样式（仿照TnDetail）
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
              flex-shrink: 0;
            }
            
            .value {
              color: #2d3748;
              font-weight: 500;
              overflow: hidden;
              text-overflow: ellipsis;
              white-space: nowrap;
            }
          }
        }
      }
    }
    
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
  
  // 新增：图表卡片样式（仿照TnDetail）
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

@media (max-width: 1200px) {
  .yb-device-detail {
    .images-card {
      .image-grid {
        grid-template-columns: repeat(2, 1fr);
        grid-template-rows: repeat(4, 1fr);
      }
    }
  }
}

@media (max-width: 768px) {
  .yb-device-detail {
    padding: 10px;
    
    .detail-header {
      flex-wrap: wrap;
      
      h1 {
        font-size: 18px;
        width: 100%;
        margin-top: 10px;
      }
    }
    
    .capture-stats {
      grid-template-columns: repeat(2, 1fr) !important;
    }
    
    .coord-section {
      .coord-header {
        flex-direction: column;
        align-items: flex-start !important;
        gap: 10px;
      }
    }
    
    .images-card {
      .image-grid {
        grid-template-columns: 1fr;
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