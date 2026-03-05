<template>
  <div class="device-management">
    <!-- 头部区域 -->
    <header class="header">
      <div class="logo-section">
        <div class="logo-text">
          <h1>白蛾设备监控</h1>
          <p>监测设备运行状态与数据</p>
        </div>
      </div>
      
      <!-- 统计卡片 -->
      <div class="stats-container">
        <div class="stat-card">
          <h3>{{ totalDevices }}</h3>
          <p>总设备数</p>
        </div>
        <div class="stat-card warning" v-if="alertStats.total > 0">
          <h3>{{ alertStats.total }}</h3>
          <p>设备异常</p>
        </div>
      </div>
    </header>
    
    <!-- 主要内容区 -->
    <main class="main-content">
      <!-- 搜索栏 -->
      <div class="search-bar">
        <el-input
          v-model="searchQuery"
          placeholder="搜索设备名称或编码..."
          prefix-icon="Search"
          clearable
          @input="handleSearch"
          class="search-input"
        />
      </div>

      <!-- 加载状态 -->
      <div v-if="loading" class="loading-state">
        <el-icon class="loading-icon"><Loading /></el-icon>
        <p>正在加载设备数据...</p>
      </div>

      <!-- 错误提示 -->
      <el-alert
        v-else-if="error.visible"
        :title="error.title"
        :description="error.message"
        type="error"
        show-icon
        :closable="false"
        class="error-alert"
      />

      <!-- 设备网格 -->
      <div v-else class="device-grid">
        <div 
          v-for="device in paginatedDevices" 
          :key="device.device_id" 
          class="device-card"
          :class="{ 'has-alert': device.alertStatus?.has_alert }"
        >
          <!-- 状态指示灯（左上角） -->
          <div class="status-lights">
            <el-tooltip content="诱芯状态：绿色正常，红色已过期" placement="top">
              <div class="light" :class="{ 
                'light-red': device.alertStatus?.lure_status?.is_expired,
                'light-green': !device.alertStatus?.lure_status?.is_expired 
              }">
                <span class="light-label">芯</span>
              </div>
            </el-tooltip>
            <el-tooltip content="捕捉警报：绿色正常，红色超出阈值" placement="top">
              <div class="light" :class="{ 
                'light-red': device.alertStatus?.capture_alert?.is_alert,
                'light-green': !device.alertStatus?.capture_alert?.is_alert 
              }">
                <span class="light-label">警</span>
              </div>
            </el-tooltip>
          </div>

          <!-- 设置按钮（右上角） -->
          <div class="settings-btn" @click.stop="openSettings(device)">
            <el-icon><Setting /></el-icon>
          </div>
          
          <!-- 设备图片与状态 -->
          <div class="device-header" @click="goToDeviceDetail(device.device_id)">
            <div class="device-image-wrapper">
              <img 
                :src="deviceImage(device)" 
                :alt="device.device_name"
                class="device-img"
                @error="handleImageError($event, device)"
              />
            </div>
          </div>
          
          <!-- 设备基本信息 -->
          <div class="device-info" @click="goToDeviceDetail(device.device_id)">
            <h3 class="device-name">{{ device.device_name }}</h3>
            <div class="info-row">
              <i class="icon-type"></i>
              <span>白蛾设备</span>
            </div>
            <div class="info-row">
              <i class="icon-location"></i>
              <span class="location-text">{{ device.path }}</span>
            </div>
          </div>
          
          <!-- 设备状态详情 -->
<!-- 设备状态详情 -->
<div class="device-status-details" @click="goToDeviceDetail(device.device_id)">
  <div class="detail-row">
    <span class="label">设备ID:</span>
    <span class="value device-id">{{ device.device_id }}</span>
  </div>
  <div class="detail-row" v-if="device.device_code">
    <span class="label">设备编码:</span>
    <span class="value device-code">{{ device.device_code }}</span>
  </div>
  
  <!-- 【新增】诱芯状态显示 -->
  <div class="lure-status-section" v-if="device.alertStatus?.config_exists">
    <div class="lure-header">
      <span class="lure-title">诱芯状态</span>
      <el-tag 
        size="small" 
        :type="getLureTagType(device.alertStatus?.lure_status)"
        effect="dark"
      >
        {{ getLureStatusText(device.alertStatus?.lure_status) }}
      </el-tag>
    </div>
    
    <!-- 进度条显示 -->
    <div class="lure-progress-wrapper">
      <el-progress 
        :percentage="getLureProgress(device.alertStatus?.lure_status)" 
        :status="getLureProgressStatus(device.alertStatus?.lure_status)"
        :stroke-width="8"
        :show-text="false"
      />
      <div class="lure-days-text">
        <span class="days-number" :class="{ 'expired': device.alertStatus?.lure_status?.is_expired }">
          {{ device.alertStatus?.lure_status?.remaining_days }}
        </span>
        <span class="days-unit">天</span>
        <span class="days-total">/ {{ device.alertStatus?.lure_valid_days }}天</span>
      </div>
    </div>
    
    <!-- 过期警告 -->
    <div class="lure-warning" v-if="device.alertStatus?.lure_status?.is_expired">
      <el-icon><WarningFilled /></el-icon>
      <span>诱芯已过期，请及时更换！</span>
    </div>
    <div class="lure-warning urgent" v-else-if="device.alertStatus?.lure_status?.remaining_days <= 7">
      <el-icon><Warning /></el-icon>
      <span>诱芯即将过期，请准备更换</span>
    </div>
  </div>
  
  <!-- 未配置诱芯时显示 -->
  <div class="lure-not-configured" v-else>
    <el-tag size="small" type="info" effect="plain">
      <el-icon><InfoFilled /></el-icon>
      <span>未配置诱芯监控</span>
    </el-tag>
  </div>
  
  <!-- 今日捕捉数量 -->
  <div class="capture-status" v-if="device.alertStatus?.capture_alert">
    <div class="capture-row">
      <span class="label">今日捕捉:</span>
      <span class="value" :class="{ 'danger-text': device.alertStatus?.capture_alert?.is_alert }">
        {{ device.alertStatus?.capture_alert?.today_count }} 
        <span class="threshold">/ {{ device.alertStatus?.capture_alert?.threshold }}</span>
      </span>
    </div>
    <!-- 超标警告 -->
    <div class="capture-warning" v-if="device.alertStatus?.capture_alert?.is_alert">
      <el-icon><WarningFilled /></el-icon>
      <span>今日捕捉量超标！</span>
    </div>
  </div>
</div>

          <!-- 安装信息展示 -->
          <div class="installation-info" v-if="hasInstallationInfo(device)">
            <el-divider content-position="left">
              <el-icon><Tools /></el-icon>
              <span class="divider-text">安装信息</span>
            </el-divider>
            <div class="install-details">
              <div class="install-item" v-if="device.installation_info?.install_time">
                <el-icon><Calendar /></el-icon>
                <span class="install-label">安装时间:</span>
                <span class="install-value">{{ formatDateTime(device.installation_info.install_time) }}</span>
              </div>
              <div class="install-item" v-if="device.installation_info?.installer">
                <el-icon><User /></el-icon>
                <span class="install-label">安装人员:</span>
                <span class="install-value">{{ device.installation_info.installer }}</span>
              </div>
              <div class="install-item" v-if="device.installation_info?.install_location">
                <el-icon><OfficeBuilding /></el-icon>
                <span class="install-label">安装地点:</span>
                <span class="install-value">{{ device.installation_info.install_location }}</span>
              </div>
              <div class="install-item" v-if="device.installation_info?.maintenance_date">
                <el-icon><Timer /></el-icon>
                <span class="install-label">维护日期:</span>
                <span class="install-value">{{ formatDateTime(device.installation_info.maintenance_date) }}</span>
              </div>
            </div>
          </div>
          <div v-else class="no-install-info">
            <el-tag size="small" type="info" effect="plain">暂无安装信息</el-tag>
          </div>
          
          <!-- 设备底部 -->
          <div class="device-footer"></div>
        </div>
      </div>
      
      <!-- 分页组件 -->
      <div v-if="!loading && filteredDevices.length > 0" class="pagination-wrapper">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[8, 12, 24, 48]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
          background
        />
      </div>
      
      <!-- 空状态 -->
      <div v-if="!loading && filteredDevices.length === 0" class="empty-state">
        <el-empty :description="searchQuery ? '未找到匹配的设备' : '暂无白蛾设备数据'">
          <template #default>
            <p class="empty-tip">{{ searchQuery ? '请尝试其他关键词' : '当前用户暂无白蛾设备权限，请联系管理员' }}</p>
          </template>
        </el-empty>
      </div>
    </main>

    <!-- 监控配置弹窗 -->
    <el-dialog
      v-model="settingsDialogVisible"
      title="设备监控设置"
      width="500px"
      :close-on-click-modal="false"
      class="settings-dialog"
    >
      <div v-if="currentDevice" class="settings-content">
        <div class="device-info-header">
          <h3>{{ currentDevice.device_name }}</h3>
          <p>设备编码: {{ currentDevice.device_code }}</p>
        </div>

        <el-form :model="settingsForm" label-width="120px" class="settings-form">
          <!-- 诱芯设置 -->
          <el-divider content-position="left">诱芯设置</el-divider>
          
          <el-form-item label="安装日期">
            <el-date-picker
              v-model="settingsForm.lure_install_date"
              type="date"
              placeholder="选择诱芯安装日期"
              value-format="YYYY-MM-DD"
              style="width: 100%"
            />
          </el-form-item>

          <el-form-item label="持续天数">
            <el-input-number 
              v-model="settingsForm.lure_valid_days" 
              :min="1" 
              :max="365"
              style="width: 100%"
            />
            <span class="form-tip">诱芯有效期，到期后自动警报</span>
          </el-form-item>

          <el-form-item label="剩余时间" v-if="settingsForm.lure_install_date">
            <div class="remaining-time" :class="{ 'expired': remainingDays <= 0, 'warning': remainingDays > 0 && remainingDays <= 7 }">
              <el-icon v-if="remainingDays <= 0" class="time-icon"><WarningFilled /></el-icon>
              <el-icon v-else class="time-icon"><Timer /></el-icon>
              <span class="time-text">
                {{ remainingDays > 0 ? `剩余 ${remainingDays} 天` : `已过期 ${Math.abs(remainingDays)} 天` }}
              </span>
            </div>
          </el-form-item>

          <!-- 警报设置 -->
          <el-divider content-position="left">警报设置</el-divider>
          
          <el-form-item label="预警阈值">
            <el-input-number 
              v-model="settingsForm.alert_threshold" 
              :min="1" 
              :max="9999"
              style="width: 100%"
            />
            <span class="form-tip">当日捕捉数量超过此值触发警报</span>
          </el-form-item>

          <el-form-item label="启用警报">
            <el-switch v-model="settingsForm.alert_enabled" />
          </el-form-item>

          <!-- 当前状态预览 -->
          <el-divider content-position="left">当前状态</el-divider>
          <div class="current-status">
            <div class="status-item">
              <span class="status-label">今日捕捉:</span>
              <span class="status-value" :class="{ 'danger': currentDevice.alertStatus?.capture_alert?.is_alert }">
                {{ currentDevice.alertStatus?.capture_alert?.today_count || 0 }} 只
              </span>
            </div>
            <div class="status-item">
              <span class="status-label">警报状态:</span>
              <el-tag :type="currentDevice.alertStatus?.has_alert ? 'danger' : 'success'" size="small">
                {{ currentDevice.alertStatus?.has_alert ? '异常' : '正常' }}
              </el-tag>
            </div>
          </div>
        </el-form>
      </div>

      <template #footer>
        <div class="dialog-footer">
          <el-button @click="settingsDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="saveSettings" :loading="saving">
            保存设置
          </el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { 
  Loading, Tools, Calendar, User, OfficeBuilding, Timer, 
  Search, Setting, WarningFilled 
} from '@element-plus/icons-vue'
import { generalDeviceAPI } from '@/api/generalDevice'

import defaultImage from '@/assets/photos/Tndevice.png'


// 设备数据
const devices = ref<any[]>([])
const loading = ref(true)
const error = ref({
  visible: false,
  title: '',
  message: ''
})
const autoRefreshTimer = ref<number | null>(null)

// 搜索和分页
const searchQuery = ref('')
const currentPage = ref(1)
const pageSize = ref(8)

// 设置弹窗
const settingsDialogVisible = ref(false)
const currentDevice = ref<any>(null)
const saving = ref(false)
const settingsForm = ref({
  lure_install_date: '',
  lure_valid_days: 30,
  alert_threshold: 100,
  alert_enabled: true
})

// 诱芯状态相关工具函数
const getLureTagType = (lureStatus: any): string => {
  if (!lureStatus) return 'info'
  if (lureStatus.is_expired) return 'danger'
  if (lureStatus.remaining_days <= 7) return 'warning'
  return 'success'
}

const getLureStatusText = (lureStatus: any): string => {
  if (!lureStatus) return '未知'
  if (lureStatus.is_expired) return '已过期'
  if (lureStatus.remaining_days <= 7) return '即将过期'
  return '正常'
}

const getLureProgress = (lureStatus: any): number => {
  if (!lureStatus || !lureStatus.valid_days) return 0
  const used = lureStatus.valid_days - lureStatus.remaining_days
  if (used < 0) return 0  // 已过期显示0%
  if (used > lureStatus.valid_days) return 100
  return Math.round((used / lureStatus.valid_days) * 100)
}

const getLureProgressStatus = (lureStatus: any): string => {
  if (!lureStatus) return ''
  if (lureStatus.is_expired) return 'exception'
  if (lureStatus.remaining_days <= 7) return 'warning'
  return 'success'
}

// 计算剩余天数
const remainingDays = computed(() => {
  if (!settingsForm.value.lure_install_date) return 0
  const install = new Date(settingsForm.value.lure_install_date)
  const today = new Date()
  const diffTime = today.getTime() - install.getTime()
  const diffDays = Math.floor(diffTime / (1000 * 60 * 60 * 24))
  return settingsForm.value.lure_valid_days - diffDays
})

// 创建路由实例
const router = useRouter()

// 只显示白蛾设备
const feDevices = computed(() => {
  return devices.value.filter(d => d.device_type === 'fe')
})

// 搜索过滤
const filteredDevices = computed(() => {
  if (!searchQuery.value) return feDevices.value
  const query = searchQuery.value.toLowerCase()
  return feDevices.value.filter(d => 
    d.device_name?.toLowerCase().includes(query) || 
    d.device_code?.toLowerCase().includes(query)
  )
})

// 分页数据
const paginatedDevices = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return filteredDevices.value.slice(start, end)
})

const total = computed(() => filteredDevices.value.length)

// 统计信息
const totalDevices = computed(() => feDevices.value.length)

// 警报统计
const alertStats = computed(() => {
  const total = feDevices.value.filter(d => d.alertStatus?.has_alert).length
  return { total }
})

// 搜索处理
const handleSearch = () => {
  currentPage.value = 1
}

// 分页处理
const handleSizeChange = (val: number) => {
  pageSize.value = val
  currentPage.value = 1
}

const handleCurrentChange = (val: number) => {
  currentPage.value = val
  document.querySelector('.main-content')?.scrollIntoView({ behavior: 'smooth' })
}

// 格式化日期时间
const formatDateTime = (datetime: string): string => {
  if (!datetime) return '--'
  const date = new Date(datetime)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

// 检查是否有安装信息
const hasInstallationInfo = (device: any): boolean => {
  if (!device.installation_info) return false
  const info = device.installation_info
  return !!(info.install_time || info.installer || info.install_location || info.maintenance_date)
}

// 加载设备安装信息
const loadInstallationInfo = async (deviceCode: string) => {
  try {
    const response = await generalDeviceAPI.getDeviceInstallationInfo(deviceCode)
    if (response.code === 0 && response.data) {
      return response.data
    }
    return null
  } catch (error) {
    console.warn(`获取设备 ${deviceCode} 安装信息失败:`, error)
    return null
  }
}

// 加载设备监控状态
const loadDeviceAlertStatus = async (device: any) => {
  try {
    const deviceType = 'fe' // tn 文件中改为 'tn'
    const response = await generalDeviceAPI.getDeviceAlertStatus(device.device_id, deviceType)
    if (response.code === 0) {
      return response.data
    }
    return null
  } catch (error) {
    console.warn(`获取设备 ${device.device_id} 监控状态失败:`, error)
    return null
  }
}

// 打开设置弹窗
const openSettings = async (device: any) => {
  currentDevice.value = device
  settingsDialogVisible.value = true
  
  // 初始化表单
  if (device.alertStatus?.config_exists) {
    const lureStatus = device.alertStatus.lure_status
    settingsForm.value = {
      lure_install_date: lureStatus?.install_date ? lureStatus.install_date.split('T')[0] : '',
      lure_valid_days: lureStatus?.valid_days || 30,
      alert_threshold: device.alertStatus.capture_alert?.threshold || 100,
      alert_enabled: device.alertStatus.alert_enabled
    }
  } else {
    // 默认配置
    settingsForm.value = {
      lure_install_date: '',
      lure_valid_days: 30,
      alert_threshold: 100,
      alert_enabled: true
    }
  }
}


// 保存设置
const saveSettings = async () => {
  if (!currentDevice.value) return
  
  saving.value = true
  try {
    const response = await generalDeviceAPI.saveMonitorConfig({
      device_id: currentDevice.value.device_id,
      device_type: 'fe',  // 飞蛾设备（唯一区别）
      lure_install_date: settingsForm.value.lure_install_date,
      lure_valid_days: settingsForm.value.lure_valid_days,
      alert_threshold: settingsForm.value.alert_threshold,
      alert_enabled: settingsForm.value.alert_enabled
    })
    
    if (response.code === 0) {
      ElMessage.success('设置保存成功')
      settingsDialogVisible.value = false
      // 刷新该设备的监控状态
      await refreshDeviceStatus(currentDevice.value)
    } else {
      ElMessage.error(response.msg || '保存失败')
    }
  } catch (error: any) {
    console.error('保存设置失败:', error)
    ElMessage.error(error.response?.data?.detail || '保存设置失败，请检查网络')
  } finally {
    saving.value = false
  }
}

// 刷新单个设备状态
const refreshDeviceStatus = async (device: any) => {
  const alertStatus = await loadDeviceAlertStatus(device)
  if (alertStatus) {
    device.alertStatus = alertStatus
  }
}

// 设备图片
const deviceImage = (device: any) => {
  return defaultImage
}

// 图片错误处理
const handleImageError = (event: Event, device: any) => {
  const imgElement = event.target as HTMLImageElement
  imgElement.src = defaultImage
}

// 跳转至设备详情页
const goToDeviceDetail = (deviceId: string) => {
  router.push(`/home/Fe/${deviceId}`)
}

// 加载设备数据
const loadDevices = async () => {
  loading.value = true
  error.value.visible = false
  
  try {
    console.log('=== 开始加载白蛾设备数据 ===')
    
    const response = await generalDeviceAPI.getDevicesListTree()
    const rawData = response.data
    
    console.log('后端原始响应:', rawData)
    
    // 扁平化提取白蛾设备
    const flatDevices: any[] = []
    
    const traverseNodes = (obj: any, parentPath: string = '') => {
      Object.entries(obj).forEach(([key, node]: [string, any]) => {
        const currentPath = parentPath ? `${parentPath}/${key}` : key
        
        // 检查是否有device字段，且device中有fe_device数组
        if (node?.device?.fe_device && Array.isArray(node.device.fe_device)) {
          console.log(`在节点 ${currentPath} 找到 ${node.device.fe_device.length} 个白蛾设备`)
          
          node.device.fe_device.forEach((device: any) => {
            flatDevices.push({
              device_id: device.id,
              device_code: device.code,
              device_name: device.name,
              device_type: 'fe',
              path: currentPath,
              map_node_id: node.ID,
              from_device_table: 'fe_device',
              installation_info: null,
              alertStatus: null
            })
          })
        }
        
        // 递归遍历children
        if (node?.children && typeof node.children === 'object') {
          traverseNodes(node.children, currentPath)
        }
      })
    }
    
    traverseNodes(rawData)
    
    console.log('提取的白蛾设备列表:', flatDevices)
    devices.value = flatDevices

    // 并行加载所有设备的安装信息和监控状态
    if (flatDevices.length > 0) {
      console.log('开始加载设备附加信息...')
      const infoPromises = flatDevices.map(async (device) => {
        const [installInfo, alertStatus] = await Promise.all([
          loadInstallationInfo(device.device_code),
          loadDeviceAlertStatus(device)
        ])
        if (installInfo) {
          device.installation_info = installInfo
        }
        if (alertStatus) {
          device.alertStatus = alertStatus
        }
      })
      await Promise.all(infoPromises)
      console.log('附加信息加载完成')
    }
    
    if (flatDevices.length === 0) {
      ElMessage.info('未找到白蛾设备数据')
    }
  } catch (err: any) {
    console.error('加载异常:', err)
    error.value.visible = true
    error.value.title = '加载设备失败'
    error.value.message = err.message || '网络异常'
    ElMessage.error(error.value.message)
  } finally {
    loading.value = false
  }
}

// 生命周期
onMounted(() => {
  loadDevices()
  
  // 启动自动刷新（每30秒）
  autoRefreshTimer.value = window.setInterval(() => {
    loadDevices()
  }, 30000)
})

onUnmounted(() => {
  if (autoRefreshTimer.value) {
    clearInterval(autoRefreshTimer.value)
  }
})
</script>

<style scoped lang="scss">
.device-management {
  width: 100%;
  min-height: 100vh;
  padding: 20px;
  box-sizing: border-box;
  background-color: #f5f3f3;
  font-family: 'Helvetica Neue', Arial, sans-serif;
  max-width: 1400px;
  margin: 0 auto;

  .header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 20px 0;
    margin-bottom: 20px;
    border-bottom: 1px solid #e1e4e8;
    flex-wrap: wrap;
    gap: 20px;
  }

  .logo-section {
    flex: 1;
    min-width: 280px;

    .logo-text {
      h1 {
        font-size: 24px;
        color: #2d3748;
        margin: 0 0 8px 0;
        font-weight: 600;
      }

      p {
        font-size: 14px;
        color: #718096;
        margin: 0;
      }
    }
  }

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

    &:hover {
      transform: translateY(-3px);
    }

    h3 {
      font-size: 24px;
      margin: 0 0 5px 0;
      font-weight: 700;
      color: #2d3748;
    }

    p {
      font-size: 13px;
      color: #718096;
      margin: 0;
    }

    &.warning {
      h3 {
        color: #dd6b20;
      }
      border: 1px solid #fbd38d;
    }

    &.online h3 {
      color: #38a169;
    }

    &.offline h3 {
      color: #e53e3e;
    }
  }

  .main-content {
    width: 100%;

    .search-bar {
      margin-bottom: 20px;
      
      .search-input {
        max-width: 400px;
        
        :deep(.el-input__inner) {
          border-radius: 20px;
          padding-left: 35px;
        }
      }
    }

    .loading-state {
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      padding: 100px;

      .loading-icon {
        font-size: 48px;
        color: #4299e1;
        animation: spin 1s linear infinite;
        margin-bottom: 20px;
      }

      p {
        color: #718096;
        font-size: 16px;
      }

      @keyframes spin {
        to { transform: rotate(360deg); }
      }
    }

    .error-alert {
      margin: 20px 0;
      max-width: 800px;
    }

    .device-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
      gap: 24px;
      margin-bottom: 30px;
    }

    .device-card {
      background: white;
      border-radius: 12px;
      overflow: hidden;
      box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
      transition: all 0.3s ease;
      cursor: pointer;
      display: flex;
      flex-direction: column;
      position: relative;

      &:hover {
        transform: translateY(-6px);
        box-shadow: 0 10px 15px rgba(0, 0, 0, 0.1);
      }

      &.has-alert {
        border: 2px solid #fc8181;
        box-shadow: 0 4px 12px rgba(245, 101, 101, 0.2);
      }

      // 状态指示灯样式
      .status-lights {
        position: absolute;
        top: 12px;
        left: 12px;
        display: flex;
        gap: 8px;
        z-index: 10;

        .light {
          width: 24px;
          height: 24px;
          border-radius: 50%;
          display: flex;
          align-items: center;
          justify-content: center;
          box-shadow: 0 2px 4px rgba(0,0,0,0.2);
          transition: all 0.3s ease;
          border: 2px solid white;

          &.light-green {
            background: linear-gradient(135deg, #48bb78 0%, #38a169 100%);
            box-shadow: 0 0 8px rgba(72, 187, 120, 0.6);
          }

          &.light-red {
            background: linear-gradient(135deg, #f56565 0%, #e53e3e 100%);
            box-shadow: 0 0 8px rgba(245, 101, 101, 0.8);
            animation: pulse 2s infinite;
          }

          .light-label {
            color: white;
            font-size: 10px;
            font-weight: bold;
          }
        }

        @keyframes pulse {
          0%, 100% { opacity: 1; }
          50% { opacity: 0.6; }
        }
      }

      // 设置按钮样式
      .settings-btn {
        position: absolute;
        top: 12px;
        right: 12px;
        width: 32px;
        height: 32px;
        background: rgba(255, 255, 255, 0.9);
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        cursor: pointer;
        z-index: 10;
        transition: all 0.3s ease;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);

        &:hover {
          background: #4299e1;
          color: white;
          transform: rotate(30deg);
        }

        .el-icon {
          font-size: 16px;
        }
      }

      .device-header {
        height: 180px;
        width: 100%;
        position: relative;
        overflow: hidden;

        .device-image-wrapper {
          width: 100%;
          height: 100%;
          position: relative;

          .device-img {
            width: 100%;
            height: 100%;
            object-fit: cover;
            transition: transform 0.5s ease;
          }

          &:hover .device-img {
            transform: scale(1.05);
          }
        }
      }

      .device-info {
        padding: 16px;
        border-bottom: 1px solid #f0f0f0;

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

          &:last-child {
            margin-bottom: 0;
          }

          i {
            width: 16px;
            height: 16px;
            color: #667eea;
          }
        }
      }

      .device-status-details {
        padding: 16px;
        background-color: #f8f9fa;
        border-bottom: 1px solid #f0f0f0;

        .detail-row {
          display: flex;
          justify-content: space-between;
          font-size: 13px;
          margin-bottom: 8px;

          &:last-child {
            margin-bottom: 0;
          }

          .label {
            color: #718096;
          }

          .value {
            font-weight: 500;

            &.online {
              color: #38a169;
            }

            &.offline {
              color: #e53e3e;
            }

            &.warning {
              color: #dd6b20;
            }

            &.device-id {
              font-family: 'Courier New', monospace;
              font-size: 11px;
              color: #4299e1;
            }

            &.device-code {
              font-family: 'Courier New', monospace;
              color: #667eea;
            }

            &.warning-text {
              color: #dd6b20;
              font-weight: 600;
            }

            &.danger-text {
              color: #e53e3e;
              font-weight: 600;
            }
          }

          &.alert-row {
            background: rgba(66, 153, 225, 0.05);
            padding: 4px 8px;
            border-radius: 4px;
            margin-bottom: 6px;
          }
        }
      }

      .installation-info {
        padding: 0 16px;
        background-color: #fafbfc;
        
        .el-divider {
          margin: 12px 0;
          
          .divider-text {
            font-size: 12px;
            color: #606266;
            margin-left: 4px;
          }
        }

        .install-details {
          padding-bottom: 12px;
          
          .install-item {
            display: flex;
            align-items: center;
            gap: 6px;
            font-size: 12px;
            margin-bottom: 6px;
            color: #4a5568;
            
            &:last-child {
              margin-bottom: 0;
            }
            
            .el-icon {
              font-size: 14px;
              color: #909399;
            }
            
            .install-label {
              color: #718096;
              white-space: nowrap;
            }
            
            .install-value {
              color: #2d3748;
              font-weight: 500;
              overflow: hidden;
              text-overflow: ellipsis;
              white-space: nowrap;
            }
          }
        }
      }

      .no-install-info {
        padding: 8px 16px;
        background-color: #fafbfc;
        text-align: center;
      }

      .device-footer {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 16px;
        background-color: #f8f9fa;
        margin-top: auto;

        .device-path {
          flex: 1;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
          font-size: 12px;
          color: #718096;
        }
      }
    }

    .pagination-wrapper {
      display: flex;
      justify-content: center;
      padding: 20px 0;
      
      :deep(.el-pagination) {
        .el-pagination__total {
          color: #606266;
        }
      }
    }

    .empty-state {
      text-align: center;
      padding: 60px 20px;
      color: #718096;

      .empty-tip {
        margin-top: 16px;
        font-size: 14px;
      }
    }
  }

  // 设置弹窗样式
  :deep(.settings-dialog) {
    .el-dialog__header {
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      color: white;
      padding: 20px;
      margin-right: 0;
      
      .el-dialog__title {
        color: white;
        font-weight: 600;
      }
      
      .el-dialog__headerbtn .el-dialog__close {
        color: white;
      }
    }

    .settings-content {
      .device-info-header {
        background: #f7fafc;
        padding: 16px;
        border-radius: 8px;
        margin-bottom: 20px;
        border-left: 4px solid #4299e1;

        h3 {
          margin: 0 0 8px 0;
          color: #2d3748;
          font-size: 18px;
        }

        p {
          margin: 0;
          color: #718096;
          font-size: 14px;
        }
      }

      .settings-form {
        .el-divider {
          margin: 24px 0 16px 0;
          
          .el-divider__text {
            color: #4299e1;
            font-weight: 500;
          }
        }

        .form-tip {
          font-size: 12px;
          color: #a0aec0;
          margin-top: 4px;
          display: block;
        }

        .remaining-time {
          display: flex;
          align-items: center;
          gap: 8px;
          padding: 10px 16px;
          background: #f0fff4;
          border-radius: 6px;
          border: 1px solid #9ae6b4;
          font-weight: 600;
          color: #22543d;

          &.warning {
            background: #fffaf0;
            border-color: #fbd38d;
            color: #c05621;
          }

          &.expired {
            background: #fed7d7;
            border-color: #fc8181;
            color: #c53030;
          }

          .time-icon {
            font-size: 18px;
          }

          .time-text {
            font-size: 14px;
          }
        }

        .current-status {
          background: #f7fafc;
          padding: 16px;
          border-radius: 6px;
          
          .status-item {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 12px;
            
            &:last-child {
              margin-bottom: 0;
            }

            .status-label {
              color: #718096;
              font-size: 14px;
            }

            .status-value {
              font-weight: 600;
              color: #2d3748;

              &.danger {
                color: #e53e3e;
              }
            }
          }
        }
      }
    }

    .dialog-footer {
      display: flex;
      justify-content: flex-end;
      gap: 12px;
    }
  }
}

// 诱芯状态区域
.lure-status-section {
  margin-top: 12px;
  padding: 12px;
  background: linear-gradient(135deg, #f5f7fa 0%, #e4e7ed 100%);
  border-radius: 8px;
  border: 1px solid #ebeef5;
  
  .lure-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
    
    .lure-title {
      font-size: 13px;
      font-weight: 600;
      color: #606266;
    }
  }
  
  .lure-progress-wrapper {
    margin-bottom: 8px;
    
    .el-progress {
      margin-bottom: 4px;
    }
    
    .lure-days-text {
      display: flex;
      align-items: baseline;
      justify-content: flex-end;
      font-size: 12px;
      
      .days-number {
        font-size: 18px;
        font-weight: 700;
        color: #67c23a;
        
        &.expired {
          color: #f56c6c;
        }
      }
      
      .days-unit {
        color: #606266;
        margin-left: 2px;
      }
      
      .days-total {
        color: #909399;
        margin-left: 4px;
      }
    }
  }
  
  .lure-warning {
    display: flex;
    align-items: center;
    gap: 4px;
    font-size: 11px;
    color: #f56c6c;
    font-weight: 500;
    padding: 4px 8px;
    background: #fef0f0;
    border-radius: 4px;
    margin-top: 6px;
    
    &.urgent {
      color: #e6a23c;
      background: #fdf6ec;
    }
    
    .el-icon {
      font-size: 14px;
    }
  }
}

.lure-not-configured {
  margin-top: 12px;
  text-align: center;
  
  .el-tag {
    display: flex;
    align-items: center;
    gap: 4px;
    justify-content: center;
  }
}

// 捕捉状态区域
.capture-status {
  margin-top: 10px;
  padding-top: 10px;
  border-top: 1px dashed #dcdfe6;
  
  .capture-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    
    .value {
      font-weight: 600;
      color: #67c23a;
      
      &.danger-text {
        color: #f56c6c;
      }
      
      .threshold {
        font-size: 11px;
        color: #909399;
        font-weight: normal;
      }
    }
  }
  
  .capture-warning {
    display: flex;
    align-items: center;
    gap: 4px;
    font-size: 11px;
    color: #f56c6c;
    font-weight: 500;
    padding: 4px 8px;
    background: #fef0f0;
    border-radius: 4px;
    margin-top: 6px;
    
    .el-icon {
      font-size: 14px;
    }
  }
}

</style>