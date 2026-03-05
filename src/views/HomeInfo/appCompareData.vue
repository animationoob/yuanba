<template>
  <div class="device-compare-container">
    <!-- 控制面板 -->
    <el-card class="control-card">
      <template #header>
        <div class="header-with-tag">
          <h2>设备对比分析</h2>
          <el-tag v-if="selectedDeviceType" :type="getDeviceTypeTag(selectedDeviceType)" size="large" effect="dark">
            {{ getDeviceTypeName(selectedDeviceType) }}专用对比
          </el-tag>
        </div>
      </template>
      
      <div class="control-bar">
        <!-- 设备选择 -->
        <div class="control-item" style="flex: 1;">
          <span class="label">
            选择设备（2-5个）：
            <el-tag v-if="selectedDeviceType" type="warning" size="small">
              仅显示{{ getDeviceTypeName(selectedDeviceType) }}设备
            </el-tag>
          </span>
          <el-select
            v-model="selectedDevices"
            multiple
            :multiple-limit="5"
            placeholder="请选择要对比的设备"
            style="width: 100%; max-width: 500px;"
            value-key="device_id"
            @change="handleDeviceChange"
          >
            <el-option
              v-for="device in filteredDeviceList"
              :key="device.device_id"
              :label="`${device.device_name} (${getDeviceTypeName(device.device_type)})`"
              :value="device"
            >
              <span style="float: left">{{ device.device_name }}</span>
              <span style="float: right; color: #8492a6; font-size: 13px">
                {{ device.device_code }}
              </span>
            </el-option>
          </el-select>
        </div>

        <!-- 昆虫设备特有的标签选择 - 改为多选 -->
        <div v-if="isInsectDevice" class="control-item" style="min-width: 250px;">
          <span class="label">
            对比虫类：
            <el-tooltip content="选择要在趋势图中对比的虫类标签，可多选" placement="top">
              <el-icon><Info-Filled /></el-icon>
            </el-tooltip>
          </span>
          <el-select
            v-model="selectedLabels"
            multiple
            collapse-tags
            collapse-tags-tooltip
            :max-collapse-tags="2"
            placeholder="选择虫类标签（多选）"
            style="width: 100%"
            :disabled="!isInsectDevice || availableLabels.length === 0"
            @change="handleLabelsChange"
          >
            <el-option
              v-for="label in availableLabels"
              :key="label"
              :label="label"
              :value="label"
            />
          </el-select>
        </div>

        <!-- 日期范围选择 -->
        <div class="control-item">
          <span class="label">时间范围：</span>
          <el-date-picker
            v-model="dateRange"
            type="datetimerange"
            range-separator="至"
            start-placeholder="开始时间"
            end-placeholder="结束时间"
            format="YYYY-MM-DD HH:mm:ss"
            value-format="YYYY-MM-DDTHH:mm:ss"
            :shortcuts="dateShortcuts"
            style="width: 380px"
          />
        </div>

        <!-- 操作按钮 -->
        <div class="control-actions">
          <el-button 
            type="primary" 
            @click="handleCompare"
            :loading="loading"
            :disabled="selectedDevices.length < 2 || (isInsectDevice && selectedLabels.length === 0)"
          >
            <el-icon><TrendCharts /></el-icon>
            开始对比
          </el-button>
          
          <el-button 
            @click="handleExport" 
            :disabled="!showCharts"
            type="success"
          >
            <el-icon><Download /></el-icon>
            导出数据
          </el-button>
        </div>
      </div>

      <!-- 类型提示 -->
      <el-alert 
        v-if="selectedDevices.length === 0" 
        type="info" 
        :closable="false"
        show-icon
        title="提示：请先选择设备，系统将自动限定为同类型设备对比"
        style="margin-top: 15px;"
      />
      <el-alert 
        v-else-if="selectedDevices.length === 1" 
        type="warning" 
        :closable="false"
        show-icon
        :title="`已选择${getDeviceTypeName(selectedDevices[0].device_type)}设备，后续只能选择同类型设备。已加载 ${availableLabels.length} 种虫类标签`"
        style="margin-top: 15px;"
      />
      <el-alert 
        v-else
        type="success" 
        :closable="false"
        show-icon
        :title="`当前对比：${selectedDevices.length}个${getDeviceTypeName(selectedDeviceType!)}设备，已选 ${selectedLabels.length} 种虫类标签`"
        style="margin-top: 15px;"
      />
    </el-card>

    <!-- 图表区域 -->
    <div v-if="showCharts" class="charts-section">
      <!-- 昆虫设备：标签统计对比 -->
      <template v-if="isInsectDevice">
        <el-row :gutter="20">
          <el-col :span="24">
            <el-card class="chart-card">
              <template #header>
                <div class="chart-header">
                  <el-icon><CollectionTag /></el-icon>
                  <span>虫类识别数量对比 - 所有标签分布</span>
                  <el-tag type="success" size="small">基于标签统计</el-tag>
                </div>
              </template>
              <div ref="labelCompareChartRef" class="chart-container" style="height: 350px;"></div>
            </el-card>
          </el-col>
        </el-row>

        <el-row :gutter="20" style="margin-top: 20px;">
          <el-col :span="24">
            <el-card class="chart-card">
              <template #header>
                <div class="chart-header">
                  <el-icon><TrendCharts /></el-icon>
                  <span>
                    {{ selectedDevices.length === 1 ? '多虫类趋势对比' : '设备标签趋势对比' }} 
                    （近7天）
                  </span>
                  <el-tag type="primary" size="small">
                    {{ selectedDevices.length === 1 ? '单设备多标签' : '多设备单标签' }}
                  </el-tag>
                  <span v-if="selectedDevices.length > 1 && selectedLabels.length > 0" style="margin-left: 10px; color: #909399; font-size: 12px;">
                    当前显示标签: {{ selectedLabels[0] }} {{ selectedLabels.length > 1 ? `(等${selectedLabels.length}个标签)` : '' }}
                  </span>
                </div>
              </template>
              <div ref="labelTrendChartRef" class="chart-container" style="height: 400px;"></div>
            </el-card>
          </el-col>
        </el-row>
      </template>

      <!-- 气象设备：温湿度对比 -->
      <template v-if="selectedDeviceType === 'wt'">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-card class="chart-card">
              <template #header>
                <div class="chart-header">
                  <el-icon><Odometer /></el-icon>
                  <span>平均温度对比</span>
                  <span class="unit">°C</span>
                </div>
              </template>
              <div ref="tempChartRef" class="chart-container"></div>
            </el-card>
          </el-col>
          
          <el-col :span="12">
            <el-card class="chart-card">
              <template #header>
                <div class="chart-header">
                  <el-icon><Watermelon /></el-icon>
                  <span>平均湿度对比</span>
                  <span class="unit">%</span>
                </div>
              </template>
              <div ref="humChartRef" class="chart-container"></div>
            </el-card>
          </el-col>
        </el-row>
      </template>

      <!-- 飞蛾设备：显示温湿度（天牛已移除） -->
      <template v-if="selectedDeviceType === 'fe'">
        <el-row :gutter="20" style="margin-top: 20px;">
          <el-col :span="12">
            <el-card class="chart-card">
              <template #header>
                <div class="chart-header">
                  <el-icon><Odometer /></el-icon>
                  <span>平均温度对比</span>
                  <span class="unit">°C</span>
                </div>
              </template>
              <div ref="tempChartRef" class="chart-container"></div>
            </el-card>
          </el-col>
          
          <el-col :span="12">
            <el-card class="chart-card">
              <template #header>
                <div class="chart-header">
                  <el-icon><Watermelon /></el-icon>
                  <span>平均湿度对比</span>
                  <span class="unit">%</span>
                </div>
              </template>
              <div ref="humChartRef" class="chart-container"></div>
            </el-card>
          </el-col>
        </el-row>
      </template>
    </div>

    <!-- 数据表格（恢复显示） -->
    <el-card v-if="showCharts" class="table-card">
      <template #header>
        <div class="table-header">
          <h3>设备数据明细</h3>
          <el-tag :type="isInsectDevice ? 'success' : 'primary'">
            {{ isInsectDevice ? '标签统计' : '气象数据' }}
          </el-tag>
        </div>
      </template>
      
      <!-- 昆虫设备表格（天牛/飞蛾/测报灯都显示） -->
      <el-table v-if="isInsectDevice" :data="insectTableData" border stripe style="width: 100%">
        <el-table-column prop="name" label="设备名称" width="150" fixed="left" />
        <el-table-column prop="device_code" label="设备编码" width="120" />
        <el-table-column v-for="label in dynamicTableLabels" :key="label" :prop="label" :label="label" width="100">
          <template #default="{ row }">
            <el-tag size="small" type="info">{{ row[label] || 0 }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="total" label="识别总数" width="100">
          <template #default="{ row }">
            <el-tag size="small" type="success">{{ row.total }}</el-tag>
          </template>
        </el-table-column>
      </el-table>

      <!-- 气象设备表格 -->
      <el-table v-if="selectedDeviceType === 'wt'" :data="weatherTableData" border stripe style="width: 100%">
        <el-table-column prop="name" label="设备名称" width="150" fixed="left" />
        <el-table-column prop="time" label="最新检测时间" width="160" />
        <el-table-column prop="temperature" label="温度(°C)" width="100" />
        <el-table-column prop="humidity" label="湿度(%)" width="100" />
        <el-table-column prop="wind_speed" label="风速(m/s)" width="100" />
        <el-table-column prop="rainfall" label="降雨量(mm)" width="100" />
      </el-table>
    </el-card>

    <!-- 为空提示 -->
    <el-empty 
      v-if="showCharts && (isInsectDevice ? insectTableData.length === 0 : weatherTableData.length === 0)" 
      description="暂无数据，请调整时间范围或选择其他设备"
      class="empty-state"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick, onUnmounted, computed, watch } from 'vue'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'
import { generalDeviceAPI } from '@/api/generalDevice'
import type { 
  FeDataItem, 
  WtDataItem,
  LabelStatsItem,
  LabelTrendItem,
  DeviceCompareItem 
} from '@/api/types'
import { 
  TrendCharts, 
  Odometer, 
  Watermelon,
  Download,
  CollectionTag,
  InfoFilled
} from '@element-plus/icons-vue'

// 类型定义
type DeviceType = 'tn' | 'fe' | 'wt' | 'yb'

interface DeviceInfo {
  device_id: string
  device_name: string
  device_type: DeviceType
  device_code: string
}

// ==================== 响应式数据 ====================
const deviceList = ref<DeviceInfo[]>([])
const selectedDevices = ref<DeviceInfo[]>([])
const selectedDeviceType = ref<DeviceType | null>(null)

// 【修改1】改为多选，初始为空数组，从设备动态加载
const selectedLabels = ref<string[]>([])
const availableLabels = ref<string[]>([])

const loading = ref(false)
const showCharts = ref(false)
const dateRange = ref<string[]>([])

// 图表数据
const labelStatsData = ref<Map<string, LabelStatsItem[]>>(new Map())
const compareData = ref<any[]>([])
const insectTableData = ref<any[]>([])
const weatherTableData = ref<any[]>([])
const tableLabels = ref<string[]>([])  // 表格中实际显示的所有标签（动态发现）

// 图表引用
const labelCompareChartRef = ref<HTMLElement>()
const labelTrendChartRef = ref<HTMLElement>()
const tempChartRef = ref<HTMLElement>()
const humChartRef = ref<HTMLElement>()

let labelCompareChartInstance: any = null
let labelTrendChartInstance: any = null
let tempChartInstance: any = null
let humChartInstance: any = null

// ==================== 计算属性 ====================

// 计算属性：是否为昆虫设备（有标签统计）
const isInsectDevice = computed(() => {
  return selectedDeviceType.value === 'fe' || 
         selectedDeviceType.value === 'tn' || 
         selectedDeviceType.value === 'yb'
})

// 计算属性：过滤后的设备列表（同类型）
const filteredDeviceList = computed(() => {
  if (!selectedDeviceType.value) return deviceList.value
  return deviceList.value.filter(d => d.device_type === selectedDeviceType.value)
})

// 【修改2】动态表格标签：显示所有设备中出现的标签，或选中的标签（取并集）
const dynamicTableLabels = computed(() => {
  if (tableLabels.value.length > 0) return tableLabels.value
  return selectedLabels.value
})

// 设备类型名称映射
const getDeviceTypeName = (type: DeviceType): string => {
  const map: Record<DeviceType, string> = {
    'tn': '天牛',
    'fe': '白蛾',
    'wt': '气象',
    'yb': '测报灯'
  }
  return map[type] || type
}

// 设备类型标签样式
const getDeviceTypeTag = (type: DeviceType): string => {
  const map: Record<DeviceType, string> = {
    'tn': 'warning',
    'fe': 'danger',
    'wt': 'primary',
    'yb': 'success'
  }
  return map[type] || 'info'
}

// 日期快捷选项
const dateShortcuts = [
  {
    text: '最近24小时',
    value: () => {
      const end = new Date()
      const start = new Date()
      start.setTime(start.getTime() - 3600 * 1000 * 24)
      return [start.toISOString().slice(0, 19), end.toISOString().slice(0, 19)]
    }
  },
  {
    text: '最近7天',
    value: () => {
      const end = new Date()
      const start = new Date()
      start.setTime(start.getTime() - 3600 * 1000 * 24 * 7)
      return [start.toISOString().slice(0, 19), end.toISOString().slice(0, 19)]
    }
  },
  {
    text: '最近30天',
    value: () => {
      const end = new Date()
      const start = new Date()
      start.setTime(start.getTime() - 3600 * 1000 * 24 * 30)
      return [start.toISOString().slice(0, 19), end.toISOString().slice(0, 19)]
    }
  }
]

// ==================== 监听器 ====================

// 监听设备选择变化，维护类型一致性
watch(selectedDevices, (newVal, oldVal) => {
  if (newVal.length === 0) {
    selectedDeviceType.value = null
    selectedLabels.value = []
    availableLabels.value = []
  } else if (newVal.length === 1) {
    selectedDeviceType.value = newVal[0].device_type
    // 【修改3】加载该设备的可用标签（动态）
    loadDeviceLabels(newVal[0])
  }
  // 如果长度大于1，保持原有类型，检查标签是否仍然可用
}, { deep: true })

// 【修改4】标签变化时，如果只有一个设备，自动触发对比（可选）
const handleLabelsChange = (val: string[]) => {
  console.log('选中标签:', val)
  // 如果已经显示图表，可以自动刷新
  // if (showCharts.value && selectedDevices.value.length > 0) {
  //   handleCompare()
  // }
}

// ==================== 方法 ====================

// 【修改5】加载设备可用标签 - 从后端动态获取
const loadDeviceLabels = async (device: DeviceInfo) => {
  if (!isInsectDevice.value) return
  
  try {
    console.log('正在加载设备标签:', device.device_code)
    const res = await generalDeviceAPI.getDeviceLabels(device.device_code)
    console.log('获取到标签数据:', res)
    
    if (res.code === 0 && res.data && res.data.labels && res.data.labels.length > 0) {
      availableLabels.value = res.data.labels
      // 默认选中前3个标签（或全部如果少于3个）
      selectedLabels.value = res.data.labels.slice(0, 3)
      ElMessage.success(`已加载 ${res.data.labels.length} 种虫类标签`)
    } else {
      availableLabels.value = []
      selectedLabels.value = []
      ElMessage.warning('该设备暂无虫类标签数据')
    }
  } catch (error) {
    console.error('加载标签列表失败:', error)
    availableLabels.value = []
    selectedLabels.value = []
    ElMessage.error('加载虫类标签失败')
  }
}

// 设备选择变化处理
const handleDeviceChange = (val: DeviceInfo[]) => {
  // 确保所有选中设备类型一致
  if (val.length > 1) {
    const firstType = val[0].device_type
    const invalid = val.find(d => d.device_type !== firstType)
    if (invalid) {
      ElMessage.warning(`只能选择${getDeviceTypeName(firstType)}设备进行对比`)
      // 移除不同类型设备
      selectedDevices.value = val.filter(d => d.device_type === firstType)
    }
    
    // 【修改6】多设备时，尝试从第一个设备加载标签（如果还没加载）
    if (availableLabels.value.length === 0 && val.length > 0) {
      loadDeviceLabels(val[0])
    }
  }
}

// 格式化时间
const formatTime = (timeStr: string | null) => {
  if (!timeStr) return '--'
  const date = new Date(timeStr)
  return date.toLocaleString('zh-CN', {
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

// 加载设备列表
const loadDeviceList = async () => {
  try {
    const response = await generalDeviceAPI.getDevicesListTree()
    console.log('设备列表响应:', response)
    
    if (response.code === 0) {
      const rawData = response.data
      const treeData = Array.isArray(rawData) ? rawData : convertNestedToArray(rawData)
      const devices = extractDevicesFromTree(treeData)
      
      deviceList.value = devices
      console.log('提取的设备:', devices)
    }
  } catch (error) {
    console.error('加载设备列表失败:', error)
    ElMessage.error('加载设备列表失败')
  }
}

// 数据转换函数
const convertNestedToArray = (obj: any): any[] => {
  if (!obj || typeof obj !== 'object') return []
  return Object.entries(obj).map(([name, node]: [string, any]) => ({
    id: node.ID || node.id,
    name,
    level: 0,
    path: name,
    device: node.device || {},
    children: node.children ? convertNestedToArray(node.children) : [],
  }))
}

const extractDevicesFromTree = (treeData: any[]): DeviceInfo[] => {
  const allDevices: DeviceInfo[] = []
  
  const traverse = (node: any, path = '') => {
    const currentPath = path ? `${path} > ${node.name}` : node.name
    if (node.device) {
      // 飞蛾设备
      if (node.device.fe_device && Array.isArray(node.device.fe_device)) {
        node.device.fe_device.forEach((dev: any) => {
          allDevices.push({
            device_id: dev.id,
            device_code: dev.code || dev.name,
            device_name: dev.name,
            device_type: 'fe',
          })
        })
      }
      // 天牛设备
      if (node.device.tn_device && Array.isArray(node.device.tn_device)) {
        node.device.tn_device.forEach((dev: any) => {
          allDevices.push({
            device_id: dev.id,
            device_code: dev.code || dev.name,
            device_name: dev.name,
            device_type: 'tn',
          })
        })
      }
      // 气象设备
      if (node.device.wt_device && Array.isArray(node.device.wt_device)) {
        node.device.wt_device.forEach((dev: any) => {
          allDevices.push({
            device_id: dev.id,
            device_code: dev.code || dev.name,
            device_name: dev.name,
            device_type: 'wt',
          })
        })
      }
      // 测报灯设备
      if (node.device.yb_device && Array.isArray(node.device.yb_device)) {
        node.device.yb_device.forEach((dev: any) => {
          allDevices.push({
            device_id: dev.id,
            device_code: dev.code || dev.id,
            device_name: dev.name,
            device_type: 'yb',
          })
        })
      }
    }
    if (node.children && Array.isArray(node.children)) {
      node.children.forEach((child: any) => traverse(child, currentPath))
    }
  }
  
  treeData.forEach((node) => traverse(node))
  return allDevices
}

// 执行对比分析
const handleCompare = async () => {
  if (selectedDevices.value.length < 2) {
    ElMessage.warning('请至少选择2个设备')
    return
  }

  if (isInsectDevice.value && selectedLabels.value.length === 0) {
    ElMessage.warning('请至少选择1个虫类标签进行对比')
    return
  }

  loading.value = true
  showCharts.value = false

  try {
    // 确定时间范围
    let startTime: string
    let endTime: string
    
    if (dateRange.value && dateRange.value.length === 2) {
      startTime = dateRange.value[0]
      endTime = dateRange.value[1]
    } else {
      // 默认7天
      const end = new Date()
      const start = new Date()
      start.setTime(start.getTime() - 3600 * 1000 * 24 * 7)
      startTime = start.toISOString().slice(0, 19)
      endTime = end.toISOString().slice(0, 19)
    }

    // 根据设备类型执行不同对比逻辑
    if (isInsectDevice.value) {
      await compareInsectDevices(startTime, endTime)
    } else if (selectedDeviceType.value === 'wt') {
      await compareWeatherDevices(startTime, endTime)
    }

    showCharts.value = true
    await nextTick()
    renderCharts()
  } catch (error) {
    console.error('对比分析失败:', error)
    ElMessage.error('对比分析失败: ' + (error as Error).message || '未知错误')
  } finally {
    loading.value = false
  }
}

// 【修改7】对比昆虫设备（支持多标签动态对比）
const compareInsectDevices = async (startTime: string, endTime: string) => {
  const type = selectedDeviceType.value!
  
  // 1. 获取每个设备的标签统计数据（用于柱状图和表格）
  const statsPromises = selectedDevices.value.map(async (device) => {
    let res
    switch(type) {
      case 'fe':
        res = await generalDeviceAPI.getFeLabelStats({
          device_code: device.device_code,
          start_time: startTime,
          end_time: endTime
        })
        break
      case 'tn':
        res = await generalDeviceAPI.getTnLabelStats({
          device_code: device.device_code,
          start_time: startTime,
          end_time: endTime
        })
        break
      case 'yb':
        res = await generalDeviceAPI.getYbLabelStats({
          device_code: device.device_code,
          start_time: startTime,
          end_time: endTime
        })
        break
    }
    return { device, data: res?.data || [] }
  })

  const statsResults = await Promise.all(statsPromises)
  
  // 2. 处理数据用于柱状图和表格（收集所有出现的标签）
  const deviceStatsMap = new Map<string, Map<string, number>>()
  const allLabels = new Set<string>()
  
  statsResults.forEach(({ device, data }) => {
    const labelMap = new Map<string, number>()
    data.forEach((item: LabelStatsItem) => {
      labelMap.set(item.class_name, (labelMap.get(item.class_name) || 0) + item.total)
      allLabels.add(item.class_name)
    })
    deviceStatsMap.set(device.device_code, labelMap)
  })

  // 3. 准备表格数据（显示所有发现的标签，或选中的标签）
  tableLabels.value = Array.from(allLabels).sort()
  insectTableData.value = selectedDevices.value.map(device => {
    const labelMap = deviceStatsMap.get(device.device_code) || new Map()
    const row: any = {
      name: device.device_name,
      device_code: device.device_code,
    }
    let total = 0
    tableLabels.value.forEach(label => {
      const count = labelMap.get(label) || 0
      row[label] = count
      total += count
    })
    row.total = total
    return row
  })

  // 4. 【修改8】获取趋势数据（支持多标签对比）
  // 策略：单设备 → 显示多标签趋势；多设备 → 显示单标签（第一个选中标签）的多设备对比
  if (selectedLabels.value.length > 0) {
    const isSingleDevice = selectedDevices.value.length === 1
    
    if (isSingleDevice) {
      // 单设备多标签趋势：获取该设备所有选中标签的趋势
      const device = selectedDevices.value[0]
      const labelTrendPromises = selectedLabels.value.map(async (labelName) => {
        let res
        const trendParams = {
          device_code: device.device_code,
          class_name: labelName,
          days: 7
        }
        
        switch(type) {
          case 'fe':
            // 飞蛾如果没有专门的趋势接口，从stats中过滤
            res = { data: filterTrendFromStats(statsResults[0].data, labelName) }
            break
          case 'tn':
            res = await generalDeviceAPI.getTnLabelTrend(trendParams)
            break
          case 'yb':
            res = await generalDeviceAPI.getYbLabelTrend(trendParams)
            break
        }
        return { 
          label: labelName,
          data: res?.data || [],
          device: device
        }
      })
      
      compareData.value = await Promise.all(labelTrendPromises)
      
    } else {
      // 多设备单标签趋势（使用第一个选中的标签）
      const targetLabel = selectedLabels.value[0]
      const trendPromises = selectedDevices.value.map(async (device) => {
        let res
        switch(type) {
          case 'fe':
            res = { data: filterTrendFromStats(
              statsResults.find(r => r.device.device_code === device.device_code)?.data || [], 
              targetLabel
            )}
            break
          case 'tn':
            res = await generalDeviceAPI.getTnLabelTrend({
              device_code: device.device_code,
              class_name: targetLabel,
              days: 7
            })
            break
          case 'yb':
            res = await generalDeviceAPI.getYbLabelTrend({
              device_code: device.device_code,
              class_name: targetLabel,
              days: 7
            })
            break
        }
        return { 
          device, 
          label: targetLabel,
          data: res?.data || [],
          total: res?.data?.reduce((sum: number, item: LabelTrendItem) => sum + item.count, 0) || 0
        }
      })
      compareData.value = await Promise.all(trendPromises)
    }
  } else {
    compareData.value = []
  }
}

// 【新增】从统计数据中过滤出指定标签的趋势（用于飞蛾设备）
const filterTrendFromStats = (statsData: LabelStatsItem[], labelName: string): LabelTrendItem[] => {
  return statsData
    .filter((item: LabelStatsItem) => item.class_name === labelName)
    .map((item: LabelStatsItem) => ({
      date: item.date,
      count: item.total
    }))
    .sort((a, b) => new Date(a.date).getTime() - new Date(b.date).getTime())
}

// 对比气象设备（温湿度等）
const compareWeatherDevices = async (startTime: string, endTime: string) => {
  const promises = selectedDevices.value.map(device => 
    generalDeviceAPI.getWtDataById({
      xx_id: device.device_id,
      start_time: startTime,
      end_time: endTime
    })
  )

  const responses = await Promise.all(promises)
  
  compareData.value = responses.map((response, index) => {
    const device = selectedDevices.value[index]
    const data = response.data || []
    
    if (data.length === 0) {
      return {
        ID: device.device_id,
        code: device.device_code,
        name: device.device_name,
        temperature: null,
        humidity: null,
        wind_speed: null,
        pressure: null,
        rainfall: null,
        time: null
      }
    }

    // 计算平均值
    const avg = (key: keyof WtDataItem) => {
      const values = data.map((d: WtDataItem) => d[key] as number).filter(v => v !== null)
      return values.length ? (values.reduce((a, b) => a + b, 0) / values.length).toFixed(1) : '--'
    }

    return {
      ID: device.device_id,
      code: device.device_code,
      name: device.device_name,
      temperature: avg('temperature'),
      humidity: avg('humidity'),
      wind_speed: avg('wind_speed'),
      pressure: avg('pressure'),
      rainfall: avg('rainfall'),
      time: data[data.length - 1].time
    }
  })

  // 准备表格数据
  weatherTableData.value = compareData.value.map((item: any) => ({
    name: item.name,
    time: formatTime(item.time),
    temperature: item.temperature,
    humidity: item.humidity,
    wind_speed: item.wind_speed,
    rainfall: item.rainfall
  }))
}

// 渲染图表
const renderCharts = () => {
  if (isInsectDevice.value) {
    renderInsectCharts()
  } else if (selectedDeviceType.value === 'wt') {
    renderWeatherCharts()
  }
  // 天牛不渲染温湿度图表（已通过模板条件控制）
}

// 【修改9】渲染昆虫设备图表（支持多标签动态对比）
const renderInsectCharts = () => {
  if (!labelCompareChartRef.value) return

  // 销毁旧实例
  if (labelCompareChartInstance) {
    labelCompareChartInstance.dispose()
    labelCompareChartInstance = null
  }
  if (labelTrendChartInstance) {
    labelTrendChartInstance.dispose()
    labelTrendChartInstance = null
  }

  // 1. 标签对比柱状图（所有昆虫设备都显示，显示所有发现的标签）
  labelCompareChartInstance = echarts.init(labelCompareChartRef.value)
  
  const deviceNames = insectTableData.value.map(d => d.name)
  // 使用动态发现的标签，如果没有则使用选中的标签
  const labelsToShow = tableLabels.value.length > 0 ? tableLabels.value : selectedLabels.value
  
  const series = labelsToShow.map((label, index) => ({
    name: label,
    type: 'bar',
    data: insectTableData.value.map(d => d[label] || 0),
    itemStyle: {
      color: ['#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de', '#3ba272', '#fc8452', '#9a60b4'][index % 8]
    }
  }))

  const compareOption = {
    title: { text: '各设备虫类识别数量分布', left: 'center', subtext: `共 ${labelsToShow.length} 种虫类` },
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    legend: { bottom: 0, data: labelsToShow, type: 'scroll' },
    grid: { left: '3%', right: '4%', bottom: '15%', containLabel: true },
    xAxis: { type: 'category', data: deviceNames },
    yAxis: { type: 'value', name: '识别数量(个)' },
    series: series
  }

  labelCompareChartInstance.setOption(compareOption)

  // 2. 标签趋势折线图（支持多标签对比）
  if (isInsectDevice.value && labelTrendChartRef.value && compareData.value.length > 0) {
    labelTrendChartInstance = echarts.init(labelTrendChartRef.value)
    
    const isSingleDevice = selectedDevices.value.length === 1
    
    if (isSingleDevice) {
      // 【单设备多标签】模式：X轴日期，每条线是一个标签
      const allDates = [...new Set(compareData.value.flatMap((d: any) => 
        d.data?.map((i: any) => i.date) || []
      ))].sort()
      
      const seriesData = compareData.value.map((item: any, index: number) => ({
        name: item.label,  // 标签名称作为系列名
        type: 'line',
        data: allDates.map((date: string) => {
          const dataItem = item.data?.find((i: any) => i.date === date)
          return dataItem ? dataItem.count : 0
        }),
        smooth: true,
        itemStyle: {
          color: ['#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de', '#3ba272'][index % 6]
        }
      }))

      const trendOption = {
        title: { 
          text: `${selectedDevices.value[0].device_name} - 多虫类趋势对比`, 
          left: 'center',
          subtext: `对比标签: ${selectedLabels.value.join(', ')}`
        },
        tooltip: { 
          trigger: 'axis',
          formatter: function(params: any) {
            let result = params[0].axisValue + '<br/>'
            params.forEach((param: any) => {
              result += `${param.marker} ${param.seriesName}: ${param.value} 个<br/>`
            })
            return result
          }
        },
        legend: { 
          bottom: 0, 
          data: selectedLabels.value,
          type: 'scroll'
        },
        grid: { left: '3%', right: '4%', bottom: '15%', containLabel: true },
        xAxis: { 
          type: 'category', 
          data: allDates,
          boundaryGap: false
        },
        yAxis: { 
          type: 'value', 
          name: '数量(个)',
          minInterval: 1
        },
        series: seriesData
      }

      labelTrendChartInstance.setOption(trendOption)
      
    } else {
      // 【多设备单标签】模式：X轴日期，每条线是一个设备
      const targetLabel = selectedLabels.value[0] || '标签'
      const allDates = [...new Set(compareData.value.flatMap((d: any) => 
        d.data?.map((i: any) => i.date) || []
      ))].sort()
      
      const seriesData = compareData.value.map((item: any, index: number) => ({
        name: item.device.device_name,
        type: 'line',
        data: allDates.map((date: string) => {
          const dataItem = item.data?.find((i: any) => i.date === date)
          return dataItem ? dataItem.count : 0
        }),
        smooth: true,
        itemStyle: {
          color: ['#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de'][index % 5]
        }
      }))

      const trendOption = {
        title: { 
          text: `设备趋势对比 - ${targetLabel}`, 
          left: 'center',
          subtext: `对比设备: ${selectedDevices.value.map(d => d.device_name).join(', ')}`
        },
        tooltip: { 
          trigger: 'axis',
          formatter: function(params: any) {
            let result = params[0].axisValue + '<br/>'
            params.forEach((param: any) => {
              result += `${param.marker} ${param.seriesName}: ${param.value} 个<br/>`
            })
            return result
          }
        },
        legend: { 
          bottom: 0, 
          data: selectedDevices.value.map(d => d.device_name),
          type: 'scroll'
        },
        grid: { left: '3%', right: '4%', bottom: '15%', containLabel: true },
        xAxis: { 
          type: 'category', 
          data: allDates,
          boundaryGap: false
        },
        yAxis: { 
          type: 'value', 
          name: '数量(个)',
          minInterval: 1
        },
        series: seriesData
      }

      labelTrendChartInstance.setOption(trendOption)
    }
  }
}

// 渲染气象设备图表
const renderWeatherCharts = () => {
  if (!tempChartRef.value || !humChartRef.value) return

  tempChartInstance = echarts.init(tempChartRef.value)
  humChartInstance = echarts.init(humChartRef.value)

  const xAxisData = compareData.value.map((item: any) => item.name)
  
  const tempOption = {
    title: { text: '平均温度对比', left: 'center' },
    tooltip: { trigger: 'axis', formatter: '{b}<br/>温度: {c}°C' },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: { type: 'category', data: xAxisData, axisLabel: { rotate: 30 } },
    yAxis: { type: 'value', name: '温度(°C)' },
    series: [{
      type: 'bar',
      data: compareData.value.map((item: any) => parseFloat(item.temperature) || 0),
      itemStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: '#ff6b6b' },
          { offset: 1, color: '#ff8e8e' }
        ])
      },
      label: { show: true, position: 'top', formatter: '{c}°C' }
    }]
  }

  const humOption = {
    title: { text: '平均湿度对比', left: 'center' },
    tooltip: { trigger: 'axis', formatter: '{b}<br/>湿度: {c}%' },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: { type: 'category', data: xAxisData, axisLabel: { rotate: 30 } },
    yAxis: { type: 'value', name: '湿度(%)' },
    series: [{
      type: 'bar',
      data: compareData.value.map((item: any) => parseFloat(item.humidity) || 0),
      itemStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: '#4d96ff' },
          { offset: 1, color: '#6ab0ff' }
        ])
      },
      label: { show: true, position: 'top', formatter: '{c}%' }
    }]
  }

  tempChartInstance.setOption(tempOption)
  humChartInstance.setOption(humOption)
}

// 导出数据
const handleExport = () => {
  if (isInsectDevice.value && insectTableData.value.length === 0) {
    ElMessage.warning('暂无数据可导出')
    return
  }
  if (!isInsectDevice.value && weatherTableData.value.length === 0) {
    ElMessage.warning('暂无数据可导出')
    return
  }

  let csvContent = ''
  
  if (isInsectDevice.value) {
    // 导出昆虫数据
    const headers = ['设备名称', '设备编码', ...dynamicTableLabels.value, '识别总数']
    const rows = insectTableData.value.map(row => [
      row.name,
      row.device_code,
      ...dynamicTableLabels.value.map(label => row[label] || 0),
      row.total
    ])
    csvContent = [headers, ...rows].map(row => row.join(',')).join('\n')
  } else {
    // 导出气象数据
    const headers = ['设备名称', '检测时间', '温度(°C)', '湿度(%)', '风速(m/s)', '降雨量(mm)']
    const rows = weatherTableData.value.map(row => [
      row.name,
      row.time,
      row.temperature,
      row.humidity,
      row.wind_speed,
      row.rainfall
    ])
    csvContent = [headers, ...rows].map(row => row.join(',')).join('\n')
  }

  const blob = new Blob(['\ufeff' + csvContent], { type: 'text/csv;charset=utf-8;' })
  const link = document.createElement('a')
  link.href = URL.createObjectURL(blob)
  link.download = `设备对比数据_${getDeviceTypeName(selectedDeviceType.value!)}_${new Date().toLocaleDateString('zh-CN')}.csv`
  link.click()
  
  ElMessage.success('数据导出成功')
}

// 组件挂载
onMounted(() => {
  console.log('📊 设备对比分析页面挂载')
  loadDeviceList()
})

// 组件卸载
onUnmounted(() => {
  labelCompareChartInstance && labelCompareChartInstance.dispose()
  labelTrendChartInstance && labelTrendChartInstance.dispose()
  tempChartInstance && tempChartInstance.dispose()
  humChartInstance && humChartInstance.dispose()
})
</script>

<style scoped lang="scss">
.device-compare-container {
  padding: 20px;
  max-width: 1600px;
  margin: 0 auto;

  .control-card {
    margin-bottom: 20px;

    .header-with-tag {
      display: flex;
      justify-content: space-between;
      align-items: center;
      
      h2 {
        margin: 0;
      }
    }

    .control-bar {
      display: flex;
      flex-wrap: wrap;
      gap: 20px;
      align-items: flex-start;

      .control-item {
        display: flex;
        flex-direction: column;
        gap: 8px;

        .label {
          font-weight: 500;
          color: #303133;
          font-size: 14px;
          
          .el-icon {
            margin-left: 4px;
            color: #909399;
            cursor: help;
          }
        }
      }

      .control-actions {
        display: flex;
        gap: 10px;
        margin-left: auto;
        margin-top: 24px;
      }
    }
  }

  .charts-section {
    margin-bottom: 20px;
    
    .chart-card {
      .chart-header {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 16px;
        color: #303133;

        .unit {
          font-size: 12px;
          color: #909399;
          margin-left: 4px;
        }
      }

      .chart-container {
        height: 400px;
        width: 100%;
      }
    }
  }

  .table-card {
    .table-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      
      h3 {
        margin: 0;
        font-size: 16px;
        color: #303133;
      }
    }
  }

  .empty-state {
    padding: 60px 0;
  }
}

@media (max-width: 768px) {
  .control-bar {
    flex-direction: column !important;
    
    .control-actions {
      margin-left: 0 !important;
      width: 100%;
      justify-content: stretch;
      
      .el-button {
        flex: 1;
      }
    }
  }
  
  .charts-section {
    .el-col {
      margin-bottom: 20px;
    }
  }
}
</style>