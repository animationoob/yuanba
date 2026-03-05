<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch, nextTick } from 'vue';
import { ElAmap, ElAmapMarker } from '@vuemap/vue-amap';
import { ElMessage } from 'element-plus';
import { Location, CopyDocument, Delete, Search, Close, InfoFilled } from '@element-plus/icons-vue';

interface Coordinate {
  longitude: number;
  latitude: number;
}

interface Props {
  // 初始中心点 [lng, lat]
  center?: number[];
  // 初始缩放级别
  zoom?: number;
  // 是否允许拖拽标记
  draggable?: boolean;
  // 是否显示坐标信息卡片
  showCard?: boolean;
  // 地图高度
  height?: string;
}

const props = withDefaults(defineProps<Props>(), {
  center: () => [102.7146, 25.0664], // 默认昆明市中心
  zoom: 12,
  draggable: true,
  showCard: true,
  height: '500px'
});

const emit = defineEmits<{
  // 坐标变更事件
  (e: 'change', coord: Coordinate): void;
  // 标记点确认事件（点击地图时）
  (e: 'confirm', coord: Coordinate): void;
}>();

// 地图实例
const mapRef = ref<any>(null);
const mapInstance = ref<any>(null);

// 当前标记点坐标
const markerPosition = ref<number[] | null>(null);
const markerRef = ref<any>(null);

// 地图配置
const mapCenter = ref(props.center);
const mapZoom = ref(props.zoom);

// ==================== 地点搜索相关 ====================
const searchKeyword = ref("");
const searchResults = ref<any[]>([]);
const showSearchResults = ref(false);
const searchLoading = ref(false);
const placeSearchInstance = ref<any>(null);
const searchBoxRef = ref<any>(null);

// 初始化地点搜索插件
const initPlaceSearch = () => {
  if (!window.AMap || !mapInstance.value) return;
  
  window.AMap.plugin(['AMap.PlaceSearch'], () => {
    placeSearchInstance.value = new window.AMap.PlaceSearch({
      pageSize: 10,
      pageIndex: 1,
      city: "全国",
      citylimit: false,
      autoFitView: false
    });
    console.log('【MapPicker】PlaceSearch 插件初始化完成');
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
    ElMessage.warning('地图搜索功能初始化中，请稍后');
    return;
  }
  
  searchLoading.value = true;
  showSearchResults.value = true;
  
  placeSearchInstance.value.search(searchKeyword.value, (status: string, result: any) => {
    searchLoading.value = false;
    
    if (status === 'complete' && result.info === 'OK') {
      searchResults.value = result.poiList?.pois || [];
      showSearchResults.value = true; // 确保显示
      console.log('【搜索】找到', searchResults.value.length, '个结果');
    } else {
      searchResults.value = [];
      showSearchResults.value = true; // 显示空状态
      console.log('【搜索】未找到结果');
    }
  });
};

// 选中搜索结果并标注
const selectPlace = (place: any) => {
  if (!place.location) return;
  
  const lng = parseFloat(place.location.lng);
  const lat = parseFloat(place.location.lat);
  const coord: Coordinate = { longitude: lng, latitude: lat };
  
  // 更新标记位置
  markerPosition.value = [lng, lat];
  mapCenter.value = [lng, lat];
  mapZoom.value = 16;
  
  // 关闭搜索结果
  showSearchResults.value = false;
  searchKeyword.value = place.name;
  
  // 触发事件
  emit('change', coord);
  emit('confirm', coord);
  
  ElMessage.success(`已定位到: ${place.name}`);
  
  // 确保地图中心更新
  nextTick(() => {
    if (mapInstance.value) {
      mapInstance.value.setCenter([lng, lat]);
    }
  });
};

// 清空搜索
const clearSearch = () => {
  searchKeyword.value = "";
  searchResults.value = [];
  showSearchResults.value = false;
};

// 键盘事件
const handleSearchKeyup = (e: KeyboardEvent) => {
  if (e.key === 'Enter') {
    handleSearch();
  } else if (e.key === 'Escape') {
    showSearchResults.value = false;
  }
};

// 点击外部关闭搜索结果
const handleClickOutside = (e: MouseEvent) => {
  if (searchBoxRef.value && !searchBoxRef.value.contains(e.target as Node)) {
    showSearchResults.value = false;
  }
};

// 初始化地图
const initMap = (el: any) => {
  mapInstance.value = el;
  console.log('🗺️ 地图初始化完成');
  initPlaceSearch();
  
  // 添加点击外部监听
  document.addEventListener('click', handleClickOutside);
};

// 点击地图事件
const handleMapClick = (e: any) => {
  const lnglat = e.lnglat;
  const coord: Coordinate = {
    longitude: lnglat.getLng(),
    latitude: lnglat.getLat()
  };
  
  // 更新标记点位置
  markerPosition.value = [coord.longitude, coord.latitude];
  
  // 清空搜索关键词（手动点击时）
  searchKeyword.value = "";
  showSearchResults.value = false;
  
  // 触发事件
  emit('change', coord);
  emit('confirm', coord);
  
  ElMessage.success(`已标注坐标: ${coord.longitude.toFixed(6)}, ${coord.latitude.toFixed(6)}`);
};

// 标记点拖拽结束事件
const handleMarkerDragEnd = (e: any) => {
  const lnglat = e.lnglat;
  const coord: Coordinate = {
    longitude: lnglat.getLng(),
    latitude: lnglat.getLat()
  };
  
  markerPosition.value = [coord.longitude, coord.latitude];
  emit('change', coord);
  
  ElMessage.info(`坐标更新: ${coord.longitude.toFixed(6)}, ${coord.latitude.toFixed(6)}`);
};

// 清除标记
const clearMarker = () => {
  markerPosition.value = null;
  searchKeyword.value = "";
  emit('change', { longitude: 0, latitude: 0 });
  ElMessage.info('已清除标记');
};

// 复制坐标到剪贴板
const copyCoordinate = async () => {
  if (!markerPosition.value) return;
  
  const text = `[${markerPosition.value[0].toFixed(6)}, ${markerPosition.value[1].toFixed(6)}]`;
  try {
    await navigator.clipboard.writeText(text);
    ElMessage.success('坐标已复制到剪贴板');
  } catch (err) {
    // 降级方案
    const input = document.createElement('input');
    input.value = text;
    document.body.appendChild(input);
    input.select();
    document.execCommand('copy');
    document.body.removeChild(input);
    ElMessage.success('坐标已复制');
  }
};

// 获取当前坐标（供父组件调用）
const getCoordinate = (): Coordinate | null => {
  if (!markerPosition.value) return null;
  return {
    longitude: markerPosition.value[0],
    latitude: markerPosition.value[1]
  };
};

// 设置坐标（供父组件调用）
const setCoordinate = (lng: number, lat: number) => {
  markerPosition.value = [lng, lat];
  mapCenter.value = [lng, lat];
  emit('change', { longitude: lng, latitude: lat });
};

// 暴露方法给父组件
defineExpose({
  getCoordinate,
  setCoordinate,
  clearMarker
});

// 监听 props.center 变化
watch(() => props.center, (newVal) => {
  if (newVal && newVal.length === 2) {
    mapCenter.value = newVal;
  }
}, { deep: true });

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside);
});
</script>

<template>
  <div class="map-picker-container" :style="{ height: props.height }">
    <!-- 地点搜索框 - 移出 overflow:hidden 的容器 -->
    <div class="place-search-wrapper" ref="searchBoxRef">
      <div class="search-input-box">
        <el-input
          v-model="searchKeyword"
          placeholder="搜索地点、建筑、道路..."
          clearable
          @clear="clearSearch"
          @keyup="handleSearchKeyup"
          @focus="searchResults.length > 0 && (showSearchResults = true)"
          size="large"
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
      </div>
      
      <!-- 搜索结果下拉列表 - 移出 input-box 避免被 overflow:hidden 裁剪 -->
      <transition name="el-zoom-in-top">
        <div v-if="showSearchResults && searchResults.length > 0" class="search-results-dropdown">
          <div class="search-results-header">
            <span>搜索结果 ({{ searchResults.length }})</span>
            <el-icon class="close-btn" @click.stop="showSearchResults = false"><Close /></el-icon>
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
                  {{ parseFloat(item.location.lng).toFixed(5) }}, {{ parseFloat(item.location.lat).toFixed(5) }}
                </div>
              </div>
            </div>
          </div>
        </div>
        
        <!-- 无结果提示 -->
        <div v-else-if="showSearchResults && !searchLoading && searchKeyword" class="search-results-dropdown empty">
          <el-empty description="未找到相关地点" :image-size="60">
            <template #description>
              <div style="color: #909399; font-size: 14px;">未找到 "{{ searchKeyword }}" 相关地点</div>
            </template>
          </el-empty>
        </div>
      </transition>
      
      <!-- 快捷提示 -->
      <div class="search-tip" v-if="!markerPosition && !searchKeyword">
        <el-icon><InfoFilled /></el-icon>
        <span>搜索地点或点击地图标注坐标</span>
      </div>
    </div>

    <!-- 地图主体 -->
    <div class="map-wrapper">
      <el-amap
        ref="mapRef"
        :center="mapCenter"
        :zoom="mapZoom"
        @init="initMap"
        @click="handleMapClick"
        class="amap-container"
      >
        <!-- 标记点 -->
        <el-amap-marker
          v-if="markerPosition"
          ref="markerRef"
          :position="markerPosition"
          :draggable="props.draggable"
          @dragend="handleMarkerDragEnd"
          :icon="{
            image: 'https://webapi.amap.com/theme/v1.3/markers/n/mark_r.png',
            size: [25, 34],
            imageSize: [25, 34]
          }"
          :offset="[-12, -34]"
          animation="AMAP_ANIMATION_DROP"
        />
      </el-amap>
      
      <!-- 操作提示 -->
      <div class="map-tip" v-if="!markerPosition">
        <el-icon><Location /></el-icon>
        <span>点击地图任意位置标注坐标</span>
      </div>
    </div>

    <!-- 坐标信息卡片 - 改为固定宽度居中，避免与搜索框重叠 -->
    <div v-if="props.showCard && markerPosition" class="coordinate-card">
      <div class="card-header">
        <span class="title">
          <el-icon><Location /></el-icon>
          已标注坐标
        </span>
        <el-button-group size="small">
          <el-button type="primary" :icon="CopyDocument" @click="copyCoordinate" text>
            复制
          </el-button>
          <el-button type="danger" :icon="Delete" @click="clearMarker" text>
            清除
          </el-button>
        </el-button-group>
      </div>
      
      <!-- 更紧凑的坐标信息 -->
      <div class="coordinate-info">
        <div class="coord-row">
          <span class="label">经度：</span>
          <span class="value">{{ markerPosition[0].toFixed(6) }}</span>
        </div>
        <div class="coord-row">
          <span class="label">纬度：</span>
          <span class="value">{{ markerPosition[1].toFixed(6) }}</span>
        </div>
        <div class="coord-format">
          <code>[{{ markerPosition[0].toFixed(6) }}, {{ markerPosition[1].toFixed(6) }}]</code>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.map-picker-container {
  position: relative;
  width: 100%;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

/* 搜索框外层容器 */
.place-search-wrapper {
  position: absolute;
  top: 16px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 100;
  width: 90%;
  max-width: 480px;
}

/* 输入框容器 */
.search-input-box {
  position: relative;
  background: rgba(255, 255, 255, 0.98);
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
}

.search-input-box :deep(.el-input__wrapper) {
  background: transparent;
  box-shadow: none;
  padding: 0 16px;
}

.search-input-box :deep(.el-input__inner) {
  height: 48px;
  font-size: 15px;
}

.search-input-box :deep(.el-input-group__append) {
  background: #409eff;
  border: none;
  border-radius: 0 12px 12px 0;
  padding: 0 20px;
  box-shadow: none;
}

.search-input-box :deep(.el-input-group__append .el-button) {
  color: #fff;
  font-weight: 500;
  height: 48px;
  font-size: 15px;
}

/* 搜索结果下拉 */
.search-results-dropdown {
  position: absolute;
  top: calc(100% + 8px);
  left: 0;
  right: 0;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.15);
  max-height: 320px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  animation: slideDown 0.2s ease-out;
  z-index: 101;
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
  background: #f5f7fa;
}

.close-btn {
  cursor: pointer;
  padding: 4px;
  border-radius: 4px;
  transition: all 0.2s;
  font-size: 16px;
}

.close-btn:hover {
  background: #e6e6e6;
  color: #f56c6c;
}

.search-results-list {
  overflow-y: auto;
  max-height: 260px;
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
  background: #f0f2f5;
  padding: 2px 8px;
  border-radius: 4px;
  display: inline-block;
}

/* 快捷提示 */
.search-tip {
  position: absolute;
  top: calc(100% + 8px);
  left: 50%;
  transform: translateX(-50%);
  background: rgba(0, 0, 0, 0.6);
  color: #fff;
  padding: 6px 16px;
  border-radius: 16px;
  font-size: 12px;
  display: flex;
  align-items: center;
  gap: 6px;
  backdrop-filter: blur(10px);
  white-space: nowrap;
  pointer-events: none;
  animation: fadeIn 0.3s ease-out;
  z-index: 99;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateX(-50%) translateY(-5px); }
  to { opacity: 1; transform: translateX(-50%) translateY(0); }
}

.map-wrapper {
  position: relative;
  width: 100%;
  height: 100%;
}

.amap-container {
  width: 100%;
  height: 100%;
}

.map-tip {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  background: rgba(255, 255, 255, 0.95);
  padding: 12px 20px;
  border-radius: 20px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  display: flex;
  align-items: center;
  gap: 8px;
  color: #606266;
  font-size: 14px;
  pointer-events: none;
  z-index: 10;
  backdrop-filter: blur(10px);
}

/* ==================== 修改：坐标卡片改为固定宽度居中 ==================== */
.coordinate-card {
  position: absolute;
  bottom: 20px;
  left: 50%;
  transform: translateX(-50%); /* 水平居中 */
  width: auto;
  min-width: 280px;
  max-width: 320px; /* 限制最大宽度，避免与搜索框重叠 */
  right: auto; /* 移除 right: 20px */
  background: rgba(255, 255, 255, 0.98);
  border-radius: 12px;
  padding: 14px; /* 稍微减小内边距 */
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.12);
  backdrop-filter: blur(10px);
  z-index: 10;
  animation: slideUp 0.3s ease-out;
  border: 1px solid rgba(255, 255, 255, 0.6);
}

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateX(-50%) translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateX(-50%) translateY(0);
  }
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px; /* 减小间距 */
  padding-bottom: 10px;
  border-bottom: 1px solid #ebeef5;
}

.card-header .title {
  display: flex;
  align-items: center;
  gap: 6px;
  font-weight: 600;
  color: #303133;
  font-size: 15px;
}

/* ==================== 修改：更紧凑的坐标信息 ==================== */
.coordinate-info {
  display: flex;
  flex-direction: column;
  gap: 6px; /* 从 8px 减小到 6px */
  font-size: 13px; /* 稍微减小字体 */
}

.coord-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 13px;
  line-height: 1.4; /* 添加行高 */
}

.coord-row .label {
  color: #909399;
  font-size: 12px; /* 标签更小 */
}

.coord-row .value {
  color: #303133;
  font-weight: 500;
  font-family: 'Courier New', monospace;
  font-size: 13px;
}

.coord-format {
  margin-top: 6px; /* 减小间距 */
  padding: 6px 8px; /* 减小内边距 */
  background: #f5f7fa;
  border-radius: 4px;
  text-align: center;
}

.coord-format code {
  font-size: 12px; /* 减小字体 */
  color: #409eff;
  font-family: 'Courier New', monospace;
}

/* 滚动条美化 */
.search-results-list::-webkit-scrollbar {
  width: 6px;
}

.search-results-list::-webkit-scrollbar-track {
  background: transparent;
}

.search-results-list::-webkit-scrollbar-thumb {
  background: #c0c4cc;
  border-radius: 3px;
}

.search-results-list::-webkit-scrollbar-thumb:hover {
  background: #909399;
}

/* 响应式调整 */
@media (max-width: 768px) {
  .place-search-wrapper {
    width: 95%;
    top: 12px;
  }
  
  .search-input-box :deep(.el-input__inner) {
    height: 44px;
  }
  
  /* 移动端卡片宽度调整 */
  .coordinate-card {
    min-width: 260px;
    max-width: 90%;
    bottom: 12px;
    padding: 12px;
  }
}
</style>