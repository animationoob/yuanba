<script setup lang="ts">
import { ref, reactive } from 'vue';
import MapPicker from '@/components/HomeComponents/MapPicker.vue';
import { ElMessage, ElMessageBox } from 'element-plus';
import { MapLocation, Check, Position } from '@element-plus/icons-vue';

// 地图配置
const mapConfig = reactive({
  center: [102.7146, 25.0664], // 昆明
  zoom: 13,
  height: '600px'
});

// 当前选中的坐标
const selectedCoord = ref<{longitude: number; latitude: number} | null>(null);
const mapPickerRef = ref<InstanceType<typeof MapPicker>>();

// 坐标变更回调
const handleCoordinateChange = (coord: {longitude: number; latitude: number}) => {
  selectedCoord.value = coord;
  console.log('坐标变更:', coord);
};

// 坐标确认回调（点击地图时）
const handleCoordinateConfirm = (coord: {longitude: number; latitude: number}) => {
  console.log('坐标确认:', coord);
};

// 手动设置坐标（模拟从后端获取数据）
const setRandomCoordinate = () => {
  // 随机在昆明附近生成坐标
  const lng = 102.7146 + (Math.random() - 0.5) * 0.1;
  const lat = 25.0664 + (Math.random() - 0.5) * 0.1;
  
  mapPickerRef.value?.setCoordinate(lng, lat);
  ElMessage.success('已随机设置坐标');
};

// 获取当前坐标
const getCurrentCoordinate = () => {
  const coord = mapPickerRef.value?.getCoordinate();
  if (coord) {
    ElMessageBox.alert(
      `经度: ${coord.longitude.toFixed(6)}<br>纬度: ${coord.latitude.toFixed(6)}`,
      '当前坐标',
      {
        confirmButtonText: '确定',
        dangerouslyUseHTMLString: true
      }
    );
  } else {
    ElMessage.warning('地图上尚未标注坐标');
  }
};

// 清除坐标
const clearCoordinate = () => {
  mapPickerRef.value?.clearMarker();
  selectedCoord.value = null;
};

// 提交到后端（模拟）
const submitToBackend = async () => {
  if (!selectedCoord.value) {
    ElMessage.error('请先标注坐标');
    return;
  }
  
  const payload = {
    deviceId: 'DEV_' + Date.now(),
    location: selectedCoord.value,
    timestamp: new Date().toISOString()
  };
  
  console.log('提交数据:', payload);
  ElMessage.success(`坐标已提交: ${JSON.stringify(payload.location)}`);
};
</script>

<template>
  <div class="demo-container">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2>
        <el-icon><MapLocation /></el-icon>
        地图坐标拾取组件演示
      </h2>
      <p class="subtitle">点击地图任意位置标注坐标，支持拖拽调整位置</p>
    </div>

    <div class="content-wrapper">
      <!-- 左侧：地图组件 -->
      <div class="map-section">
        <div class="section-header">
          <el-tag type="primary" effect="dark">组件区域</el-tag>
          <span class="hint">点击地图标注位置，拖拽标记点微调</span>
        </div>
        
        <MapPicker
          ref="mapPickerRef"
          :center="mapConfig.center"
          :zoom="mapConfig.zoom"
          :height="mapConfig.height"
          :draggable="true"
          :show-card="true"
          @change="handleCoordinateChange"
          @confirm="handleCoordinateConfirm"
        />
      </div>

      <!-- 右侧：操作面板 -->
      <div class="control-panel">
        <el-card class="control-card">
          <template #header>
            <div class="card-header">
              <el-icon><Position /></el-icon>
              <span>操作控制台</span>
            </div>
          </template>

          <!-- 当前坐标显示 -->
          <div class="info-section">
            <h4>当前选中坐标</h4>
            <div v-if="selectedCoord" class="coord-display">
              <div class="coord-item">
                <span class="label">经度：</span>
                <el-tag type="info" size="large">{{ selectedCoord.longitude.toFixed(6) }}</el-tag>
              </div>
              <div class="coord-item">
                <span class="label">纬度：</span>
                <el-tag type="info" size="large">{{ selectedCoord.latitude.toFixed(6) }}</el-tag>
              </div>
              <div class="json-preview">
                <pre>{{ JSON.stringify(selectedCoord, null, 2) }}</pre>
              </div>
            </div>
            <el-empty v-else description="尚未选择坐标" :image-size="80" />
          </div>

          <el-divider />

          <!-- 快捷操作 -->
          <div class="action-section">
            <h4>快捷操作</h4>
            <div class="button-group">
              <el-button type="primary" @click="setRandomCoordinate" :icon="Position">
                随机设置坐标
              </el-button>
              <el-button @click="getCurrentCoordinate" :icon="MapLocation">
                获取坐标
              </el-button>
              <el-button type="danger" plain @click="clearCoordinate" :icon="Position">
                清除标记
              </el-button>
            </div>
          </div>

          <el-divider />

          <!-- 表单提交模拟 -->
          <div class="submit-section">
            <h4>数据提交测试</h4>
            <el-alert
              title="模拟将坐标提交到后端"
              description="实际项目中，这里会将坐标数据与设备信息一起提交"
              type="info"
              :closable="false"
              style="margin-bottom: 12px"
            />
            <el-button 
              type="success" 
              size="large" 
              style="width: 100%"
              @click="submitToBackend"
              :disabled="!selectedCoord"
              :icon="Check"
            >
              提交坐标到后端
            </el-button>
          </div>
        </el-card>

        <!-- 使用说明 -->
        <el-card class="help-card">
          <template #header>
            <span>使用说明</span>
          </template>
          <el-timeline>
            <el-timeline-item type="primary">
              点击地图任意位置添加标记点
            </el-timeline-item>
            <el-timeline-item type="success">
              拖拽标记点可微调位置
            </el-timeline-item>
            <el-timeline-item type="warning">
              点击"复制"按钮可快速复制坐标
            </el-timeline-item>
            <el-timeline-item type="info">
              组件提供 getCoordinate/setCoordinate/clearMarker 方法供父组件调用
            </el-timeline-item>
          </el-timeline>
        </el-card>
      </div>
    </div>
  </div>
</template>

<style scoped>
.demo-container {
  padding: 20px;
  background: #f5f7fa;
  min-height: 100vh;
}

.page-header {
  text-align: center;
  margin-bottom: 30px;
}

.page-header h2 {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  color: #303133;
  margin-bottom: 8px;
  font-size: 28px;
}

.page-header .subtitle {
  color: #909399;
  font-size: 14px;
}

.content-wrapper {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: 20px;
  max-width: 1400px;
  margin: 0 auto;
}

.map-section {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.section-header .hint {
  color: #909399;
  font-size: 13px;
}

.control-panel {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.control-card .card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
  font-size: 16px;
}

.info-section h4,
.action-section h4,
.submit-section h4 {
  margin-bottom: 12px;
  color: #303133;
  font-size: 14px;
}

.coord-display {
  background: #f5f7fa;
  padding: 16px;
  border-radius: 8px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.coord-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.coord-item .label {
  color: #606266;
  font-size: 14px;
}

.json-preview {
  margin-top: 8px;
  padding: 12px;
  background: #2d2d2d;
  border-radius: 6px;
  overflow-x: auto;
}

.json-preview pre {
  margin: 0;
  color: #7ee787;
  font-family: 'Courier New', monospace;
  font-size: 12px;
  line-height: 1.5;
}

.button-group {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.button-group .el-button {
  justify-content: flex-start;
}

.help-card {
  --el-card-padding: 16px;
}

/* 响应式布局 */
@media (max-width: 1024px) {
  .content-wrapper {
    grid-template-columns: 1fr;
  }
  
  .map-section {
    order: 1;
  }
  
  .control-panel {
    order: 2;
  }
}
</style>