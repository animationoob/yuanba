<template>
  <div class="device-management">
    <header class="header">
      <div class="logo-section">
        <div class="logo-text">
          <h1>气象监测中心</h1>
          <p>实时气象数据采集与监测</p>
        </div>
      </div>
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

      <div v-if="loading" class="loading-state">
        <el-icon class="loading-icon"><Loading /></el-icon>
        <p>正在加载气象设备数据...</p>
      </div>

      <div v-else class="device-grid">
        <div 
          v-for="device in paginatedDevices" 
          :key="device.device_id" 
          class="device-card"
          @click="goToDeviceDetail(device.device_id)"
        >
          <div class="device-header">
            <div class="device-icon-wrapper">
              <el-icon class="weather-icon"><PartlyCloudy /></el-icon>
            </div>
            <div class="status-badge" :class="device.status">
              {{ getStatusText(device.status) }}
            </div>
          </div>
          <div class="device-info">
            <h3 class="device-name">{{ device.device_name }}</h3>
            <div class="info-row">
              <el-icon><Connection /></el-icon>
              <span>编码: {{ device.device_code }}</span>
            </div>
            <div class="info-row">
              <el-icon><Location /></el-icon>
              <span class="location-text">{{ device.path || '未分配位置' }}</span>
            </div>
          </div>
          <div class="device-data-preview">
            <div class="data-item">
              <span class="label">温度</span>
              <span class="value temp">{{ device.latestData?.temperature || '--' }}°C</span>
            </div>
            <div class="data-item">
              <span class="label">湿度</span>
              <span class="value hum">{{ device.latestData?.humidity || '--' }}%</span>
            </div>
            <div class="data-item">
              <span class="label">风速</span>
              <span class="value wind">{{ device.latestData?.wind_speed || '--' }}m/s</span>
            </div>
          </div>

          <!-- 安装信息展示 -->
          <div class="installation-info" v-if="hasInstallationInfo(device)">
            <el-divider content-position="left">
              <el-icon><Tools /></el-icon>
              <span class="divider-text">安装信息</span>
            </el-divider>
            <div class="install-details">
              <div class="install-row">
                <div class="install-item" v-if="device.installation_info?.install_time">
                  <el-icon><Calendar /></el-icon>
                  <span class="install-text">{{ formatDateTime(device.installation_info.install_time) }}</span>
                </div>
                <div class="install-item" v-if="device.installation_info?.installer">
                  <el-icon><User /></el-icon>
                  <span class="install-text">{{ device.installation_info.installer }}</span>
                </div>
              </div>
              <div class="install-row" v-if="device.installation_info?.install_location">
                <div class="install-item full-width">
                  <el-icon><OfficeBuilding /></el-icon>
                  <span class="install-text location">{{ device.installation_info.install_location }}</span>
                </div>
              </div>
              <div class="install-row" v-if="device.installation_info?.maintenance_date">
                <div class="install-item full-width">
                  <el-icon><Timer /></el-icon>
                  <span class="install-label">维护:</span>
                  <span class="install-text">{{ formatDateTime(device.installation_info.maintenance_date) }}</span>
                </div>
              </div>
            </div>
          </div>
          <div v-else class="no-install-info">
            <el-tag size="small" type="info" effect="plain">暂无安装信息</el-tag>
          </div>
          
          <div class="device-footer">
            <span class="update-time">
              更新: {{ formatTime(device.latestData?.time) }}
            </span>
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
      
      <div v-if="!loading && filteredDevices.length === 0" class="empty-state">
        <el-empty :description="searchQuery ? '未找到匹配的设备' : '暂无气象设备数据'">
          <template #default>
            <p class="empty-tip">{{ searchQuery ? '请尝试其他关键词' : '当前用户暂无气象设备权限，请联系管理员' }}</p>
            <el-button type="primary" @click="debugLoad" v-if="!searchQuery">强制刷新调试</el-button>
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
import { 
  Loading, 
  PartlyCloudy, 
  Connection, 
  Location,
  Tools,
  Calendar,
  User,
  OfficeBuilding,
  Timer,
  Search
} from '@element-plus/icons-vue'
import { generalDeviceAPI } from '@/api/generalDevice'
import { adminDeviceAPI } from '@/api/adminDevice'

const router = useRouter()
const devices = ref<any[]>([])
const loading = ref(true)
const autoRefreshTimer = ref<number | null>(null)

// 搜索和分页
const searchQuery = ref('')
const currentPage = ref(1)
const pageSize = ref(8)

const wtDevices = computed(() => {
  console.log('【计算属性】wtDevices 过滤结果:', devices.value.filter(d => d.device_type === 'wt'))
  return devices.value.filter(d => d.device_type === 'wt')
})

// 搜索过滤
const filteredDevices = computed(() => {
  if (!searchQuery.value) return wtDevices.value
  const query = searchQuery.value.toLowerCase()
  return wtDevices.value.filter(d => 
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

const totalDevices = computed(() => wtDevices.value.length)
const onlineDevices = computed(() => wtDevices.value.filter(d => d.status === 'online').length)
const offlineDevices = computed(() => wtDevices.value.filter(d => d.status === 'offline').length)

const getStatusText = (status: string) => {
  const statusMap = {
    online: '在线',
    offline: '离线',
    warning: '警告'
  }
  return statusMap[status as keyof typeof statusMap] || '未知'
}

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

// 格式化日期时间（简化版）
const formatDateTime = (datetime: string): string => {
  if (!datetime) return '--'
  const date = new Date(datetime)
  return date.toLocaleString('zh-CN', {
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

const goToDeviceDetail = (deviceId: string) => {
  console.log('【跳转】前往设备详情:', deviceId)
  router.push(`/home/Wt/${deviceId}`)
}

// 主要加载函数，带详细日志
const loadDevices = async () => {
  console.group('【加载设备】开始加载气象设备列表')
  loading.value = true
  devices.value = [] // 清空旧数据
  
  try {
    console.log('【API请求】调用 getDevicesListTree()')
    const startTime = Date.now()
    const response = await generalDeviceAPI.getDevicesListTree()
    const endTime = Date.now()
    
    console.log('【API响应】耗时:', endTime - startTime, 'ms')
    console.log('【API响应】完整响应对象:', response)
    
    if (response.code !== 0) {
      console.error('【API错误】响应 code 非0:', response.msg)
      ElMessage.error('加载失败: ' + response.msg)
      return
    }
    
    if (!response.data || !Array.isArray(response.data)) {
      console.error('【数据错误】响应 data 为空或非数组:', response.data)
      ElMessage.warning('返回数据格式错误')
      return
    }
    
    const flatDevices: any[] = []
    
    // 递归遍历提取气象设备
    const traverseNodes = (nodes: any[], parentPath: string = '', depth: number = 0) => {
      console.log(`【遍历】第${depth}层, 节点数:`, nodes.length, '当前路径:', parentPath)
      
      nodes.forEach((node: any, index: number) => {
        const currentPath = parentPath ? `${parentPath}/${node.name}` : node.name
        
        // 提取气象设备
        if (node.device?.wt_device && Array.isArray(node.device.wt_device)) {
          console.log(`【发现】在 ${node.name} 找到 ${node.device.wt_device.length} 个气象设备`)
          
          node.device.wt_device.forEach((device: any) => {
            // 打印原始设备对象，查看字段名到底是 code 还是 device_code
            console.log('【设备原始数据】', device)
            console.log('【字段检查】device.code:', device.code, '| device.device_code:', device.device_code)
            
            flatDevices.push({
              device_id: device.id,
              device_code: device.device_code || device.code, // 兼容两种可能
              device_name: device.name,
              device_type: 'wt',
              path: currentPath,
              status: Math.random() > 0.2 ? 'online' : 'offline',
              latestData: null,
              coordi: device.coordi || null,
              installation_info: null
            })
          })
        }
        
        // 递归子节点
        if (node.children && Array.isArray(node.children) && node.children.length > 0) {
          traverseNodes(node.children, currentPath, depth + 1)
        }
      })
    }
    
    traverseNodes(response.data)
    
    console.log('【结果】提取的原始设备列表:', flatDevices)
    devices.value = flatDevices
    
    if (flatDevices.length === 0) {
      console.warn('【警告】未找到任何气象设备')
      ElMessage.info('未找到气象设备数据，请先创建设备')
    } else {
      // 获取最新数据
      console.log('【继续】获取设备最新数据，IDs:', flatDevices.map(d => d.device_id))
      await loadLatestData(flatDevices.map(d => d.device_id))
      
      // 并行加载所有设备的安装信息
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
  } catch (error: any) {
    console.error('【异常】加载设备过程出错:', error)
    ElMessage.error('加载失败: ' + error.message)
  } finally {
    loading.value = false
    console.groupEnd()
  }
}
// 批量获取最新数据
const loadLatestData = async (deviceIds: string[]) => {
  if (deviceIds.length === 0) return
  
  try {
    const response = await generalDeviceAPI.getWtDataByList(deviceIds)
    if (response.code === 0 && response.data) {
      response.data.forEach((item: any) => {
        const device = devices.value.find(d => d.device_id === item.ID)
        if (device) {
          device.latestData = item
        }
      })
    }
  } catch (error: any) {
    console.error('获取最新数据出错:', error.message)
  }
}

// 调试按钮
const debugLoad = () => {
  console.clear()
  console.log('====== 强制刷新调试模式 ======')
  loadDevices()
}

onMounted(() => {
  console.log('【生命周期】组件挂载，开始加载数据')
  loadDevices()
  autoRefreshTimer.value = window.setInterval(() => {
    console.log('【定时器】自动刷新触发')
    loadDevices()
  }, 60000)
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
        height: 140px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        display: flex;
        align-items: center;
        justify-content: center;
        position: relative;

        .device-icon-wrapper {
          .weather-icon {
            font-size: 64px;
            color: rgba(255, 255, 255, 0.9);
          }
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

          &.online {
            color: #38a169;
            border: 1px solid #38a169;
          }

          &.offline {
            color: #e53e3e;
            border: 1px solid #e53e3e;
          }

          &.warning {
            color: #dd6b20;
            border: 1px solid #dd6b20;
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
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
          }
        }
      }

      .device-data-preview {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        padding: 16px;
        background-color: #f8f9fa;
        gap: 10px;

        .data-item {
          text-align: center;
          
          .label {
            display: block;
            font-size: 12px;
            color: #718096;
            margin-bottom: 4px;
          }
          
          .value {
            display: block;
            font-size: 18px;
            font-weight: bold;
            
            &.temp { color: #ff6b6b; }
            &.hum { color: #4d96ff; }
            &.wind { color: #52c41a; }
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
          
          .install-row {
            display: flex;
            gap: 12px;
            margin-bottom: 6px;
            
            &:last-child {
              margin-bottom: 0;
            }
            
            .install-item {
              display: flex;
              align-items: center;
              gap: 4px;
              font-size: 12px;
              color: #4a5568;
              flex: 1;
              
              &.full-width {
                flex: 0 0 100%;
              }
              
              .el-icon {
                font-size: 14px;
                color: #909399;
              }
              
              .install-label {
                color: #718096;
                white-space: nowrap;
              }
              
              .install-text {
                color: #2d3748;
                font-weight: 500;
                overflow: hidden;
                text-overflow: ellipsis;
                white-space: nowrap;
                
                &.location {
                  color: #409eff;
                }
              }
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
        padding: 12px 16px;
        background-color: #fff;
        border-top: 1px solid #f0f0f0;
        margin-top: auto;
        
        .update-time {
          font-size: 12px;
          color: #909399;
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
        margin-bottom: 20px;
      }
    }
  }
}
</style>