<template>
  <div class="device-management">
    <!-- 头部区域 -->
    <header class="header">
      <div class="logo-section">
        <div class="logo-text">
          <h1>测报灯设备监控</h1>
          <p>监测设备运行状态与位置信息</p>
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
          @click="goToDeviceDetail(device.device_id)"
        >
          <!-- 设备头部图片 -->
          <div class="device-header">
            <div class="device-image-wrapper">
              <img 
                :src="deviceImage" 
                :alt="device.device_name"
                class="device-img"
              />
            </div>
          </div>
          
          <!-- 设备基本信息 -->
          <div class="device-info">
            <h3 class="device-name">{{ device.device_name }}</h3>
            <div class="info-row">
              <el-icon><Box /></el-icon>
              <span>测报灯设备</span>
            </div>
            <div class="info-row">
              <el-icon><Location /></el-icon>
              <span class="location-text">{{ device.position || '未设置位置' }}</span>
            </div>
          </div>
          
          <!-- 设备状态详情 -->
          <div class="device-status-details">
            <div class="detail-row">
              <span class="label">设备编码:</span>
              <span class="value device-code">{{ device.device_code }}</span>
            </div>
            <div class="detail-row">
              <span class="label">设备ID:</span>
              <span class="value device-id">{{ device.device_id }}</span>
            </div>
            <div class="detail-row" v-if="device.coordi">
              <span class="label">坐标:</span>
              <span class="value coord">
                {{ formatCoord(device.coordi) }}
              </span>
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
          <div class="device-footer">
            <div class="device-path">
              <el-icon><MapLocation /></el-icon>
              <span>{{ device.path || '未分配节点' }}</span>
            </div>
          </div>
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
        <el-empty :description="searchQuery ? '未找到匹配的设备' : '暂无测报灯设备数据'">
          <template #default>
            <p class="empty-tip">{{ searchQuery ? '请尝试其他关键词' : '当前用户暂无测报灯设备权限，请联系管理员' }}</p>
          </template>
        </el-empty>
      </div>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Loading, Box, Location, MapLocation, Tools, Calendar, User, OfficeBuilding, Timer, Search } from '@element-plus/icons-vue'
import { generalDeviceAPI } from '@/api/generalDevice'
import { adminDeviceAPI } from '@/api/adminDevice'
import defaultYbImage from '@/assets/photos/YbDevice.png'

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

const router = useRouter()

// 只显示测报灯设备
const ybDevices = computed(() => {
  return devices.value.filter(d => d.device_type === 'yb')
})

// 搜索过滤
const filteredDevices = computed(() => {
  if (!searchQuery.value) return ybDevices.value
  const query = searchQuery.value.toLowerCase()
  return ybDevices.value.filter(d => 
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
const totalDevices = computed(() => ybDevices.value.length)
const onlineDevices = computed(() => ybDevices.value.filter(d => d.status === 'on').length)
const offlineDevices = computed(() => ybDevices.value.filter(d => d.status === 'off').length)

// 状态文本映射
const getStatusText = (status: string) => {
  const statusMap = {
    on: '在线',
    off: '离线',
    online: '在线',
    offline: '离线'
  }
  return statusMap[status as keyof typeof statusMap] || '未知'
}

// 设备图片（测报灯使用统一图标）
const deviceImage = defaultYbImage

// 格式化坐标
const formatCoord = (coordi: any): string => {
  if (!coordi) return '无'
  if (typeof coordi === 'string') {
    try {
      const parsed = JSON.parse(coordi)
      return `${parsed.lng?.toFixed(4) || '--'}, ${parsed.lat?.toFixed(4) || '--'}`
    } catch {
      return coordi
    }
  }
  if (typeof coordi === 'object') {
    return `${coordi.lng?.toFixed(4) || '--'}, ${coordi.lat?.toFixed(4) || '--'}`
  }
  return String(coordi)
}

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
    const response = await adminDeviceAPI.getDeviceInstallationInfo(deviceCode)
    if (response.code === 0 && response.data?.data) {
      return response.data.data
    }
    return null
  } catch (error) {
    console.warn(`获取设备 ${deviceCode} 安装信息失败:`, error)
    return null
  }
}

// 跳转至设备详情页
const goToDeviceDetail = (deviceId: string) => {
  router.push(`/home/Yb/${deviceId}`)
}

// 加载设备数据
const loadDevices = async () => {
  loading.value = true
  error.value.visible = false
  
  try {
    console.log('=== 开始加载测报灯设备数据 ===')
    
    // 使用封装好的API，直接获取数据
    const response = await generalDeviceAPI.getDevicesListTree()
    const rawData = response.data  // ✅ 直接取data，不需要.json()
    
    console.log('后端原始响应:', rawData)
    
    // 扁平化提取测报灯设备
    const flatDevices: any[] = []
    
    const traverseNodes = (obj: any, parentPath: string = '') => {
      Object.entries(obj).forEach(([key, node]: [string, any]) => {
        const currentPath = parentPath ? `${parentPath}/${key}` : key
        
        // 提取测报灯设备（yb_device）
        if (node?.device?.yb_device && Array.isArray(node.device.yb_device)) {
          console.log(`在节点 ${currentPath} 找到 ${node.device.yb_device.length} 个测报灯设备`)
          
          node.device.yb_device.forEach((device: any) => {
            flatDevices.push({
              device_id: device.id,
              device_code: device.code || device.device_code,
              device_name: device.name || device.custom_name || '未命名测报灯',
              device_type: 'yb',
              path: currentPath,
              map_node_id: node.ID,
              status: device.status || 'off',
              position: device.position || '',
              coordi: device.coordi,
              from_device_table: 'yb_device',
              installation_info: null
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
    
    console.log('提取的测报灯设备列表:', flatDevices)
    devices.value = flatDevices

    // 并行加载所有设备的安装信息
    if (flatDevices.length > 0) {
      console.log('开始加载设备安装信息...')
      const installPromises = flatDevices.map(async (device) => {
        const info = await loadInstallationInfo(device.device_code)
        if (info) {
          device.installation_info = info
        }
      })
      await Promise.all(installPromises)
      console.log('安装信息加载完成')
    }
    
    if (flatDevices.length === 0) {
      ElMessage.info('未找到测报灯设备数据')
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
      grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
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

      &:hover {
        transform: translateY(-6px);
        box-shadow: 0 10px 15px rgba(0, 0, 0, 0.1);
      }

      .device-header {
        height: 180px;
        width: 100%;
        position: relative;
        overflow: hidden;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);

        .device-image-wrapper {
          width: 100%;
          height: 100%;
          position: relative;
          display: flex;
          align-items: center;
          justify-content: center;

          .device-img {
            width: 80%;
            height: 80%;
            object-fit: contain;
            opacity: 0.9;
          }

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

            &.on, &.online {
              color: #38a169;
              border: 1px solid #38a169;
            }

            &.off, &.offline {
              color: #e53e3e;
              border: 1px solid #e53e3e;
            }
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

          .el-icon {
            color: #667eea;
          }
          
          .location-text {
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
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
            font-family: 'Courier New', monospace;
            font-size: 12px;

            &.device-code {
              color: #4299e1;
            }

            &.device-id {
              color: #667eea;
              font-size: 11px;
            }
            
            &.coord {
              color: #38a169;
              font-size: 11px;
            }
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
        align-items: center;
        padding: 12px 16px;
        background-color: #f8f9fa;
        gap: 6px;
        font-size: 12px;
        color: #718096;
        margin-top: auto;

        .el-icon {
          color: #667eea;
        }

        span {
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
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
}
</style>