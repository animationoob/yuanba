<template>
  <div class="yb-device-manager">
    <div class="page-header">
      <h2 class="page-title">接入测报灯设备</h2>
      <p class="page-desc">从源霸平台选择设备并接入本地系统，设置坐标和位置信息</p>
    </div>

    <div class="content-wrapper">
      <!-- 左侧：设备选择 -->
      <div class="device-panel">
        <div class="panel-header">
          <h3 class="panel-title">选择源霸设备</h3>
          <el-input
            v-model="searchKeyword"
            placeholder="搜索设备编码或名称"
            clearable
            prefix-icon="Search"
            class="search-input"
          />
        </div>

        <div class="device-list-container">
          <el-scrollbar v-if="filteredDevices.length > 0">
            <div
              v-for="device in filteredDevices"
              :key="device.device_code"
              class="device-item"
              :class="{ 
                'is-selected': selectedDevice?.device_code === device.device_code,
                'is-configured': device.is_configured 
              }"
              @click="handleSelectDevice(device)"
            >
              <div class="device-header">
                <span class="device-code">{{ device.device_code }}</span>
                <el-tag 
                  size="small" 
                  :type="device.is_configured ? 'info' : 'success'"
                  effect="plain"
                >
                  {{ device.is_configured ? '已接入' : '未接入' }}
                </el-tag>
              </div>
              <div class="device-name">{{ device.device_name }}</div>
              <div class="device-status">
                <el-icon :class="device.status === 'on' ? 'status-online' : 'status-offline'">
                  <CircleCheck v-if="device.status === 'on'" />
                  <CircleClose v-else />
                </el-icon>
                <span>{{ device.status === 'on' ? '在线' : '离线' }}</span>
              </div>
            </div>
          </el-scrollbar>
          
          <el-empty 
            v-else 
            :description="loading ? '加载中...' : '无匹配设备'" 
            class="empty-state"
          />
        </div>

        <div class="panel-footer">
          <el-statistic title="设备总数" :value="devices.length" />
          <el-statistic title="未接入" :value="unconfiguredCount" value-style="color: #67c23a" />
        </div>
      </div>

      <!-- 右侧：配置表单 -->
      <div class="config-panel">
        <div v-if="!selectedDevice" class="no-selection">
          <el-empty description="请从左侧选择一个未接入的设备">
            <template #image>
              <el-icon :size="60" color="#dcdfe6"><Box /></el-icon>
            </template>
          </el-empty>
        </div>

        <template v-else>
          <div class="selected-device-info">
            <h4>当前选中设备</h4>
            <el-descriptions :column="3" size="small" border>
              <el-descriptions-item label="设备编码">
                {{ selectedDevice.device_code }}
              </el-descriptions-item>
              <el-descriptions-item label="设备名称">
                {{ selectedDevice.device_name }}
              </el-descriptions-item>
              <el-descriptions-item label="在线状态">
                <el-tag :type="selectedDevice.status === 'on' ? 'success' : 'info'" size="small">
                  {{ selectedDevice.status === 'on' ? '在线' : '离线' }}
                </el-tag>
              </el-descriptions-item>
            </el-descriptions>
          </div>

          <el-form
            ref="formRef"
            :model="formData"
            :rules="formRules"
            label-width="100px"
            class="config-form"
          >
            <el-divider>基础信息</el-divider>

            <el-form-item label="设备编码" prop="device_code">
              <el-input v-model="formData.device_code" disabled style="width: 300px" />
            </el-form-item>

            <el-form-item label="自定义名称" prop="custom_name">
              <el-input
                v-model="formData.custom_name"
                placeholder="给设备起个容易识别的名字"
                clearable
                style="width: 300px"
              />
            </el-form-item>

            <el-form-item label="安装位置" prop="position">
              <el-input
                v-model="formData.position"
                placeholder="如：A区东侧、1号大棚等"
                clearable
                style="width: 300px"
              />
            </el-form-item>

            <el-divider>地图定位</el-divider>

            <el-form-item label="设备坐标" prop="coordi">
              <div class="map-picker-wrapper">
                <MapPicker
                  ref="mapPickerRef"
                  :center="defaultMapCenter"
                  :zoom="12"
                  :draggable="true"
                  :show-card="true"
                  height="280px"
                  @change="handleCoordChange"
                  @confirm="handleCoordConfirm"
                />
              </div>
              <div class="form-tip">
                * 点击地图选择设备坐标，支持拖拽微调
                <br>
                * 当前坐标: {{ currentCoordDisplay || '未选择' }}
              </div>
            </el-form-item>

            <el-divider>归属节点</el-divider>

            <el-form-item label="父节点ID" prop="par_node_id">
              <div class="node-selector">
                <el-input-number
                  v-model="formData.par_node_id"
                  :min="0"
                  :precision="0"
                  controls-position="right"
                  style="width: 120px"
                  disabled
                />
                <el-button type="primary" link @click="showTreeDialog = true">
                  <el-icon><MapLocation /></el-icon>
                  选择节点
                </el-button>
              </div>
              <div v-if="selectedNode" class="node-info">
                <div class="node-name">{{ selectedNode.name }}</div>
                <div class="node-path">{{ selectedNode.path }}</div>
              </div>
              <div v-else class="node-empty">
                <el-icon><Warning /></el-icon>
                请选择父节点
              </div>
            </el-form-item>

            <!-- 【新增】安装信息区块 -->
            <el-divider content-position="left">
              <el-icon><Tools /></el-icon>
              安装信息（选填）
            </el-divider>

            <el-form-item label="安装时间" prop="install_time">
              <el-date-picker
                v-model="formData.install_time"
                type="datetime"
                placeholder="选择设备安装时间"
                format="YYYY-MM-DD HH:mm:ss"
                value-format="YYYY-MM-DDTHH:mm:ss"
                style="width: 300px"
              />
            </el-form-item>

            <el-form-item label="安装人员" prop="installer">
              <el-input
                v-model="formData.installer"
                placeholder="如：张三、李四等"
                clearable
                style="width: 300px"
              />
            </el-form-item>

            <el-form-item label="安装地点" prop="install_location">
              <el-input
                v-model="formData.install_location"
                type="textarea"
                :rows="2"
                placeholder="如：江苏省南京市江宁区试验田A区（详细地址，可与上方安装位置不同）"
                clearable
                style="width: 400px"
              />
              <div class="form-tip">详细的设备安装地址，如与"安装位置"相同可留空，默认使用上方"安装位置"</div>
            </el-form-item>

            <el-form-item label="维护日期" prop="maintenance_date">
              <el-date-picker
                v-model="formData.maintenance_date"
                type="datetime"
                placeholder="选择下次维护时间"
                format="YYYY-MM-DD HH:mm:ss"
                value-format="YYYY-MM-DDTHH:mm:ss"
                style="width: 300px"
              />
            </el-form-item>

            <el-form-item>
              <el-button
                type="primary"
                @click="handleSubmit"
                :loading="submitting"
                icon="Plus"
                size="large"
              >
                接入设备
              </el-button>
              <el-button @click="handleReset" icon="Refresh" size="large">
                重置
              </el-button>
            </el-form-item>
          </el-form>
        </template>
      </div>
    </div>

    <!-- 节点选择对话框 -->
    <el-dialog
      v-model="showTreeDialog"
      title="选择父节点"
      width="500px"
      :close-on-click-modal="false"
    >
      <div class="dialog-tree-container">
        <el-tree
          v-if="treeData.length > 0"
          ref="dialogTreeRef"
          :data="treeData"
          :props="treeProps"
          node-key="id"
          highlight-current
          :expand-on-click-node="true"
          @node-click="handleTreeNodeClick"
        >
          <template #default="{ node, data }">
            <div class="tree-node-content">
              <el-icon class="node-icon">
                <OfficeBuilding v-if="data.level === 0" />
                <Location v-if="data.level > 0" />
              </el-icon>
              <span class="node-label">{{ node.label }}</span>
              <el-tag size="small" type="info">ID: {{ data.id }}</el-tag>
            </div>
          </template>
        </el-tree>
        <el-empty v-else description="暂无节点数据" />
      </div>
      <template #footer>
        <el-button @click="showTreeDialog = false">取消</el-button>
        <el-button type="primary" @click="confirmNodeSelection">确定</el-button>
      </template>
    </el-dialog>

    <!-- 结果提示 -->
    <el-alert
      v-if="result.visible"
      :title="result.title"
      :type="result.type === 'success' ? 'success' : 'error'"
      :closable="true"
      @close="result.visible = false"
      class="result-alert"
      show-icon
    >
      <div v-if="result.data" class="result-content">
        <el-descriptions :column="2" size="small" border>
          <el-descriptions-item label="叶子节点ID">
            {{ result.data.leaf_id }}
          </el-descriptions-item>
          <el-descriptions-item label="设备ID">
            {{ result.data.device_id }}
          </el-descriptions-item>
          <el-descriptions-item label="设备编码">
            {{ result.data.device_code }}
          </el-descriptions-item>
          <el-descriptions-item label="自定义名称">
            {{ result.data.custom_name }}
          </el-descriptions-item>
          <el-descriptions-item label="安装位置">
            {{ result.data.position }}
          </el-descriptions-item>
          <el-descriptions-item label="坐标">
            <el-tag size="small" type="success">
              {{ formatCoordi(result.data.coordi) }}
            </el-tag>
          </el-descriptions-item>
        </el-descriptions>
      </div>
    </el-alert>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue';
import { ElMessage, type FormInstance, type FormRules } from 'element-plus';
import { adminDeviceAPI } from '@/api/adminDevice';
import { generalDeviceAPI } from '@/api/generalDevice';
import type { 
  YuanbaDeviceItem, 
  MapTreeNode, 
  AddLeafNodeWithYbRequest 
} from '@/api/types';
import { 
  Box, 
  Search, 
  CircleCheck, 
  CircleClose, 
  OfficeBuilding, 
  Location, 
  MapLocation, 
  Warning,
  Tools
} from '@element-plus/icons-vue';
import MapPicker from '@/components/HomeComponents/MapPicker.vue';

// 默认地图中心点（昆明）
const defaultMapCenter = [102.7146, 25.0664];

// 响应式数据
const loading = ref(false);
const submitting = ref(false);
const devices = ref<YuanbaDeviceItem[]>([]);
const searchKeyword = ref('');
const selectedDevice = ref<YuanbaDeviceItem | null>(null);
const showTreeDialog = ref(false);
const treeData = ref<MapTreeNode[]>([]);
const tempSelectedNode = ref<MapTreeNode | null>(null);
const selectedNode = ref<MapTreeNode | null>(null);

// MapPicker 引用
const mapPickerRef = ref<InstanceType<typeof MapPicker>>();
const formRef = ref<FormInstance>();
const dialogTreeRef = ref();

// 当前坐标
const currentCoord = ref<{longitude: number, latitude: number} | null>(null);

// 坐标显示文本
const currentCoordDisplay = computed(() => {
  if (!currentCoord.value) return '';
  return `${currentCoord.value.longitude.toFixed(6)}, ${currentCoord.value.latitude.toFixed(6)}`;
});

// 过滤后的设备列表
const filteredDevices = computed(() => {
  if (!searchKeyword.value) return devices.value;
  const keyword = searchKeyword.value.toLowerCase();
  return devices.value.filter(device => 
    device.device_code.toLowerCase().includes(keyword) ||
    device.device_name.toLowerCase().includes(keyword)
  );
});

// 未接入设备数量
const unconfiguredCount = computed(() => {
  return devices.value.filter(d => !d.is_configured).length;
});

// 表单数据（【新增】扩展安装信息字段）
interface ExtendedAddLeafNodeWithYbRequest extends AddLeafNodeWithYbRequest {
  install_time?: string;
  installer?: string;
  install_location?: string;
  maintenance_date?: string;
}

const formData = reactive<ExtendedAddLeafNodeWithYbRequest>({
  device_code: '',
  custom_name: '',
  position: '',
  par_node_id: 0,
  coordi: '',
  // 【新增】安装信息
  install_time: '',
  installer: '',
  install_location: '',
  maintenance_date: '',
});

// 表单验证规则
const formRules: FormRules = {
  device_code: [
    { required: true, message: '请选择设备', trigger: 'change' },
  ],
  custom_name: [
    { required: true, message: '请输入自定义名称', trigger: 'blur' },
    { min: 2, max: 50, message: '长度在 2 到 50 个字符', trigger: 'blur' },
  ],
  position: [
    { required: true, message: '请输入安装位置', trigger: 'blur' },
    { min: 2, max: 100, message: '长度在 2 到 100 个字符', trigger: 'blur' },
  ],
  par_node_id: [
    { required: true, message: '请选择父节点', trigger: 'change' },
    { type: 'number', min: 1, message: '请选择有效的父节点', trigger: 'change' },
  ],
  coordi: [
    { 
      validator: (rule, value, callback) => {
        if (!value || !currentCoord.value) {
          callback(new Error('请在地图上选择坐标'));
          return;
        }
        callback();
      }, 
      trigger: 'change' 
    },
  ],
  // 【新增】安装信息校验（可选）
  installer: [
    { max: 50, message: '长度不能超过 50 个字符', trigger: 'blur' },
  ],
  install_location: [
    { max: 255, message: '长度不能超过 255 个字符', trigger: 'blur' },
  ],
};

// 结果提示
const result = reactive({
  visible: false,
  type: 'success' as 'success' | 'error',
  title: '',
  data: null as any,
});

const treeProps = {
  children: 'children',
  label: 'name',
};

// 加载源霸设备列表
const loadYuanbaDevices = async () => {
  loading.value = true;
  try {
    const response = await adminDeviceAPI.getYuanbaDevices();
    if (response.code === 0) {
      devices.value = response.data.devices || [];
      ElMessage.success(`加载完成，共 ${devices.value.length} 个设备`);
    } else {
      ElMessage.error(response.msg || '加载失败');
    }
  } catch (error: any) {
    ElMessage.error('加载设备列表失败：' + error.message);
  } finally {
    loading.value = false;
  }
};

// 加载地图树
const loadTreeData = async () => {
  try {
    const response = await generalDeviceAPI.getMapTree();
    if (response.code === 0) {
      treeData.value = response.data || [];
    }
  } catch (error: any) {
    console.error('加载地图树失败:', error);
  }
};

// 选择设备
const handleSelectDevice = (device: YuanbaDeviceItem) => {
  if (device.is_configured) {
    ElMessage.warning('该设备已接入平台，无法重复添加');
    return;
  }
  
  selectedDevice.value = device;
  formData.device_code = device.device_code;
  formData.custom_name = device.device_name; // 默认使用原名称
  
  // 清空之前的坐标和节点选择
  currentCoord.value = null;
  formData.coordi = '';
  formData.install_time = '';
  formData.installer = '';
  formData.install_location = '';
  formData.maintenance_date = '';
  if (mapPickerRef.value) {
    mapPickerRef.value.clearMarker();
  }
};

// 处理地图坐标变化
const handleCoordChange = (coord: {longitude: number, latitude: number}) => {
  currentCoord.value = coord;
  formData.coordi = JSON.stringify({
    lng: coord.longitude,
    lat: coord.latitude
  });
};

// 处理地图坐标确认
const handleCoordConfirm = (coord: {longitude: number, latitude: number}) => {
  ElMessage.success(`已选择坐标: ${coord.longitude.toFixed(6)}, ${coord.latitude.toFixed(6)}`);
};

// 树节点点击（对话框内）
const handleTreeNodeClick = (data: MapTreeNode) => {
  tempSelectedNode.value = data;
};

// 确认节点选择
const confirmNodeSelection = () => {
  if (!tempSelectedNode.value) {
    ElMessage.warning('请选择一个节点');
    return;
  }
  selectedNode.value = tempSelectedNode.value;
  formData.par_node_id = tempSelectedNode.value.id;
  showTreeDialog.value = false;
  
  // 如果节点有坐标，将地图中心移过去
  if (selectedNode.value.coordi && mapPickerRef.value) {
    try {
      let coord = selectedNode.value.coordi;
      if (typeof coord === 'string') {
        coord = JSON.parse(coord);
      }
      if (coord.lng && coord.lat) {
        mapPickerRef.value.setCoordinate(coord.lng, coord.lat);
      }
    } catch (e) {
      console.warn('解析节点坐标失败:', e);
    }
  }
  
  ElMessage.success(`已选择父节点: ${selectedNode.value.name}`);
};

// 格式化坐标显示
const formatCoordi = (coordi: any): string => {
  if (!coordi) return '无';
  if (typeof coordi === 'string') {
    try {
      const parsed = JSON.parse(coordi);
      if (parsed.lng !== undefined && parsed.lat !== undefined) {
        return `${parsed.lng}, ${parsed.lat}`;
      }
    } catch {
      return coordi;
    }
  }
  if (typeof coordi === 'object' && coordi.lng !== undefined) {
    return `${coordi.lng}, ${coordi.lat}`;
  }
  return String(coordi);
};

// 提交表单
const handleSubmit = async () => {
  if (!formRef.value) return;
  
  await formRef.value.validate(async (valid) => {
    if (!valid) {
      ElMessage.error('请检查表单填写是否完整');
      return;
    }
    
    submitting.value = true;
    try {
      // 【修改】提交数据包含安装信息
      const submitData: ExtendedAddLeafNodeWithYbRequest = {
        device_code: formData.device_code,
        custom_name: formData.custom_name,
        position: formData.position,
        par_node_id: formData.par_node_id,
        coordi: formData.coordi,
        // 安装信息（有值才传）
        install_time: formData.install_time || undefined,
        installer: formData.installer || undefined,
        install_location: formData.install_location || undefined,
        maintenance_date: formData.maintenance_date || undefined,
      };
      
      const response = await adminDeviceAPI.addLeafNodeWithYb(submitData);
      
      if (response.code === 0) {
        result.type = 'success';
        result.title = '设备接入成功';
        result.data = response.data;
        result.visible = true;
        
        ElMessage.success('测报灯设备接入成功');
        
        // 刷新设备列表（更新已接入状态）
        await loadYuanbaDevices();
        
        // 重置表单
        handleReset();
      } else {
        throw new Error(response.msg || '接入失败');
      }
    } catch (error: any) {
      result.type = 'error';
      result.title = `接入失败：${error.message}`;
      result.visible = true;
      ElMessage.error(error.message || '接入设备失败');
    } finally {
      submitting.value = false;
    }
  });
};

// 重置表单
const handleReset = () => {
  selectedDevice.value = null;
  selectedNode.value = null;
  tempSelectedNode.value = null;
  currentCoord.value = null;
  
  formData.device_code = '';
  formData.custom_name = '';
  formData.position = '';
  formData.par_node_id = 0;
  formData.coordi = '';
  // 【新增】重置安装信息
  formData.install_time = '';
  formData.installer = '';
  formData.install_location = '';
  formData.maintenance_date = '';
  
  result.visible = false;
  
  if (mapPickerRef.value) {
    mapPickerRef.value.clearMarker();
  }
  if (formRef.value) {
    formRef.value.resetFields();
  }
};

onMounted(() => {
  loadYuanbaDevices();
  loadTreeData();
});
</script>

<style scoped lang="scss">
.yb-device-manager {
  padding: 24px;
  background-color: #f5f7fa;
  min-height: 100vh;

  .page-header {
    margin-bottom: 24px;
    
    .page-title {
      font-size: 24px;
      font-weight: 600;
      color: #303133;
      margin: 0 0 8px 0;
    }
    
    .page-desc {
      font-size: 14px;
      color: #909399;
      margin: 0;
    }
  }

  .content-wrapper {
    display: flex;
    gap: 24px;
    height: calc(100vh - 140px);
  }

  // 左侧面板：设备列表
  .device-panel {
    width: 380px;
    background: #fff;
    border-radius: 8px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
    display: flex;
    flex-direction: column;

    .panel-header {
      padding: 20px;
      border-bottom: 1px solid #e4e7ed;

      .panel-title {
        font-size: 16px;
        font-weight: 600;
        color: #303133;
        margin: 0 0 12px 0;
      }

      .search-input {
        width: 100%;
      }
    }

    .device-list-container {
      flex: 1;
      overflow: hidden;
      padding: 12px;

      .device-item {
        padding: 16px;
        margin-bottom: 12px;
        border-radius: 8px;
        border: 2px solid #e4e7ed;
        cursor: pointer;
        transition: all 0.3s;
        background: #fafafa;

        &:hover:not(.is-configured) {
          border-color: #409eff;
          background: #f0f7ff;
          transform: translateY(-2px);
        }

        &.is-selected {
          border-color: #409eff;
          background: #ecf5ff;
          box-shadow: 0 4px 12px rgba(64, 158, 255, 0.2);
        }

        &.is-configured {
          opacity: 0.6;
          cursor: not-allowed;
          background: #f5f7fa;
        }

        .device-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 8px;

          .device-code {
            font-size: 16px;
            font-weight: 600;
            color: #303133;
            font-family: 'Courier New', monospace;
          }
        }

        .device-name {
          font-size: 14px;
          color: #606266;
          margin-bottom: 8px;
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }

        .device-status {
          display: flex;
          align-items: center;
          gap: 4px;
          font-size: 12px;
          color: #909399;

          .status-online {
            color: #67c23a;
          }

          .status-offline {
            color: #909399;
          }
        }
      }
    }

    .panel-footer {
      padding: 16px 20px;
      border-top: 1px solid #e4e7ed;
      display: flex;
      justify-content: space-around;
      background: #fafafa;
      border-radius: 0 0 8px 8px;
    }

    .empty-state {
      padding: 40px 0;
    }
  }

  // 右侧面板：配置表单
  .config-panel {
    flex: 1;
    background: #fff;
    border-radius: 8px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
    padding: 24px;
    overflow-y: auto;

    .no-selection {
      height: 100%;
      display: flex;
      align-items: center;
      justify-content: center;
    }

    .selected-device-info {
      margin-bottom: 24px;
      padding: 16px;
      background: #f0f9ff;
      border-radius: 8px;
      border-left: 4px solid #409eff;

      h4 {
        margin: 0 0 12px 0;
        color: #409eff;
        font-size: 14px;
      }
    }

    .config-form {
      .map-picker-wrapper {
        width: 100%;
        max-width: 600px;
        border-radius: 8px;
        overflow: hidden;
        border: 1px solid #dcdfe6;
        margin-bottom: 8px;
      }

      .form-tip {
        font-size: 12px;
        color: #909399;
        line-height: 1.4;
      }

      .node-selector {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 8px;
      }

      .node-info {
        padding: 12px;
        background: #f0f7ff;
        border-radius: 6px;
        border-left: 4px solid #409eff;

        .node-name {
          font-size: 14px;
          font-weight: 600;
          color: #303133;
          margin-bottom: 4px;
        }

        .node-path {
          font-size: 12px;
          color: #606266;
          word-break: break-all;
        }
      }

      .node-empty {
        padding: 12px;
        background: #fef0f0;
        border-radius: 6px;
        border-left: 4px solid #f56c6c;
        color: #f56c6c;
        font-size: 14px;
        display: flex;
        align-items: center;
        gap: 6px;
      }

      /* 【新增】安装信息区块样式 */
      .el-divider {
        margin: 28px 0 20px 0;
        
        :deep(.el-divider__text) {
          font-size: 14px;
          color: #606266;
          font-weight: 500;
          display: flex;
          align-items: center;
          gap: 6px;
          
          .el-icon {
            color: #409eff;
          }
        }
      }
    }
  }

  // 对话框样式
  .dialog-tree-container {
    max-height: 400px;
    overflow-y: auto;
    padding: 12px;
    background: #fafafa;
    border-radius: 6px;

    .tree-node-content {
      display: flex;
      align-items: center;
      gap: 8px;
      padding: 4px 0;

      .node-icon {
        font-size: 16px;
        color: #409eff;
      }

      .node-label {
        font-size: 14px;
        color: #303133;
        flex: 1;
      }
    }

    :deep(.el-tree-node__content) {
      height: 36px;
      border-radius: 4px;
      margin: 2px 0;
    }
  }

  // 结果提示
  .result-alert {
    position: fixed;
    bottom: 24px;
    right: 24px;
    width: 500px;
    z-index: 100;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);

    .result-content {
      margin-top: 12px;
    }
  }
}
</style>