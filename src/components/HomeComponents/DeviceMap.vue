<template>
  <div class="device-map-container">
    <el-amap
      ref="mapRef"
      :center="center"
      :zoom="zoom"
      :map-style="mapStyle"
      :resize-enable="true"
      @init="handleMapInit"
      @click="handleMapClick"
    >
      <!-- 设备标记点 - 根据类型显示不同颜色 -->
      <el-amap-marker
        v-for="device in devices"
        :key="device.id"
        :position="formatPosition(device.coordi)"
        :content="getMarkerContent(device)"
        :offset="[-15, -30]"
        :title="device.name"
        clickable
        @click="handleMarkerClick(device)"
      />

      <!-- 选中设备的信息窗体 -->
      <el-amap-info-window
        v-if="selectedDevice && infoWindowVisible"
        :position="selectedDevice.coordi"
        :visible="true"
        :offset="[0, -35]"
        :close-when-click-map="true"
        @close="infoWindowVisible = false"
      >
        <div class="cyber-info-window">
          <div class="info-header" :class="selectedDevice.type">
            <span class="device-type-icon">{{
              getTypeIcon(selectedDevice.type)
            }}</span>
            <h4>{{ selectedDevice.name }}</h4>
            <span
              class="status-dot"
              :class="selectedDevice.status || 'off'"
            ></span>
          </div>
          <div class="info-body">
            <div class="info-row">
              <span class="label">设备编码</span>
              <span class="value code">{{
                selectedDevice.code || selectedDevice.id
              }}</span>
            </div>
            <div class="info-row">
              <span class="label">类型</span>
              <span class="value type" :class="selectedDevice.type">
                {{ deviceTypeLabel[selectedDevice.type] }}
              </span>
            </div>
            <div class="info-row">
              <span class="label">坐标</span>
              <span class="value coord">
                {{ selectedDevice.coordi[0].toFixed(4) }},
                {{ selectedDevice.coordi[1].toFixed(4) }}
              </span>
            </div>
            <div class="info-actions">
              <button class="cyber-btn-sm" @click="handleViewDetail">
                查看详情 →
              </button>
            </div>
          </div>
        </div>
      </el-amap-info-window>
    </el-amap>

    <!-- 地图控制按钮 -->
    <div class="map-controls">
      <div class="control-btn" @click="handleZoomIn" title="放大">
        <el-icon><Plus /></el-icon>
      </div>
      <div class="control-btn" @click="handleZoomOut" title="缩小">
        <el-icon><Minus /></el-icon>
      </div>
      <div class="control-btn" @click="handleFitView" title="适应视图">
        <el-icon><Aim /></el-icon>
      </div>
    </div>

    <!-- 图例 -->
    <div class="map-legend glass">
      <div class="legend-title">设备图例</div>
      <div class="legend-item" v-for="(config, type) in typeConfig" :key="type">
        <span
          class="legend-dot"
          :style="{
            background: config.color,
            boxShadow: `0 0 8px ${config.color}`,
          }"
        ></span>
        <span>{{ config.label }}</span>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from "vue";
import { Plus, Minus, Aim } from "@element-plus/icons-vue";

interface Device {
  id: string;
  name: string;
  code?: string;
  type: string;
  coordi: number[];
  status?: string;
  [key: string]: any;
}

const props = defineProps<{
  devices: Device[];
  selectedDevice?: Device | null;
}>();

const emit = defineEmits<{
  (e: "marker-click", device: Device): void;
  (e: "map-init", map: any): void;
}>();

const mapRef = ref<any>(null);
const mapInstance = ref<any>(null);
const center = ref([102.71, 25.08]);
const zoom = ref(12);
const infoWindowVisible = ref(true);

const typeConfig: Record<
  string,
  { color: string; label: string; icon: string }
> = {
  tn_device: { color: "#409EFF", label: "天牛", icon: "●" },
  fe_device: { color: "#67C23A", label: "飞蛾", icon: "▲" },
  wt_device: { color: "#E6A23C", label: "气象", icon: "■" },
  yb_device: { color: "#F56C6C", label: "测报灯", icon: "◆" },
};

const deviceTypeLabel: Record<string, string> = {
  tn_device: "天牛监测",
  fe_device: "飞蛾监测",
  wt_device: "气象监测",
  yb_device: "智能测报灯",
};

const mapStyle = ref("amap://styles/dark");

// 监听选中设备变化，移动地图中心
watch(() => props.devices, (newDevices) => {
  console.log('地图设备更新:', newDevices?.length || 0);
  // 过滤掉无效坐标的设备
  const validDevices = newDevices?.filter(d => {
    const pos = formatPosition(d.coordi);
    return pos[0] !== 0 && pos[1] !== 0;
  });
  console.log('有效坐标设备:', validDevices?.length || 0);
}, { deep: true, immediate: true });



function handleMapInit(map: any) {
  mapInstance.value = map;
  emit("map-init", map);

  // 添加自定义样式
  if (window.AMap) {
    // 尝试设置深色主题
    map.setMapStyle("amap://styles/darkblue");
  }
}

// 修复1：getMarkerIcon 直接返回 base64 字符串，而不是对象
function getMarkerIcon(device: Device): string {
  const config = typeConfig[device.type] || typeConfig.tn_device;
  const isSelected = props.selectedDevice?.id === device.id;
  const size = isSelected ? 40 : 30;
  const color = config.color;

  // 直接返回 base64 URL 字符串
  return `data:image/svg+xml;base64,${btoa(`
    <svg width="${size}" height="${
    size * 1.2
  }" viewBox="0 0 30 36" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <filter id="glow-${device.id}">
          <feGaussianBlur stdDeviation="2.5" result="coloredBlur"/>
          <feMerge>
            <feMergeNode in="coloredBlur"/>
            <feMergeNode in="SourceGraphic"/>
          </feMerge>
        </filter>
      </defs>
      <path d="M15 0C6.716 0 0 6.716 0 15c0 15 15 21 15 21s15-6 15-21c0-8.284-6.716-15-15-15z" 
            fill="${color}" 
            filter="url(#glow-${device.id})"
            stroke="${isSelected ? "#fff" : "none"}"
            stroke-width="${isSelected ? "2" : "0"}"/>
      <circle cx="15" cy="15" r="6" fill="#fff"/>
    </svg>
  `)}`;
}

function getTypeIcon(type: string) {
  return typeConfig[type]?.icon || "●";
}

function handleMarkerClick(device: Device) {
  emit("marker-click", device);
}

function handleMapClick() {
  // 点击地图空白处可以关闭信息窗体或执行其他逻辑
}

function handleViewDetail() {
  if (props.selectedDevice) {
    emit("marker-click", props.selectedDevice);
  }
}

function handleZoomIn() {
  if (mapInstance.value) {
    mapInstance.value.zoomIn();
  }
}

function handleZoomOut() {
  if (mapInstance.value) {
    mapInstance.value.zoomOut();
  }
}

function getMarkerContent(device: Device): string {
  const config = typeConfig[device.type] || typeConfig.tn_device;
  const isSelected = props.selectedDevice?.id === device.id;
  const size = isSelected ? 36 : 28;
  const color = config.color;
  
  // 使用 toMap.vue 风格的 SVG 标记（水滴形状）
  return `
    <div style="
      width: ${size}px;
      height: ${size * 1.2}px;
      position: relative;
      transform: translate(-50%, -100%);
      filter: drop-shadow(0 2px 6px ${color}80);
      cursor: pointer;
      transition: all 0.3s;
    ">
      <svg width="100%" height="100%" viewBox="0 0 24 30" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path 
          d="M12 0C5.373 0 0 5.373 0 12c0 12 12 18 12 18s12-6 12-18C24 5.373 18.627 0 12 0z" 
          fill="${color}"
          stroke="${isSelected ? '#ffffff' : 'none'}"
          stroke-width="${isSelected ? '3' : '0'}"
        />
        <circle cx="12" cy="12" r="5" fill="white"/>
      </svg>
      ${isSelected ? `<div style="
        position: absolute;
        bottom: -20px;
        left: 50%;
        transform: translateX(-50%);
        background: ${color};
        color: white;
        padding: 2px 8px;
        border-radius: 4px;
        font-size: 12px;
        white-space: nowrap;
        font-weight: bold;
        box-shadow: 0 2px 8px rgba(0,0,0,0.3);
      ">${device.name}</div>` : ''}
    </div>
  `;
}

function formatPosition(coordi: any): [number, number] {
  if (!coordi) return [0, 0];
  if (Array.isArray(coordi) && coordi.length >= 2) {
    return [Number(coordi[0]) || 0, Number(coordi[1]) || 0];
  }
  if (typeof coordi === 'object' && coordi !== null) {
    const lng = coordi.lng ?? coordi.longitude;
    const lat = coordi.lat ?? coordi.latitude;
    if (lng !== undefined && lat !== undefined) {
      return [Number(lng), Number(lat)];
    }
  }
  return [0, 0];
}

function handleFitView() {
  if (!mapInstance.value || props.devices.length === 0) return;

  if (props.devices.length === 1) {
    center.value = [...props.devices[0].coordi];
    zoom.value = 16;
    return;
  }

  // 计算边界
  const lngs = props.devices.map((d) => d.coordi[0]);
  const lats = props.devices.map((d) => d.coordi[1]);
  const minLng = Math.min(...lngs);
  const maxLng = Math.max(...lngs);
  const minLat = Math.min(...lats);
  const maxLat = Math.max(...lats);

  if (mapInstance.value.setBounds) {
    const bounds = new window.AMap.Bounds([minLng, minLat], [maxLng, maxLat]);
    mapInstance.value.setBounds(bounds);
  } else {
    center.value = [(minLng + maxLng) / 2, (minLat + maxLat) / 2];
    const maxDiff = Math.max(maxLng - minLng, maxLat - minLat);
    zoom.value = maxDiff < 0.01 ? 16 : maxDiff < 0.1 ? 13 : 11;
  }
}

// 暴露方法给父组件
defineExpose({
  setCenter: (coord: number[]) => {
    center.value = coord;
  },
  setZoom: (z: number) => {
    zoom.value = z;
  },
  getMapInstance: () => mapInstance.value,
  
  // 新增：平滑跳转到指定设备
  panToDevice: (device: Device) => {
    if (!mapInstance.value || !device.coordi) return;
    
    const coord = formatPosition(device.coordi);
    if (coord[0] === 0 && coord[1] === 0) return;
    
    // 使用地图实例的 setCenter 并传入 true 启用动画
    mapInstance.value.setCenter(coord, true);
    mapInstance.value.setZoom(16, true);
  },
  
  // 新增：平滑跳转到坐标（用于地区节点）
  panToCoord: (coord: number[]) => {
    if (!mapInstance.value) return;
    mapInstance.value.setCenter(coord, true);
    mapInstance.value.setZoom(14, true); // 地区用 14 级，设备用 16 级
  }
});
</script>

<style scoped lang="scss">
.device-map-container {
  width: 100%;
  height: 100%;
  position: relative;
  border-radius: 0 0 12px 12px;
  overflow: hidden;
  background: #0a192f;

  :deep(.amap-container) {
    background: #0a192f !important;
  }
}

.cyber-info-window {
  min-width: 220px;
  background: rgba(10, 25, 47, 0.95);
  border: 1px solid #00f2ff;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 0 20px rgba(0, 242, 255, 0.3);
  font-family: "Segoe UI", sans-serif;

  .info-header {
    background: rgba(0, 242, 255, 0.1);
    padding: 12px 16px;
    display: flex;
    align-items: center;
    gap: 10px;
    border-bottom: 1px solid rgba(0, 242, 255, 0.3);
    position: relative;

    &.tn_device {
      border-left: 4px solid #409eff;
    }
    &.fe_device {
      border-left: 4px solid #67c23a;
    }
    &.wt_device {
      border-left: 4px solid #e6a23c;
    }
    &.yb_device {
      border-left: 4px solid #f56c6c;
    }

    .device-type-icon {
      font-size: 16px;
      color: #00f2ff;
    }

    h4 {
      margin: 0;
      color: #e6f1ff;
      font-size: 15px;
      flex: 1;
    }

    .status-dot {
      width: 8px;
      height: 8px;
      border-radius: 50%;

      &.on {
        background: #67c23a;
        box-shadow: 0 0 8px #67c23a;
      }
      &.off {
        background: #f56c6c;
      }
    }
  }

  .info-body {
    padding: 12px 16px;

    .info-row {
      display: flex;
      justify-content: space-between;
      margin-bottom: 8px;
      font-size: 13px;

      .label {
        color: #8896b3;
      }

      .value {
        color: #e6f1ff;
        font-weight: 500;

        &.code {
          font-family: "Courier New", monospace;
          color: #00f2ff;
        }

        &.type {
          padding: 2px 8px;
          border-radius: 4px;
          font-size: 12px;
          background: rgba(0, 0, 0, 0.3);

          &.tn_device {
            color: #409eff;
            border: 1px solid #409eff;
          }
          &.fe_device {
            color: #67c23a;
            border: 1px solid #67c23a;
          }
          &.wt_device {
            color: #e6a23c;
            border: 1px solid #e6a23c;
          }
          &.yb_device {
            color: #f56c6c;
            border: 1px solid #f56c6c;
          }
        }

        &.coord {
          font-family: monospace;
          font-size: 12px;
          color: #00c6ff;
        }
      }
    }

    .info-actions {
      margin-top: 12px;
      padding-top: 12px;
      border-top: 1px solid rgba(255, 255, 255, 0.1);

      .cyber-btn-sm {
        width: 100%;
        padding: 8px;
        background: linear-gradient(
          90deg,
          rgba(0, 242, 255, 0.2),
          rgba(0, 198, 255, 0.2)
        );
        border: 1px solid #00f2ff;
        color: #00f2ff;
        border-radius: 4px;
        cursor: pointer;
        font-size: 13px;
        transition: all 0.3s;

        &:hover {
          background: rgba(0, 242, 255, 0.3);
          box-shadow: 0 0 15px rgba(0, 242, 255, 0.4);
        }
      }
    }
  }
}

.map-controls {
  position: absolute;
  right: 16px;
  bottom: 80px;
  display: flex;
  flex-direction: column;
  gap: 8px;
  z-index: 10;

  .control-btn {
    width: 36px;
    height: 36px;
    background: rgba(10, 25, 47, 0.9);
    border: 1px solid rgba(0, 242, 255, 0.4);
    border-radius: 6px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #00f2ff;
    cursor: pointer;
    transition: all 0.3s;
    backdrop-filter: blur(4px);

    &:hover {
      background: rgba(0, 242, 255, 0.2);
      box-shadow: 0 0 15px rgba(0, 242, 255, 0.4);
      transform: translateY(-2px);
    }
  }
}

.map-legend {
  position: absolute;
  left: 16px;
  bottom: 80px;
  padding: 12px;
  border-radius: 8px;
  background: rgba(10, 25, 47, 0.9);
  border: 1px solid rgba(0, 242, 255, 0.2);
  backdrop-filter: blur(10px);
  z-index: 10;

  .legend-title {
    font-size: 12px;
    color: #00f2ff;
    margin-bottom: 8px;
    font-weight: 600;
  }

  .legend-item {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 6px;
    font-size: 12px;
    color: #e6f1ff;

    &:last-child {
      margin-bottom: 0;
    }

    .legend-dot {
      width: 10px;
      height: 10px;
      border-radius: 50%;
    }
  }
}
</style>
