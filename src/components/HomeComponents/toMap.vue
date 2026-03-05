<script setup lang="ts">
import { ref, onMounted, watch, computed, nextTick } from "vue";
import { ElAmap, ElAmapMarker, ElAmapInfoWindow } from "@vuemap/vue-amap";
import { useLocalCity } from "@/stores/localCityStore";
import { generalDeviceAPI } from "@/api/generalDevice";
import type { MapTreeNode } from "@/api/types";
import { Location, View, MapLocation, ArrowLeft, ArrowRight, Search, Close } from "@element-plus/icons-vue";

const store = useLocalCity();
const center = ref<number[]>([102.71, 25.08]);
const zoom = ref(12);
const mapRef = ref<any>(null);
const mapInstance = ref<any>(null);

// 面板折叠状态
const isPanelCollapsed = ref(false);
const togglePanel = () => {
  isPanelCollapsed.value = !isPanelCollapsed.value;
};

// ==================== 新增：地点搜索相关 ====================
const searchKeyword = ref("");
const searchResults = ref<any[]>([]);
const showSearchResults = ref(false);
const searchLoading = ref(false);
const placeSearchInstance = ref<any>(null);
const searchMarker = ref<any>(null);
const selectedPlace = ref<any>(null);

// 设备数据
const devices = ref<Array<{
  id: string;
  name: string;
  type: string;
  coordi: number[];
  code?: string;
  status?: string;
  deviceTypeLabel: string;
}>>([]);

const loading = ref(false);
const selectedDevice = ref<any>(null);
const showInfoWindow = ref(true);

// 设备类型配置
const deviceTypeConfig: Record<string, { color: string; label: string }> = {
  tn_device: { color: '#409EFF', label: '天牛' },
  fe_device: { color: '#67C23A', label: '飞蛾' },
  wt_device: { color: '#E6A23C', label: '气象' },
  yb_device: { color: '#F56C6C', label: '测报灯' }
};

// 初始化地点搜索插件
const initPlaceSearch = () => {
  if (!window.AMap || !mapInstance.value) return;
  
  window.AMap.plugin(['AMap.PlaceSearch'], () => {
    placeSearchInstance.value = new window.AMap.PlaceSearch({
      pageSize: 10, // 单页显示结果条数
      pageIndex: 1, // 页码
      city: "全国", // 兴趣点城市，默认全国
      citylimit: false, // 是否强制限制在设置的城市内搜索
      autoFitView: false // 不自动调整视野，我们手动控制
    });
    console.log('【地图】PlaceSearch 插件初始化完成');
  });
};

// 执行地点搜索
const handleSearch = () => {
  if (!searchKeyword.value.trim()) {
    searchResults.value = [];
    showSearchResults.value = false;
    return;
  }
  
  if (!placeSearchInstance.value) {
    console.warn('【地图】PlaceSearch 未初始化');
    return;
  }
  
  searchLoading.value = true;
  showSearchResults.value = true;
  
  placeSearchInstance.value.search(searchKeyword.value, (status: string, result: any) => {
    searchLoading.value = false;
    
    if (status === 'complete' && result.info === 'OK') {
      searchResults.value = result.poiList?.pois || [];
      console.log('【搜索】找到', searchResults.value.length, '个结果');
    } else {
      searchResults.value = [];
      console.log('【搜索】未找到结果');
    }
  });
};

// 选中搜索结果
const selectPlace = (place: any) => {
  if (!place.location) return;
  
  const lng = parseFloat(place.location.lng);
  const lat = parseFloat(place.location.lat);
  const coord = [lng, lat];
  
  selectedPlace.value = place;
  searchKeyword.value = place.name;
  showSearchResults.value = false;
  
  // 地图飞过去
  center.value = coord;
  zoom.value = 16;
  
  // 清除之前的搜索标记
  if (searchMarker.value) {
    mapInstance.value?.remove(searchMarker.value);
  }
  
  // 添加新标记
  if (mapInstance.value) {
    searchMarker.value = new window.AMap.Marker({
      position: coord,
      title: place.name,
      animation: 'AMAP_ANIMATION_DROP',
      label: {
        content: `<div style="background:#409eff;color:#fff;padding:4px 8px;border-radius:4px;font-size:12px;white-space:nowrap;">${place.name}</div>`,
        direction: 'top',
        offset: [0, -5]
      }
    });
    mapInstance.value.add(searchMarker.value);
    
    // 打开信息窗体
    const infoWindow = new window.AMap.InfoWindow({
      content: `
        <div style="padding:12px;min-width:200px;">
          <div style="font-weight:bold;font-size:15px;margin-bottom:8px;color:#303133;">${place.name}</div>
          <div style="color:#666;font-size:13px;line-height:1.6;">
            <div style="margin-bottom:4px;">📍 ${place.address || '暂无地址'}</div>
            <div style="color:#999;font-size:12px;font-family:monospace;">
              ${lng.toFixed(6)}, ${lat.toFixed(6)}
            </div>
          </div>
        </div>
      `,
      offset: [0, -30]
    });
    infoWindow.open(mapInstance.value, coord);
  }
  
  console.log('【搜索】选中地点:', place.name, coord);
};

// 清空搜索
const clearSearch = () => {
  searchKeyword.value = "";
  searchResults.value = [];
  showSearchResults.value = false;
  selectedPlace.value = null;
  if (searchMarker.value && mapInstance.value) {
    mapInstance.value.remove(searchMarker.value);
    searchMarker.value = null;
  }
};

// 键盘事件
const handleSearchKeyup = (e: KeyboardEvent) => {
  if (e.key === 'Enter') {
    handleSearch();
  } else if (e.key === 'Escape') {
    showSearchResults.value = false;
  }
};

// 坐标解析
function parseCoordi(coordi: any): number[] | null {
  if (!coordi) return null;
  
  if (Array.isArray(coordi) && coordi.length === 2) {
    const [lng, lat] = coordi;
    if (typeof lng === 'number' && typeof lat === 'number') {
      return [lng, lat];
    }
  }
  
  if (typeof coordi === 'object') {
    const lng = coordi.lng ?? coordi.longitude;
    const lat = coordi.lat ?? coordi.latitude;
    if (typeof lng === 'number' && typeof lat === 'number') {
      return [lng, lat];
    }
  }
  
  return null;
}

// 提取设备
function extractDevicesFromTree(nodes: MapTreeNode[], result: any[] = []) {
  if (!Array.isArray(nodes)) return result;
  
  nodes.forEach(node => {
    if (node.device) {
      Object.entries(node.device).forEach(([type, devList]: [string, any]) => {
        if (Array.isArray(devList)) {
          devList.forEach((dev: any) => {
            const coordiArray = parseCoordi(dev.coordi);
            if (coordiArray) {
              result.push({
                id: dev.id,
                name: dev.name,
                type: type,
                coordi: coordiArray,
                code: dev.code,
                status: dev.status,
                deviceTypeLabel: deviceTypeConfig[type]?.label || '未知设备'
              });
            }
          });
        }
      });
    }
    
    if (node.children && node.children.length > 0) {
      extractDevicesFromTree(node.children, result);
    }
  });
  
  return result;
}

// 加载设备
async function loadDevices() {
  console.log("【加载】开始加载设备...");
  loading.value = true;
  
  try {
    const response = await generalDeviceAPI.getDevicesListTree();
    
    if (response.code === 0 && response.data) {
      const allDevices = extractDevicesFromTree(response.data);
      devices.value = allDevices;
      console.log("【加载】提取到设备:", allDevices.length, "个");
      
      if (allDevices.length > 0) {
        setTimeout(() => {
          selectDevice(allDevices[0]);
        }, 500);
      }
    }
  } catch (error) {
    console.error("【加载】失败:", error);
  } finally {
    loading.value = false;
  }
}

// 选中设备
function selectDevice(device: any) {
  selectedDevice.value = device;
  showInfoWindow.value = true;
  center.value = [...device.coordi];
  zoom.value = 16;
  console.log("【选中】设备:", device.name, "坐标:", device.coordi);
}

// 点击设备列表项
function handleDeviceClick(device: any) {
  if (selectedDevice.value?.id === device.id) return;
  selectDevice(device);
  
  nextTick(() => {
    if (mapRef.value) {
      try {
        const map = mapRef.value.$$getInstance?.() || mapRef.value;
        if (map && map.setCenter) {
          map.setCenter(device.coordi, true);
          map.setZoom(16);
        }
      } catch (e) {
        console.warn("【地图】动画切换失败:", e);
      }
    }
  });
}

// 显示全部设备
function showAllDevices() {
  if (devices.value.length === 0) return;
  
  if (devices.value.length === 1) {
    handleDeviceClick(devices.value[0]);
    return;
  }
  
  const lngs = devices.value.map(d => d.coordi[0]);
  const lats = devices.value.map(d => d.coordi[1]);
  
  const minLng = Math.min(...lngs);
  const maxLng = Math.max(...lngs);
  const minLat = Math.min(...lats);
  const maxLat = Math.max(...lats);
  
  center.value = [(minLng + maxLng) / 2, (minLat + maxLat) / 2];
  
  const maxDiff = Math.max(maxLng - minLng, maxLat - minLat);
  if (maxDiff < 0.01) zoom.value = 16;
  else if (maxDiff < 0.05) zoom.value = 14;
  else if (maxDiff < 0.1) zoom.value = 13;
  else if (maxDiff < 0.5) zoom.value = 11;
  else zoom.value = 10;
  
  selectedDevice.value = null;
  showInfoWindow.value = false;
}

// 获取状态文本
function getStatusText(status?: string) {
  switch (status) {
    case 'on': return '在线';
    case 'off': return '离线';
    default: return status || '未知';
  }
}

// 地图初始化完成回调
const handleMapInit = (map: any) => {
  mapInstance.value = map;
  console.log('🗺️ 地图初始化完成');
  initPlaceSearch();
};

onMounted(() => {
  loadDevices();
});
</script>

<template>
  <div class="map-wrapper">
    <!-- ==================== 新增：地点搜索框 ==================== -->
    <div class="place-search-container">
      <div class="search-input-wrapper">
        <el-input
          v-model="searchKeyword"
          placeholder="搜索地点、建筑、道路..."
          clearable
          @clear="clearSearch"
          @keyup="handleSearchKeyup"
          @focus="searchResults.length > 0 && (showSearchResults = true)"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
          <template #append>
            <el-button type="primary" @click="handleSearch" :loading="searchLoading">
              搜索
            </el-button>
          </template>
        </el-input>
        
        <!-- 搜索结果下拉列表 -->
        <transition name="el-zoom-in-top">
          <div v-if="showSearchResults && searchResults.length > 0" class="search-results-dropdown">
            <div class="search-results-header">
              <span>搜索结果 ({{ searchResults.length }})</span>
              <el-icon class="close-btn" @click="showSearchResults = false"><Close /></el-icon>
            </div>
            <div class="search-results-list">
              <div 
                v-for="(item, index) in searchResults" 
                :key="index"
                class="search-result-item"
                @click="selectPlace(item)"
              >
                <div class="result-icon">📍</div>
                <div class="result-content">
                  <div class="result-name">{{ item.name }}</div>
                  <div class="result-address">{{ item.address || '暂无地址信息' }}</div>
                  <div class="result-coords">
                    {{ parseFloat(item.location.lng).toFixed(4) }}, {{ parseFloat(item.location.lat).toFixed(4) }}
                  </div>
                </div>
                <el-icon class="result-arrow"><ArrowRight /></el-icon>
              </div>
            </div>
          </div>
          
          <!-- 无结果提示 -->
          <div v-else-if="showSearchResults && !searchLoading && searchKeyword" class="search-results-dropdown empty">
            <el-empty description="未找到相关地点" :image-size="60" />
          </div>
        </transition>
      </div>
    </div>

    <!-- 悬浮设备面板 -->
    <div :class="['floating-device-panel', { collapsed: isPanelCollapsed }]">
      <!-- 折叠按钮 -->
      <div class="collapse-btn" @click="togglePanel">
        <el-icon><ArrowLeft v-if="!isPanelCollapsed" /><ArrowRight v-else /></el-icon>
      </div>
      
      <!-- 面板内容 -->
      <div class="panel-content" v-show="!isPanelCollapsed">
        <div class="panel-header">
          <div class="header-title">
            <el-icon class="header-icon"><Location /></el-icon>
            <span>设备列表</span>
          </div>
          <span class="device-count">{{ devices.length }}个</span>
        </div>
        
        <div v-if="loading" class="panel-loading">
          <el-icon class="is-loading"><Loading /></el-icon>
          <span>加载中...</span>
        </div>
        
        <div v-else-if="devices.length === 0" class="panel-empty">
          <el-icon><MapLocation /></el-icon>
          <span>暂无设备</span>
        </div>
        
        <div v-else class="device-list">
          <div 
            v-for="device in devices" 
            :key="device.id"
            :class="['device-card', { active: selectedDevice?.id === device.id }]"
            @click="handleDeviceClick(device)"
          >
            <div class="device-color-bar" :style="{ backgroundColor: deviceTypeConfig[device.type]?.color || '#909399' }"></div>
            
            <div class="device-info">
              <div class="device-name-row">
                <span class="device-name">{{ device.name }}</span>
                <span v-if="device.status" :class="['status-badge', device.status]">
                  {{ getStatusText(device.status) }}
                </span>
              </div>
              <div class="device-type-tag" :style="{ color: deviceTypeConfig[device.type]?.color || '#909399' }">
                {{ device.deviceTypeLabel }}
              </div>
            </div>
          </div>
        </div>
        
        <!-- 底部操作 -->
        <div class="panel-footer" v-if="devices.length > 1">
          <el-button type="primary" size="small" plain @click="showAllDevices" style="width: 100%;">
            <el-icon><View /></el-icon>
            <span>显示全部位置</span>
          </el-button>
        </div>
      </div>
      
      <!-- 折叠状态显示 -->
      <div class="collapsed-hint" v-show="isPanelCollapsed">
        <el-icon class="collapsed-icon"><Location /></el-icon>
        <span class="collapsed-count">{{ devices.length }}</span>
      </div>
    </div>

    <!-- 地图区域 -->
    <div class="map-full-area">
      <el-amap 
        ref="mapRef"
        :center="center" 
        :zoom="zoom"
        :resize-enable="true"
        :expand-zoom-range="true"
        view-mode="2D"
        @init="handleMapInit"
      >
        <el-amap-marker
          v-if="selectedDevice"
          :key="selectedDevice.id"
          :position="selectedDevice.coordi"
          :title="selectedDevice.name"
          :label="{
            content: selectedDevice.name,
            offset: [0, -35],
            direction: 'top'
          }"
          :icon="{
            path: 'M12,2C8.13,2 5,5.13 5,9c0,5.25 7,13 7,13s7,-7.75 7,-13c0,-3.87 -3.13,-7 -7,-7z',
            fillColor: deviceTypeConfig[selectedDevice.type]?.color || '#909399',
            fillOpacity: 1,
            strokeColor: '#fff',
            strokeWeight: 2,
            scale: 1.8
          }"
          :offset="[-15, -30]"
          animation="AMAP_ANIMATION_DROP"
        />
        
        <el-amap-info-window
          v-if="selectedDevice"
          :position="selectedDevice.coordi"
          :visible="showInfoWindow"
          :offset="[0, -35]"
          :close-when-click-map="true"
        >
          <div class="info-window-modern">
            <div class="info-header" :style="{ backgroundColor: deviceTypeConfig[selectedDevice.type]?.color || '#909399' }">
              <span class="info-title">{{ selectedDevice.name }}</span>
            </div>
            <div class="info-body">
              <div class="info-row">
                <span class="label">类型</span>
                <span class="value type-tag">{{ selectedDevice.deviceTypeLabel }}</span>
              </div>
              <div class="info-row" v-if="selectedDevice.code">
                <span class="label">编号</span>
                <span class="value">{{ selectedDevice.code }}</span>
              </div>
              <div class="info-row">
                <span class="label">坐标</span>
                <span class="value coords">{{ selectedDevice.coordi[0].toFixed(5) }}, {{ selectedDevice.coordi[1].toFixed(5) }}</span>
              </div>
            </div>
          </div>
        </el-amap-info-window>
      </el-amap>
      
      <!-- 地图状态栏 -->
      <div class="map-status-bar" v-if="selectedDevice">
        <div class="status-item">
          <el-icon><Location /></el-icon>
          <span>{{ selectedDevice.name }}</span>
        </div>
        <div class="status-divider"></div>
        <div class="status-item coords">
          {{ selectedDevice.coordi[0].toFixed(4) }}, {{ selectedDevice.coordi[1].toFixed(4) }}
        </div>
        <div class="status-divider"></div>
        <div class="status-item zoom">
          <el-icon><View /></el-icon>
          <span>zoom: {{ zoom }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.map-wrapper {
  position: relative;
  width: 100%;
  height: 100%;
  overflow: hidden;
}

/* ==================== 新增：地点搜索样式 ==================== */
.place-search-container {
  position: absolute;
  top: 20px;
  right: 20px;
  z-index: 1001;
  width: 360px;
}

.search-input-wrapper {
  position: relative;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
  padding: 12px;
  border: 1px solid rgba(255, 255, 255, 0.6);
}

.search-input-wrapper :deep(.el-input__wrapper) {
  background: #f5f7fa;
  box-shadow: 0 0 0 1px #dcdfe6 inset;
  border-radius: 8px;
}

.search-input-wrapper :deep(.el-input__wrapper.is-focus) {
  box-shadow: 0 0 0 1px #409eff inset;
  background: #fff;
}

.search-input-wrapper :deep(.el-input-group__append) {
  background: #409eff;
  border-color: #409eff;
  color: #fff;
  border-radius: 0 8px 8px 0;
  padding: 0 16px;
}

.search-input-wrapper :deep(.el-input-group__append .el-button) {
  color: #fff;
  font-weight: 500;
}

/* 搜索结果下拉框 */
.search-results-dropdown {
  position: absolute;
  top: calc(100% + 8px);
  left: 0;
  right: 0;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.12);
  max-height: 400px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  animation: slideDown 0.2s ease-out;
}

@keyframes slideDown {
  from {
    opacity: 0;
    transform: translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.search-results-dropdown.empty {
  padding: 20px;
}

.search-results-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  border-bottom: 1px solid #ebeef5;
  font-size: 13px;
  color: #909399;
  font-weight: 500;
}

.close-btn {
  cursor: pointer;
  padding: 4px;
  border-radius: 4px;
  transition: all 0.2s;
}

.close-btn:hover {
  background: #f5f7fa;
  color: #f56c6c;
}

.search-results-list {
  overflow-y: auto;
  max-height: 350px;
}

.search-result-item {
  display: flex;
  align-items: flex-start;
  padding: 14px 16px;
  cursor: pointer;
  border-bottom: 1px solid #f5f7fa;
  transition: all 0.2s;
  gap: 12px;
}

.search-result-item:last-child {
  border-bottom: none;
}

.search-result-item:hover {
  background: #f5f7fa;
}

.result-icon {
  font-size: 20px;
  flex-shrink: 0;
  margin-top: 2px;
}

.result-content {
  flex: 1;
  min-width: 0;
}

.result-name {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 4px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.result-address {
  font-size: 12px;
  color: #606266;
  line-height: 1.4;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  margin-bottom: 4px;
}

.result-coords {
  font-size: 11px;
  color: #909399;
  font-family: 'Courier New', monospace;
  background: #f5f7fa;
  padding: 2px 6px;
  border-radius: 4px;
  display: inline-block;
}

.result-arrow {
  color: #c0c4cc;
  font-size: 14px;
  margin-top: 4px;
  opacity: 0;
  transition: all 0.2s;
}

.search-result-item:hover .result-arrow {
  opacity: 1;
  color: #409eff;
  transform: translateX(4px);
}

/* 悬浮设备面板 */
.floating-device-panel {
  position: absolute;
  left: 20px;
  top: 20px;
  z-index: 1000;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  border-radius: 16px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.12), 0 2px 8px rgba(0, 0, 0, 0.08);
  border: 1px solid rgba(255, 255, 255, 0.6);
  max-height: calc(100% - 40px);
  display: flex;
  flex-direction: column;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  min-width: 280px;
}

.floating-device-panel.collapsed {
  min-width: auto;
  width: 48px;
  height: 48px;
  border-radius: 50%;
  cursor: pointer;
}

.collapse-btn {
  position: absolute;
  right: -12px;
  top: 50%;
  transform: translateY(-50%);
  width: 24px;
  height: 24px;
  background: #fff;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
  cursor: pointer;
  z-index: 10;
  color: #606266;
  font-size: 12px;
  transition: all 0.2s;
}

.collapse-btn:hover {
  background: #f5f7fa;
  transform: translateY(-50%) scale(1.1);
}

.floating-device-panel.collapsed .collapse-btn {
  right: 50%;
  top: 50%;
  transform: translate(50%, -50%);
}

.collapsed-hint {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
  height: 100%;
  position: relative;
}

.collapsed-icon {
  font-size: 20px;
  color: #409eff;
}

.collapsed-count {
  position: absolute;
  top: -2px;
  right: -2px;
  background: #f56c6c;
  color: white;
  font-size: 11px;
  padding: 2px 6px;
  border-radius: 10px;
  font-weight: bold;
  border: 2px solid white;
}

.panel-content {
  display: flex;
  flex-direction: column;
  max-height: 100%;
  overflow: hidden;
}

.panel-header {
  padding: 16px 20px;
  border-bottom: 1px solid rgba(0, 0, 0, 0.06);
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: linear-gradient(135deg, #f5f7fa 0%, #ffffff 100%);
  border-radius: 16px 16px 0 0;
}

.header-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.header-icon {
  color: #409eff;
  font-size: 18px;
}

.device-count {
  background: #e6f7ff;
  color: #409eff;
  padding: 2px 10px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 600;
}

.panel-loading,
.panel-empty {
  padding: 40px 20px;
  text-align: center;
  color: #909399;
  font-size: 14px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}

.panel-empty {
  color: #c0c4cc;
}

.device-list {
  flex: 1;
  overflow-y: auto;
  padding: 12px;
  max-height: 400px;
}

.device-card {
  display: flex;
  align-items: center;
  padding: 14px;
  margin-bottom: 10px;
  background: #fafbfc;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.25s ease;
  border: 2px solid transparent;
  position: relative;
  overflow: hidden;
}

.device-card:hover {
  background: #f0f2f5;
  transform: translateX(4px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}

.device-card.active {
  background: #ecf5ff;
  border-color: #409eff;
  box-shadow: 0 4px 16px rgba(64, 158, 255, 0.2);
}

.device-color-bar {
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 4px;
}

.device-info {
  flex: 1;
  margin-left: 8px;
  min-width: 0;
}

.device-name-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 6px;
}

.device-name {
  font-weight: 600;
  color: #303133;
  font-size: 14px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  flex: 1;
}

.status-badge {
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 11px;
  font-weight: 500;
  margin-left: 8px;
  flex-shrink: 0;
}

.status-badge.on {
  background: rgba(103, 194, 58, 0.15);
  color: #67c23a;
}

.status-badge.off {
  background: rgba(245, 108, 108, 0.15);
  color: #f56c6c;
}

.device-type-tag {
  font-size: 12px;
  font-weight: 500;
}

.panel-footer {
  padding: 12px 16px 16px;
  border-top: 1px solid rgba(0, 0, 0, 0.06);
}

.map-full-area {
  width: 100%;
  height: 100%;
  position: relative;
  background: #f0f2f5;
}

.map-status-bar {
  position: absolute;
  bottom: 24px;
  left: 50%;
  transform: translateX(-50%);
  background: rgba(0, 0, 0, 0.75);
  backdrop-filter: blur(10px);
  color: #fff;
  padding: 10px 24px;
  border-radius: 24px;
  font-size: 13px;
  display: flex;
  align-items: center;
  gap: 16px;
  z-index: 100;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.status-item {
  display: flex;
  align-items: center;
  gap: 6px;
  white-space: nowrap;
}

.status-item.coords {
  font-family: 'Courier New', monospace;
  color: #a0cfff;
  font-size: 12px;
}

.status-divider {
  width: 1px;
  height: 14px;
  background: rgba(255, 255, 255, 0.3);
}

.info-window-modern {
  min-width: 200px;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
}

.info-header {
  padding: 12px 16px;
  color: white;
  font-weight: 600;
  font-size: 15px;
}

.info-body {
  padding: 16px;
  background: white;
}

.info-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
  font-size: 13px;
}

.info-row:last-child {
  margin-bottom: 0;
}

.info-row .label {
  color: #909399;
  font-weight: 500;
}

.info-row .value {
  color: #303133;
  font-weight: 600;
}

.info-row .type-tag {
  padding: 2px 10px;
  border-radius: 10px;
  background: #f5f7fa;
  font-size: 12px;
}

.info-row .coords {
  font-family: 'Courier New', monospace;
  color: #409eff;
  font-size: 12px;
}

/* 滚动条美化 */
.device-list::-webkit-scrollbar,
.search-results-list::-webkit-scrollbar {
  width: 6px;
}

.device-list::-webkit-scrollbar-track,
.search-results-list::-webkit-scrollbar-track {
  background: transparent;
}

.device-list::-webkit-scrollbar-thumb,
.search-results-list::-webkit-scrollbar-thumb {
  background: #c0c4cc;
  border-radius: 3px;
}

.device-list::-webkit-scrollbar-thumb:hover,
.search-results-list::-webkit-scrollbar-thumb:hover {
  background: #909399;
}

/* 响应式 */
@media (max-width: 768px) {
  .place-search-container {
    width: calc(100% - 40px);
    left: 20px;
    right: 20px;
    top: 80px; /* 避开设备面板 */
  }
  
  .floating-device-panel {
    left: 10px;
    top: 10px;
    max-height: calc(100% - 20px);
    min-width: 240px;
  }
  
  .map-status-bar {
    font-size: 12px;
    padding: 8px 16px;
    gap: 12px;
    bottom: 20px;
  }
}
</style>