<template>
  <div class="tech-dashboard">
    <div class="cyber-grid"></div>
    <div class="scan-line"></div>

    <CyberHeader
      :current-time="currentTime"
      :current-city="currentCity"
      :warning-count="warningCount"
      @refresh="refreshAllData"
      @toggleFullscreen="toggleFullscreen"
    />

    <main class="dashboard-main">
      <LeftPanel
        v-model:filterText="treeFilter"
        :data="mapTreeData"
        :selected-id="selectedDevice?.id"
        @nodeClick="handleNodeClick"
      />

      <section class="center-content">
        <MapSection
          v-model:layer="mapLayer"
          :show-detail="showDetailPanel"
          :visible-devices-count="showDeviceList ? currentNodeDevices.length : flattenDevices.length"
          @resetView="resetMapView"
        >
          <template #map>
            <DeviceMap 
              ref="deviceMapRef"
              :devices="showDeviceList ? currentNodeDevices : flattenDevices"
              :selected-device="selectedDevice"
              @marker-click="handleDeviceSelect"
              @map-init="handleMapInit"
            />
          </template>
        </MapSection>

        <!-- 设备列表区域 -->
        <transition name="slide-up">
  <div v-if="showDeviceList" class="device-list-section glass">
    <div class="section-header">
      <div class="header-title">
        <el-icon><Monitor /></el-icon>
        <span>{{ currentNodeName }} - 设备列表 ({{ currentNodeDevices.length }})</span>
      </div>
      <div class="header-actions">
        <el-button 
          type="primary" 
          size="small" 
          class="cyber-btn"
          @click="refreshNodeDevices"
          :loading="loadingDevices"
        >
          <el-icon><Refresh /></el-icon>
          刷新
        </el-button>
        <el-button 
          circle 
          size="small"
          class="cyber-btn-secondary"
          @click="closeDeviceList"
        >
          <el-icon><Close /></el-icon>
        </el-button>
      </div>
    </div>
    
    <!-- 空状态 -->
    <div v-if="currentNodeDevices.length === 0" class="empty-state">
      <el-empty description="该节点下暂无设备" />
    </div>
    
    <!-- 设备列表 + 分页 -->
    <div v-else class="device-list-container">
      <div class="device-grid">
        <div 
          v-for="device in paginatedDevices" 
          :key="device.id"
          class="device-card cyber-card"
          @click="handleDeviceSelect(device)"
        >
          <div class="card-header">
            <div class="device-type-badge" :class="device.type">
              {{ deviceTypeLabel[device.type] || '设备' }}
            </div>
            <div class="device-status" :class="{ 'online': Math.random() > 0.2 }">
              <span class="status-dot"></span>
            </div>
          </div>
          
          <div class="card-body">
            <div class="device-icon">
  <img 
    :src="getDeviceIcon(device.type)" 
    :alt="deviceTypeLabel[device.type] || '设备'"
    class="device-type-img"
    @error="($event.target as HTMLImageElement).style.display='none'"
  />
</div>
            <h3 class="device-name" :title="device.name">{{ device.name }}</h3>
            <p class="device-code">{{ device.code }}</p>
            
            <div v-if="device.coordi" class="device-coord">
              <el-icon><MapLocation /></el-icon>
              <span>{{ formatCoord(device.coordi) }}</span>
            </div>
          </div>
          
          <div class="card-footer">
            <el-button type="primary" size="small" class="view-btn">
              查看详情
              <el-icon class="el-icon--right"><ArrowRight /></el-icon>
            </el-button>
          </div>
        </div>
      </div>
      
      <!-- 分页 -->
      <div class="pagination-wrapper" v-if="currentNodeDevices.length > pageSize">
        <el-pagination
          v-model:current-page="currentPage"
          :page-size="pageSize"
          :total="currentNodeDevices.length"
          layout="prev, pager, next"
          background
          small
        />
      </div>
    </div>
  </div>
</transition>

        <ChartsSection
          v-show="!showDetailPanel && !showDeviceList"
          ref="chartsRef"
          v-model:timeRange="timeRange"
          v-model:selectedWtDevice="selectedWtDevice"
          v-model:selectedPestDevice="selectedPestDevice"
          :wt-devices="wtDevices"
          :pest-devices="pestDevices"
        />

        <DetailPanel
          v-model:show="showDetailPanel"
          :device="selectedDevice"
          :metrics="deviceMetrics"
          :images="recentImages"
          @viewDetail="showDetailModal = true"
          @previewImage="previewImage"
        />
      </section>

      <RightPanel
        :stats="overviewStats"
        :devices="topDevices"
        :logs="systemLogs"
        :selected-device-id="selectedDevice?.id"
        @deviceClick="handleDeviceSelect"
      />
    </main>

    <el-dialog
      v-model="showDetailModal"
      title="设备详细数据"
      width="85%"
      :fullscreen="isFullscreen"
      class="cyber-dialog"
      destroy-on-close
    >
      <DeviceDetail :device="selectedDevice" />
    </el-dialog>

    <el-image-viewer
      v-if="previewVisible"
      :url-list="[previewUrl]"
      @close="previewVisible = false"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed, nextTick, watch } from 'vue';
import { 
  TrendCharts, MostlySunny, Monitor, Bell, Compass, CloudRain,
  Refresh, Close, ArrowRight, Calendar, User, Location, MapLocation,
  MostlyCloudy, Camera, Warning
} from '@element-plus/icons-vue';
import { ElMessage, ElLoading } from 'element-plus';
import { generalDeviceAPI } from '@/api/generalDevice';
import { adminDeviceAPI } from '@/api/adminDevice';
import type { MapTreeNode } from '@/api/types';
import DeviceMap from '@/components/HomeComponents/DeviceMap.vue';
import DeviceDetail from '@/components/HomeComponents/DeviceDetail.vue';

import CyberHeader from '@/components/screenComponents/CyberHeader.vue';
import LeftPanel from '@/components/screenComponents/LeftPanel.vue';
import MapSection from '@/components/screenComponents/MapSection.vue';
import ChartsSection from '@/components/screenComponents/ChartsSection.vue';
import DetailPanel from '@/components/screenComponents/DetailPanel.vue';
import RightPanel from '@/components/screenComponents/RightPanel.vue';

// ==================== 响应式变量定义 ====================

// 设备图标映射
const deviceIcons: Record<string, string> = {
  'wt_device': new URL('@/assets/photos/wticon.png', import.meta.url).href,
  'fe_device': new URL('@/assets/photos/tnfeicon.png', import.meta.url).href,
  'tn_device': new URL('@/assets/photos/tnfeicon.png', import.meta.url).href,
  'yb_device': new URL('@/assets/photos/ybicon.png', import.meta.url).href
};

const getDeviceIcon = (type: string): string => {
  return deviceIcons[type] || deviceIcons['tn_device']; // 默认使用 tnfeicon
};

// 基础状态
const currentTime = ref('');
const timer = ref<any>(null);
const isFullscreen = ref(false);
const mapLayer = ref('satellite');
const timeRange = ref('24h');
const treeFilter = ref('');

// 设备选择状态
const selectedWtDevice = ref<string>('');
const selectedPestDevice = ref<string>('');
const selectedDevice = ref<any>(null);
const showDetailPanel = ref(false);
const showDetailModal = ref(false);

// 【关键】设备列表显示状态 - 之前缺失的定义
const showDeviceList = ref(false);
const currentNodeDevices = ref<any[]>([]);
const currentNodeName = ref('');
const currentNodeData = ref<any>(null);
const loadingDevices = ref(false);

// 预览相关
const previewVisible = ref(false);
const previewUrl = ref('');
const warningCount = ref(0);

// 数据存储
const mapTreeData = ref<MapTreeNode[]>([]);
const flattenDevices = ref<any[]>([]);
const visibleDevices = ref<any[]>([]);
const recentImages = ref<any[]>([]);
const currentCity = ref('定位中...');
const deviceWeatherData = ref<any>({});
const todayCapture = ref(0);
const systemLogs = ref<any[]>([]);

// 引用
const chartsRef = ref<any>(null);
const deviceMapRef = ref<any>(null);

// 分页相关
const currentPage = ref(1);
const pageSize = 8;

// 分页后的设备
const paginatedDevices = computed(() => {
  const start = (currentPage.value - 1) * pageSize;
  const end = start + pageSize;
  return currentNodeDevices.value.slice(start, end);
});

// 总页数
const totalPages = computed(() => Math.ceil(currentNodeDevices.value.length / pageSize));

// 常量
const deviceTypeLabel: Record<string, string> = {
  'tn_device': '天牛监测',
  'fe_device': '飞蛾监测',
  'wt_device': '气象监测',
  'yb_device': '测报灯'
};

// ==================== 计算属性 ====================

const isWeatherDevice = computed(() => {
  const type = selectedDevice.value?.type || selectedDevice.value?.deviceType || '';
  return type === 'wt_device';
});

const overviewStats = computed(() => [
  { label: '今日捕获', value: todayCapture.value, color: '#409eff', icon: 'TrendCharts' },
  { label: '平均温度', value: '--', color: '#e6a23c', icon: 'MostlySunny' },
  { label: '设备总数', value: flattenDevices.value.length, color: '#67c23a', icon: 'Monitor' },
  { label: '待处理告警', value: warningCount.value, color: '#f56c6c', icon: 'Bell' }
]);

const deviceMetrics = computed(() => {
  const data = deviceWeatherData.value;
  
  if (isWeatherDevice.value) {
    return [
      { label: '温度', value: data?.temperature ?? '--', unit: '°C', color: '#e6a23c', icon: 'MostlySunny', trend: 'up', change: 0 },
      { label: '湿度', value: data?.humidity ?? '--', unit: '%', color: '#409eff', icon: 'CloudRain', trend: 'down', change: 0 },
      { label: '降雨量', value: data?.rainfall ?? '--', unit: 'mm', color: '#00f2ff', icon: 'TrendCharts', trend: 'up', change: 0 },
      { label: '风向', value: data?.wind_direction ?? '--', unit: '', color: '#67c23a', icon: 'Compass', trend: 'up', change: 0, isWindDirection: true }
    ];
  } else {
    return [
      { label: '实时温度', value: data?.temperature ?? '--', unit: '°C', color: '#e6a23c', icon: 'MostlySunny', trend: 'up', change: 0 },
      { label: '湿度', value: data?.humidity ?? '--', unit: '%', color: '#409eff', icon: 'CloudRain', trend: 'down', change: 0 },
      { label: '今日捕获', value: data?.quantity ?? 0, unit: '只', color: '#f56c6c', icon: 'Bell', trend: 'up', change: 0 },
      { label: '运行时长', value: data?.runtime ?? '--', unit: 'h', color: '#67c23a', icon: 'Monitor', trend: 'up', change: 0 }
    ];
  }
});

const wtDevices = computed(() => 
  flattenDevices.value.filter(d => d.type === 'wt_device' || d.deviceType === 'wt_device')
);

const pestDevices = computed(() => 
  flattenDevices.value.filter(d => {
    const type = d.type || d.deviceType || '';
    return type !== 'wt_device' && ['tn_device', 'fe_device', 'yb_device'].includes(type);
  })
);

const topDevices = computed(() => flattenDevices.value);

// ==================== 生命周期 ====================

onMounted(async () => {
  startClock();
  await loadMapTree();
  await loadDevices();
  window.addEventListener('resize', handleResize);
});

onUnmounted(() => {
  clearInterval(timer.value);
  window.removeEventListener('resize', handleResize);
});

// ==================== 方法定义 ====================

function startClock() {
  const update = () => {
    const now = new Date();
    currentTime.value = now.toLocaleString('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
      hour12: false
    }).replace(/\//g, '-');
  };
  update();
  timer.value = setInterval(update, 1000);
}

async function loadMapTree() {
  try {
    const res = await generalDeviceAPI.getMapTree();
    if (res.code === 0) {
      mapTreeData.value = Array.isArray(res.data) ? res.data : convertNestedToArray(res.data);
    }
  } catch (error) {
    console.error('加载地图树失败:', error);
  }
}

function convertNestedToArray(obj: any): any[] {
  if (!obj || typeof obj !== 'object') return [];
  return Object.entries(obj).map(([name, node]: [string, any]) => ({
    id: node.ID || node.id,
    name: name,
    level: node.level || 0,
    path: node.path || name,
    coordi: node.coordi,
    children: node.children ? convertNestedToArray(node.children) : [],
    ...node
  }));
}

async function loadDevices() {
  try {
    const res = await generalDeviceAPI.getDevicesListTree();
    if (res.code === 0 && res.data) {
      const devices: any[] = [];
      extractDevices(res.data, devices);
      flattenDevices.value = devices;
      
      await loadTodayCapture();
      selectRandomDevices();
      
      nextTick(() => {
        chartsRef.value?.initCharts();
        setTimeout(() => {
          loadWtChartData();
          loadPestChartData();
        }, 200);
      });
    }
  } catch (error) {
    console.error('加载设备失败:', error);
  }
}

function extractDevices(nodes: any[], result: any[]) {
  nodes.forEach(node => {
    if (node.device) {
      Object.entries(node.device).forEach(([type, devList]: [string, any]) => {
        if (Array.isArray(devList)) {
          devList.forEach((dev: any) => {
            result.push({
              ...dev,
              type,
              deviceType: type,
              coordi: parseCoordi(dev.coordi)
            });
          });
        }
      });
    }
    if (node.children) extractDevices(node.children, result);
  });
}

function parseCoordi(coordi: any): number[] | null {
  if (!coordi) return null;
  if (Array.isArray(coordi)) return coordi;
  if (typeof coordi === 'object') return [coordi.lng, coordi.lat];
  try {
    const parsed = JSON.parse(coordi);
    return Array.isArray(parsed) ? parsed : [parsed.lng, parsed.lat];
  } catch {
    return null;
  }
}

// 【关键】处理节点点击
async function handleNodeClick(data: any) {
  console.log('点击节点:', data);
  currentNodeData.value = data;
  currentPage.value = 1; 
  currentNodeName.value = data.name || '未知区域';
  
  const isDeviceNode = data.deviceType || (data.device && !data.children);
  
  if (isDeviceNode) {
    selectedDevice.value = {
      ...data,
      coordi: parseCoordi(data.coordi)
    };
    showDetailPanel.value = true;
    showDeviceList.value = false;
    nextTick(() => {
      deviceMapRef.value?.panToDevice?.(selectedDevice.value);
    });
    
    await loadDeviceDetail(selectedDevice.value);
  } else {
    loadingDevices.value = true;
    showDeviceList.value = true;
    showDetailPanel.value = false;
    
    try {
      let devices: any[] = [];
      
      try {
  const res = await generalDeviceAPI.getNodeDetail(data.id, true);
  if (res.code === 0 && res.data) {
    const deviceList: any[] = [];
    
    // 【修复】直接从 devices 对象的 key 获取类型，不依赖 inferDeviceType
    const deviceTypeMap: Record<string, string> = {
      'tn_device': 'tn_device',
      'fe_device': 'fe_device', 
      'wt_device': 'wt_device',
      'yb_device': 'yb_device'
    };
    
    Object.entries(res.data.devices || {}).forEach(([typeKey, devListRaw]: [string, any]) => {
      if (Array.isArray(devListRaw)) {
        devListRaw.forEach((dev: any) => {
          deviceList.push({
            ...dev,
            type: deviceTypeMap[typeKey] || inferDeviceType(dev),
            deviceType: deviceTypeMap[typeKey] || inferDeviceType(dev),
            coordi: parseCoordi(dev.coordi),
            parentNode: data.name,
            code: dev.code || dev.device_code
          });
        });
      }
    });
    
    devices = deviceList;
  }
} catch (apiError) {
  devices = collectDevicesFromNode(data);
}
      
      currentNodeDevices.value = devices;
      
      if (data.coordi && deviceMapRef.value) {
        const coord = parseCoordi(data.coordi);
        if (coord && deviceMapRef.value.centerOnCoord) {
          deviceMapRef.value.centerOnCoord(coord);
        }
      }
      
      if (devices.length <= 10) {
        await loadDevicesInstallationInfo(devices);
      }
      
    } catch (error) {
      console.error('加载节点设备失败:', error);
      ElMessage.error('加载设备列表失败');
      currentNodeDevices.value = [];
    } finally {
      loadingDevices.value = false;
    }
  }
}

function inferDeviceType(dev: any): string {
  if (dev.code?.startsWith('TN')) return 'tn_device';
  if (dev.code?.startsWith('FE')) return 'fe_device';
  if (dev.code?.startsWith('WT')) return 'wt_device';
  if (dev.code?.startsWith('YB')) return 'yb_device';
  if (dev.from_device_table) return dev.from_device_table;
  return 'unknown';
}

function collectDevicesFromNode(node: any): any[] {
  const devices: any[] = [];
  
  if (node.device) {
    Object.entries(node.device).forEach(([type, devList]: [string, any]) => {
      if (Array.isArray(devList) && devList.length > 0) {
        devList.forEach((dev: any) => {
          devices.push({
            ...dev,
            id: dev.id || dev.device_id,
            type: type,
            deviceType: type,
            coordi: parseCoordi(dev.coordi),
            parentNode: node.name,
            code: dev.code || dev.device_code
          });
        });
      }
    });
  }
  
  if (node.children && Array.isArray(node.children)) {
    node.children.forEach((child: any) => {
      devices.push(...collectDevicesFromNode(child));
    });
  }
  
  return devices;
}

async function loadDevicesInstallationInfo(devices: any[]) {
  const promises = devices.map(async (device) => {
    if (device.code) {
      try {
        const res = await adminDeviceAPI.getDeviceInstallationInfo(device.code);
        if (res.code === 0 && res.data?.data) {
          device.installation_info = res.data.data;
        }
      } catch (e) {
        console.warn(`获取 ${device.name} 安装信息失败`);
      }
    }
  });
  await Promise.all(promises);
}

function closeDeviceList() {
  showDeviceList.value = false;
  currentNodeDevices.value = [];
}

async function refreshNodeDevices() {
  if (currentNodeData.value) {
    await handleNodeClick(currentNodeData.value);
  }
}

function formatCoord(coordi: any): string {
  if (!coordi) return '--';
  if (Array.isArray(coordi)) {
    return `${coordi[1]?.toFixed(4) || '--'}, ${coordi[0]?.toFixed(4) || '--'}`;
  }
  if (typeof coordi === 'object') {
    return `${coordi.lat?.toFixed(4) || '--'}, ${coordi.lng?.toFixed(4) || '--'}`;
  }
  return String(coordi).substring(0, 20);
}

async function handleDeviceSelect(device: any) {
  selectedDevice.value = device;
  showDetailPanel.value = true;
  showDeviceList.value = false;
  currentPage.value = 1;
  
  // 平滑移动到设备位置
  nextTick(() => {
    deviceMapRef.value?.panToDevice?.(device);
  });
  
  await loadDeviceDetail(device);
}

async function loadDeviceDetail(device: any) {
  const deviceId = device.id || device.device_id;
  const deviceCode = device.code;
  
  if (!deviceId) {
    console.warn('设备缺少ID字段:', device);
    return;
  }

  deviceWeatherData.value = {};
  recentImages.value = [];

  const deviceType = device.type || device.deviceType || '';
  
  try {
    if (deviceType === 'wt_device') {
      const end = new Date();
      const start = new Date();
      start.setHours(start.getHours() - 24);
      
      const res = await generalDeviceAPI.getWtDataById({
        xx_id: deviceId,
        start_time: start.toISOString().slice(0, 19),
        end_time: end.toISOString().slice(0, 19)
      });
      
      if (res.code === 0 && res.data && res.data.length > 0) {
        const latest = res.data[0];
        deviceWeatherData.value = {
          temperature: latest.temperature,
          humidity: latest.humidity,
          rainfall: latest.rainfall,
          wind_direction: latest.wind_direction,
          wind_speed: latest.wind_speed
        };
      }
    } else if (deviceType === 'fe_device' || deviceType === 'tn_device') {
      const type = deviceType === 'fe_device' ? 'fe' : 'tn';
      
      const imgRes = await generalDeviceAPI.getAllImages({
    xx_id: deviceId,
    page_size: 200,  // 后端限制最高200，先获取再切片
    page_no: 1
  }, type);
  
  if (imgRes.code === 0) {
    recentImages.value = imgRes.data?.slice(0, 5) || [];  // 只取前5张展示
  }
      
      if (deviceCode) {
        let statsRes;
        if (type === 'tn') {
          statsRes = await generalDeviceAPI.getTnLabelSummary({
            device_code: deviceCode,
            days: 1
          });
        } else {
          statsRes = await generalDeviceAPI.getFeLabelSummary({
            device_code: deviceCode,
            days: 1
          });
        }
        
        if (statsRes.code === 0 && statsRes.data) {
          deviceWeatherData.value = {
            temperature: 25,
            humidity: 60,
            quantity: statsRes.data.total || 0,
            runtime: '--'
          };
        }
      }
    } else if (deviceType === 'yb_device') {
      const imgRes = await generalDeviceAPI.getYbImages({
        xx_id: deviceId,
        page_size: 5,
        page_no: 1
      });
      
      if (imgRes.code === 0) {
        recentImages.value = imgRes.data || [];
      }
      
      if (deviceCode) {
        const statsRes = await generalDeviceAPI.getYbLabelSummary({
          device_code: deviceCode,
          days: 1
        });
        
        if (statsRes.code === 0 && statsRes.data) {
          deviceWeatherData.value = {
            quantity: statsRes.data.total || 0
          };
        }
      }
    }
  } catch (error) {
    console.error('加载设备详情失败:', error);
  }
}

async function loadTodayCapture() {
  const nonWeatherDevices = flattenDevices.value.filter(d => {
    const type = d.type || d.deviceType || '';
    return type !== 'wt_device';
  });
  
  let total = 0;
  
  await Promise.all(nonWeatherDevices.map(async (device) => {
    try {
      const deviceType = device.type || device.deviceType || '';
      const deviceCode = device.code;
      
      if (!deviceCode) return;
      
      if (deviceType === 'tn_device') {
        const res = await generalDeviceAPI.getTnLabelSummary({
          device_code: deviceCode,
          days: 1
        });
        if (res.code === 0 && res.data) {
          total += res.data.total || 0;
        }
      } else if (deviceType === 'fe_device') {
        const res = await generalDeviceAPI.getFeLabelSummary({
          device_code: deviceCode,
          days: 1
        });
        if (res.code === 0 && res.data) {
          total += res.data.total || 0;
        }
      } else if (deviceType === 'yb_device') {
        const res = await generalDeviceAPI.getYbLabelSummary({
          device_code: deviceCode,
          days: 1
        });
        if (res.code === 0 && res.data) {
          total += res.data.total || 0;
        }
      }
    } catch (error) {
      console.error(`获取设备 ${device.name} 今日捕获失败:`, error);
    }
  }));
  
  todayCapture.value = total;
}

function selectRandomDevices() {
  if (wtDevices.value.length > 0 && !selectedWtDevice.value) {
    const randomIndex = Math.floor(Math.random() * wtDevices.value.length);
    selectedWtDevice.value = wtDevices.value[randomIndex].id;
  }
  if (pestDevices.value.length > 0 && !selectedPestDevice.value) {
    const randomIndex = Math.floor(Math.random() * pestDevices.value.length);
    selectedPestDevice.value = pestDevices.value[randomIndex].id;
  }
}

watch(() => flattenDevices.value, (newVal) => {
  if (newVal.length > 0) {
    selectRandomDevices();
    setTimeout(() => {
      loadWtChartData();
      loadPestChartData();
    }, 200);
  }
}, { immediate: true });

watch(selectedWtDevice, () => loadWtChartData());
watch(selectedPestDevice, () => loadPestChartData());
watch(timeRange, () => {
  loadWtChartData();
  loadPestChartData();
});

async function loadWtChartData() {
  if (!selectedWtDevice.value || !chartsRef.value) return;
  
  const device = wtDevices.value.find(d => d.id === selectedWtDevice.value);
  if (!device) return;
  
  const end = new Date();
  const start = new Date();
  if (timeRange.value === '24h') {
    start.setHours(start.getHours() - 24);
  } else if (timeRange.value === '7d') {
    start.setDate(start.getDate() - 7);
  } else if (timeRange.value === '30d') {
    start.setDate(start.getDate() - 30);
  }
  
  try {
    const res = await generalDeviceAPI.getWtDataById({
      xx_id: device.id,
      start_time: start.toISOString().slice(0, 19),
      end_time: end.toISOString().slice(0, 19)
    });
    
    if (res.code === 0 && res.data && res.data.length > 0) {
      let categories: string[] = [];
      let tempData: number[] = [];
      let humidityData: number[] = [];
      
      if (timeRange.value === '24h') {
        categories = res.data.map(d => d.time?.slice(11, 16) || '');
        tempData = res.data.map(d => d.temperature || 0);
        humidityData = res.data.map(d => d.humidity || 0);
      } else {
        const dailyData: Record<string, { temps: number[], humidities: number[] }> = {};
        res.data.forEach(item => {
          const date = item.time?.slice(0, 10) || '未知';
          if (!dailyData[date]) {
            dailyData[date] = { temps: [], humidities: [] };
          }
          if (item.temperature) dailyData[date].temps.push(item.temperature);
          if (item.humidity) dailyData[date].humidities.push(item.humidity);
        });
        
        const sortedDates = Object.keys(dailyData).sort();
        categories = sortedDates.map(d => d.slice(5));
        tempData = sortedDates.map(d => {
          const temps = dailyData[d].temps;
          return temps.length > 0 ? Number((temps.reduce((a, b) => a + b, 0) / temps.length).toFixed(1)) : 0;
        });
        humidityData = sortedDates.map(d => {
          const hums = dailyData[d].humidities;
          return hums.length > 0 ? Number((hums.reduce((a, b) => a + b, 0) / hums.length).toFixed(1)) : 0;
        });
      }
      
      chartsRef.value.updateChartData('temp', {
        categories,
        temp: tempData,
        humidity: humidityData
      });
    }
  } catch (error) {
    console.error('加载气象数据失败:', error);
  }
}

async function loadPestChartData() {
  if (!selectedPestDevice.value || !chartsRef.value) return;
  
  const device = pestDevices.value.find(d => d.id === selectedPestDevice.value);
  if (!device) return;
  
  const deviceType = device.type || device.deviceType || '';
  const days = timeRange.value === '24h' ? 1 : timeRange.value === '7d' ? 7 : 30;
  
  try {
    let categories: string[] = [];
    let values: number[] = [];
    
    if (deviceType === 'fe_device') {
      if (timeRange.value === '24h') {
        const end = new Date();
        const start = new Date();
        start.setHours(start.getHours() - 24);
        
        const res = await generalDeviceAPI.getFeHourData({
          xx_id: device.id,
          start_time: start.toISOString().slice(0, 19),
          end_time: end.toISOString().slice(0, 19)
        });
        
        if (res.code === 0 && res.data) {
          categories = res.data.map(d => d.time?.slice(11, 16) || '');
          values = res.data.map(d => d.count || 0);
        }
      } else {
        const res = await generalDeviceAPI.getFeLabelStats({
          device_code: device.code,
          days: days
        });
        
        if (res.code === 0 && res.data) {
          const dailyStats: Record<string, number> = {};
          res.data.forEach((item: any) => {
            if (!dailyStats[item.date]) dailyStats[item.date] = 0;
            dailyStats[item.date] += item.total || 0;
          });
          const sortedDates = Object.keys(dailyStats).sort();
          categories = sortedDates.map(d => d.slice(5));
          values = sortedDates.map(d => dailyStats[d]);
        }
      }
    } else if (deviceType === 'tn_device') {
      const res = await generalDeviceAPI.getTnLabelStats({
        device_code: device.code,
        days: days
      });
      
      if (res.code === 0 && res.data) {
        const dailyStats: Record<string, number> = {};
        res.data.forEach((item: any) => {
          if (!dailyStats[item.date]) dailyStats[item.date] = 0;
          dailyStats[item.date] += item.total || 0;
        });
        const sortedDates = Object.keys(dailyStats).sort();
        categories = sortedDates.map(d => d.slice(5));
        values = sortedDates.map(d => dailyStats[d]);
      }
    } else if (deviceType === 'yb_device') {
      const res = await generalDeviceAPI.getYbLabelStats({
        device_code: device.code,
        days: days
      });
      
      if (res.code === 0 && res.data) {
        const dailyStats: Record<string, number> = {};
        res.data.forEach((item: any) => {
          if (!dailyStats[item.date]) dailyStats[item.date] = 0;
          dailyStats[item.date] += item.total || 0;
        });
        const sortedDates = Object.keys(dailyStats).sort();
        categories = sortedDates.map(d => d.slice(5));
        values = sortedDates.map(d => dailyStats[d]);
      }
    }
    
    chartsRef.value.updateChartData('pest', {
      categories,
      values
    });
  } catch (error) {
    console.error('加载虫情数据失败:', error);
  }
}

function handleResize() {
  chartsRef.value?.resizeCharts();
}

function refreshAllData() {
  loadDevices();
  if (selectedDevice.value) {
    loadDeviceDetail(selectedDevice.value);
  }
  if (showDeviceList.value && currentNodeData.value) {
    refreshNodeDevices();
  }
}

function toggleFullscreen() {
  if (!document.fullscreenElement) {
    document.documentElement.requestFullscreen();
    isFullscreen.value = true;
  } else {
    document.exitFullscreen();
    isFullscreen.value = false;
  }
}

function resetMapView() {
  deviceMapRef.value?.resetView?.();
}

function handleMapInit(map: any) {
  // 地图初始化回调
}

function previewImage(img: any) {
  const imgPath = img.imgpath;
  let imageUrl;
  
  if (!imgPath) {
    imageUrl = '';
  } else if (imgPath.startsWith('http')) {
    imageUrl = imgPath;
  } else if (imgPath.startsWith('/data/images')) {
    imageUrl = `/yuanbaApi${imgPath}`;
  } else {
    imageUrl = `/yuanbaApi/data/images${imgPath.startsWith('/') ? '' : '/'}${imgPath}`;
  }
  
  previewUrl.value = imageUrl;
  previewVisible.value = true;
}
</script>

<style scoped lang="scss">
$bg-primary: #0a192f;
$bg-secondary: #112240;
$neon-blue: #00f2ff;

.device-list-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.pagination-wrapper {
  padding: 12px;
  display: flex;
  justify-content: center;
  border-top: 1px solid rgba(0, 242, 255, 0.2);
  
  :deep(.el-pagination) {
    .btn-prev, .btn-next {
      background: rgba(0, 0, 0, 0.3);
      color: #8896b3;
      border: 1px solid rgba(0, 242, 255, 0.3);
      
      &:hover {
        color: #00f2ff;
      }
    }
    
    .el-pager li {
      background: rgba(0, 0, 0, 0.3);
      color: #8896b3;
      border: 1px solid rgba(0, 242, 255, 0.3);
      
      &.active {
        background: rgba(0, 242, 255, 0.2);
        color: #00f2ff;
        border-color: #00f2ff;
      }
      
      &:hover {
        color: #00f2ff;
      }
    }
  }
}

.tech-dashboard {
  width: 100vw;
  height: 100vh;
  background: linear-gradient(135deg, $bg-primary 0%, #020c1b 100%);
  color: #e6f1ff;
  overflow: hidden;
  position: relative;
  font-family: 'Segoe UI', Roboto, 'Helvetica Neue', sans-serif;
}

.cyber-grid {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-image: 
    linear-gradient(rgba(0, 242, 255, 0.03) 1px, transparent 1px),
    linear-gradient(90deg, rgba(0, 242, 255, 0.03) 1px, transparent 1px);
  background-size: 50px 50px;
  pointer-events: none;
  z-index: 0;
}

.scan-line {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 2px;
  background: linear-gradient(90deg, transparent, $neon-blue, transparent);
  opacity: 0.5;
  animation: scan 6s linear infinite;
  pointer-events: none;
  z-index: 1;
}

@keyframes scan {
  0% { transform: translateY(0); }
  100% { transform: translateY(100vh); }
}

.dashboard-main {
  display: flex;
  height: calc(100vh - 60px);
  position: relative;
  z-index: 10;
  padding: 16px;
  gap: 16px;
}

.center-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 16px;
  overflow: hidden;
  position: relative;
}

.device-list-section {
  flex: 1;
  background: rgba(17, 34, 64, 0.9);
  border: 1px solid rgba(0, 242, 255, 0.3);
  border-radius: 12px;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  
  .section-header {
    padding: 16px 20px;
    border-bottom: 1px solid rgba(0, 242, 255, 0.2);
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: rgba(0, 242, 255, 0.05);
    
    .header-title {
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 16px;
      font-weight: 600;
      color: #00f2ff;
      
      .el-icon {
        font-size: 20px;
      }
    }
    
    .header-actions {
      display: flex;
      gap: 8px;
    }
  }
  
  .empty-state {
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 200px;
  }
  
  .device-grid {
    flex: 1;
    overflow-y: auto;
    padding: 20px;
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
    gap: 16px;
    
    &::-webkit-scrollbar {
      width: 6px;
    }
    &::-webkit-scrollbar-track {
      background: transparent;
    }
    &::-webkit-scrollbar-thumb {
      background: rgba(0, 242, 255, 0.3);
      border-radius: 3px;
    }
  }
  
  .device-card {
    background: rgba(10, 25, 47, 0.8);
    border: 1px solid rgba(0, 242, 255, 0.2);
    border-radius: 10px;
    padding: 16px;
    cursor: pointer;
    transition: all 0.3s ease;
    display: flex;
    flex-direction: column;
    position: relative;
    overflow: hidden;
    
    &::before {
      content: '';
      position: absolute;
      top: 0;
      left: 0;
      right: 0;
      height: 2px;
      background: linear-gradient(90deg, transparent, #00f2ff, transparent);
      opacity: 0;
      transition: opacity 0.3s;
    }
    
    &:hover {
      transform: translateY(-4px);
      border-color: rgba(0, 242, 255, 0.5);
      box-shadow: 0 8px 24px rgba(0, 242, 255, 0.15);
      
      &::before {
        opacity: 1;
      }
    }
    
    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 12px;
      
      .device-type-badge {
        font-size: 11px;
        padding: 2px 8px;
        border-radius: 4px;
        border: 1px solid;
        font-weight: 500;
        
        &.tn_device { color: #409eff; border-color: #409eff; background: rgba(64, 158, 255, 0.1); }
        &.fe_device { color: #67c23a; border-color: #67c23a; background: rgba(103, 194, 58, 0.1); }
        &.wt_device { color: #e6a23c; border-color: #e6a23c; background: rgba(230, 162, 60, 0.1); }
        &.yb_device { color: #f56c6c; border-color: #f56c6c; background: rgba(245, 108, 108, 0.1); }
      }
      
      .device-status {
        .status-dot {
          width: 8px;
          height: 8px;
          border-radius: 50%;
          background: #67c23a;
          display: block;
          box-shadow: 0 0 8px #67c23a;
          animation: pulse 2s infinite;
          
          @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
          }
        }
      }
    }
    
    .card-body {
      flex: 1;
      display: flex;
      flex-direction: column;
      align-items: center;
      text-align: center;
      
      .device-icon {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  background: rgba(0, 242, 255, 0.1);
  border: 1px solid rgba(0, 242, 255, 0.3);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 12px;
  color: #00f2ff;
  overflow: hidden; // 防止图片溢出
  
  .device-type-img {
    width: 28px;  // 根据实际图片大小调整
    height: 28px;
    object-fit: contain;
    filter: drop-shadow(0 0 4px rgba(0, 242, 255, 0.5)); // 保持科技感发光效果
  }
}
      
      .device-name {
        font-size: 15px;
        font-weight: 600;
        color: #e6f1ff;
        margin: 0 0 4px 0;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
        width: 100%;
      }
      
      .device-code {
        font-size: 12px;
        color: #8896b3;
        font-family: 'Courier New', monospace;
        margin: 0 0 12px 0;
      }
      
      .device-coord {
        display: flex;
        align-items: center;
        gap: 4px;
        font-size: 11px;
        color: #5a6a8a;
        font-family: monospace;
        
        .el-icon {
          font-size: 12px;
        }
      }
    }
    
    .card-footer {
      margin-top: 12px;
      padding-top: 12px;
      border-top: 1px solid rgba(255, 255, 255, 0.05);
      
      .view-btn {
        width: 100%;
        background: linear-gradient(90deg, rgba(0,242,255,0.2), rgba(0,198,255,0.2));
        border: 1px solid rgba(0,242,255,0.5);
        color: #00f2ff;
        
        &:hover {
          background: rgba(0,242,255,0.3);
          box-shadow: 0 0 12px rgba(0,242,255,0.3);
        }
      }
    }
  }
}

.slide-up-enter-active, .slide-up-leave-active {
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.slide-up-enter-from, .slide-up-leave-to {
  transform: translateY(20px);
  opacity: 0;
}

.glass {
  background: rgba(17, 34, 64, 0.7);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.cyber-btn {
  background: linear-gradient(90deg, rgba(0,242,255,0.2), rgba(0,198,255,0.2));
  border: 1px solid #00f2ff;
  color: #00f2ff;
  
  &:hover {
    background: rgba(0,242,255,0.3);
    box-shadow: 0 0 20px rgba(0,242,255,0.4);
  }
}

.cyber-btn-secondary {
  background: rgba(255,255,255,0.05);
  border: 1px solid rgba(255,255,255,0.2);
  color: #8896b3;
  
  &:hover {
    border-color: #e6f1ff;
    color: #e6f1ff;
  }
}

::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}

::-webkit-scrollbar-track {
  background: transparent;
}

::-webkit-scrollbar-thumb {
  background: rgba(0, 242, 255, 0.3);
  border-radius: 3px;
  
  &:hover {
    background: rgba(0, 242, 255, 0.5);
  }
}

:deep(.el-dialog.cyber-dialog) {
  background: $bg-primary;
  border: 1px solid $neon-blue;
  
  .el-dialog__header {
    border-bottom: 1px solid rgba(0,242,255,0.2);
    color: $neon-blue;
  }
  
  .el-dialog__body {
    color: #e6f1ff;
  }
}
</style>