<template>
  <div class="device-manager">
    <div class="page-header">
      <h2 class="page-title">创建设备节点</h2>
      <p class="page-desc">添加天牛、白蛾或气象设备到指定地图节点，支持地图选点</p>
    </div>

    <!-- 设备表单 -->
    <div class="form-section">
      <el-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        label-width="120px"
        class="compact-form"
      >
        <el-form-item label="设备类型" prop="device_type">
          <el-radio-group v-model="formData.device_type" size="large">
            <el-radio label="tn">
              <el-icon><Box /></el-icon>
              天牛设备
            </el-radio>
            <el-radio label="fe">
              <el-icon><Opportunity /></el-icon>
              白蛾设备
            </el-radio>
            <el-radio label="wt">
              <el-icon><PartlyCloudy /></el-icon>
              气象设备
            </el-radio>
          </el-radio-group>
        </el-form-item>

        <el-form-item label="设备编码" prop="device_code">
          <el-input
            v-model="formData.device_code"
            placeholder="如: TN-001 / FE-001 / WT-0001"
            clearable
            style="width: 300px"
          />
          <div class="form-tip">
            * 设备的唯一标识编码
            <span v-if="formData.device_type === 'wt'" style="color: #f56c6c;">
              <br>* 气象设备编码必须在 t_weather_device 表中已存在（如 0001, 0002）
            </span>
          </div>
        </el-form-item>

        <el-form-item label="设备名称" prop="device_name">
          <el-input
            v-model="formData.device_name"
            placeholder="如: 监测设备A"
            clearable
            style="width: 300px"
          />
          <div class="form-tip">* 设备的显示名称</div>
        </el-form-item>

        <!-- 修改：使用地图选择器替代 JSON 输入 -->
        <el-form-item label="设备坐标" prop="coordi">
          <div class="map-picker-wrapper">
            <MapPicker
              ref="mapPickerRef"
              :center="defaultMapCenter"
              :zoom="12"
              :draggable="true"
              :show-card="true"
              height="250px"
              @change="handleCoordChange"
              @confirm="handleCoordConfirm"
            />
          </div>
          <div class="form-tip">
            * 点击地图选择设备坐标，支持拖拽标记微调位置
            <br>
            * 当前坐标: {{ currentCoordDisplay || '未选择' }}
          </div>
        </el-form-item>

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
            <div class="node-info" v-if="selectedNode">
              <div class="node-name">{{ selectedNode.name }}</div>
              <div class="node-path">{{ selectedNode.path }}</div>
            </div>
            <div class="node-empty" v-else>
              <el-icon><Warning /></el-icon>
              请在下方地图树中选择节点
            </div>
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
          <div class="form-tip">记录设备实际安装的日期和时间</div>
        </el-form-item>

        <el-form-item label="安装人员" prop="installer">
          <el-input
            v-model="formData.installer"
            placeholder="如：张三、李四等"
            clearable
            style="width: 300px"
          />
          <div class="form-tip">负责安装该设备的技术人员姓名</div>
        </el-form-item>

        <el-form-item label="安装地点" prop="install_location">
          <el-input
            v-model="formData.install_location"
            type="textarea"
            :rows="2"
            placeholder="如：江苏省南京市江宁区试验田A区"
            clearable
            style="width: 400px"
          />
          <div class="form-tip">详细的设备安装位置描述</div>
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
          <div class="form-tip">计划进行下次维护检查的日期</div>
        </el-form-item>

        <el-form-item>
          <el-button
            type="primary"
            @click="handleSubmit"
            :loading="submitting"
            icon="Plus"
            size="large"
          >
            创建设备
          </el-button>
          <el-button @click="handleReset" icon="Refresh" size="large">
            重置
          </el-button>
        </el-form-item>
      </el-form>

      <!-- 创建结果 -->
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
            <el-descriptions-item label="设备ID">
              <strong>{{ result.data.device_id }}</strong>
            </el-descriptions-item>
            <el-descriptions-item label="设备编码">
              {{ result.data.device_code }}
            </el-descriptions-item>
            <el-descriptions-item label="设备名称">
              {{ result.data.device_name }}
            </el-descriptions-item>
            <el-descriptions-item label="设备类型">
              <el-tag size="small" :type="getDeviceTagType(result.data.device_type)">
                {{ getDeviceTypeName(result.data.device_type) }}
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="设备坐标" v-if="result.data.coordi">
              <el-tag size="small" type="success">
                {{ formatCoordi(result.data.coordi) }}
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="所在节点" :span="result.data.coordi ? 1 : 2">
              <el-tag size="small" type="success" class="node-tag">
                {{ result.data.node_name }}
              </el-tag>
            </el-descriptions-item>
          </el-descriptions>
        </div>
      </el-alert>
    </div>

    <!-- 地图树选择 -->
    <div class="tree-section">
      <div class="section-header">
        <h3 class="section-title">选择父节点</h3>
        <el-button link type="primary" @click="refreshTree" :loading="treeLoading">
          <el-icon><Refresh /></el-icon>
          刷新
        </el-button>
      </div>

      <div class="tree-container">
        <el-tree
          v-if="treeData.length > 0"
          ref="treeRef"
          :data="treeData"
          :props="treeProps"
          node-key="id"
          highlight-current
          :expand-on-click-node="true"
          @node-click="handleNodeClick"
          class="location-tree"
        >
          <template #default="{ node, data }">
            <div class="tree-node-content">
              <el-icon class="node-icon">
                <OfficeBuilding v-if="data.level === 0" />
                <Location v-if="data.level > 0" />
              </el-icon>
              <span class="node-label">{{ node.label }}</span>
              <el-tag size="small" type="info" class="node-id-tag">
                ID: {{ data.id }}
              </el-tag>
            </div>
          </template>
        </el-tree>
        
        <el-empty 
          v-else 
          :description="treeLoading ? '正在加载地图树...' : '暂无地图节点数据'" 
          class="tree-empty"
        />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed } from 'vue';
import { ElMessage } from 'element-plus';
import { adminDeviceAPI } from '@/api/adminDevice';
import { generalDeviceAPI } from '@/api/generalDevice';
import type { MapTreeNode } from '@/api/types';
import { OfficeBuilding, Location, Refresh, Box, Opportunity, Warning, PartlyCloudy, Tools } from '@element-plus/icons-vue';
import MapPicker from '@/components/HomeComponents/MapPicker.vue';

const formRef = ref();
const treeRef = ref();
const mapPickerRef = ref<InstanceType<typeof MapPicker>>();
const submitting = ref(false);
const treeLoading = ref(false);

// 默认地图中心点（昆明）
const defaultMapCenter = [102.7146, 25.0664];

// 表单数据（添加安装信息字段）
const formData = reactive({
  device_type: 'tn' as 'tn' | 'fe' | 'wt',
  device_code: '',
  device_name: '',
  par_node_id: 0,
  coordi: '',
  // 【新增】安装信息
  install_time: '',
  installer: '',
  install_location: '',
  maintenance_date: '',
});

// 当前坐标对象（内部使用）
const currentCoord = ref<{longitude: number, latitude: number} | null>(null);

// 坐标显示文本
const currentCoordDisplay = computed(() => {
  if (!currentCoord.value) return '';
  return `${currentCoord.value.longitude.toFixed(6)}, ${currentCoord.value.latitude.toFixed(6)}`;
});

const selectedNode = ref<MapTreeNode | null>(null);

// 自定义坐标验证
const validateCoordi = (rule: any, value: any, callback: any) => {
  // 坐标选填，如需必填取消下面注释
  // if (!value || !currentCoord.value) {
  //   callback(new Error('请在地图上选择坐标'));
  //   return;
  // }
  callback();
};

const formRules = {
  device_type: [
    { required: true, message: '请选择设备类型', trigger: 'change' },
  ],
  device_code: [
    { required: true, message: '请输入设备编码', trigger: 'blur' },
    { min: 2, max: 50, message: '长度在 2 到 50 个字符', trigger: 'blur' },
  ],
  device_name: [
    { required: true, message: '请输入设备名称', trigger: 'blur' },
    { min: 2, max: 50, message: '长度在 2 到 50 个字符', trigger: 'blur' },
  ],
  par_node_id: [
    { required: true, message: '请选择父节点', trigger: 'blur' },
    { type: 'number', min: 0, message: '节点ID必须大于等于0', trigger: 'blur' },
  ],
  coordi: [
    { validator: validateCoordi, trigger: 'change' },
  ],
  // 【新增】安装信息校验（可选）
  install_time: [],
  installer: [
    { max: 50, message: '长度不能超过 50 个字符', trigger: 'blur' },
  ],
  install_location: [
    { max: 255, message: '长度不能超过 255 个字符', trigger: 'blur' },
  ],
  maintenance_date: [],
};

// 结果提示
const result = reactive({
  visible: false,
  type: 'success' as 'success' | 'error',
  title: '',
  data: null as any,
});

// 树数据
const treeData = ref<MapTreeNode[]>([]);
const treeProps = {
  children: 'children',
  label: 'name',
};

// 获取设备类型标签颜色
const getDeviceTagType = (type: string): any => {
  switch (type) {
    case 'tn': return 'primary';
    case 'fe': return 'warning';
    case 'wt': return 'success';
    default: return 'info';
  }
};

// 获取设备类型名称
const getDeviceTypeName = (type: string): string => {
  switch (type) {
    case 'tn': return '天牛';
    case 'fe': return '白蛾';
    case 'wt': return '气象';
    default: return '未知';
  }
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
      return JSON.stringify(parsed);
    } catch {
      return coordi;
    }
  }
  // 如果是对象
  if (typeof coordi === 'object') {
    if (coordi.lng !== undefined && coordi.lat !== undefined) {
      return `${coordi.lng}, ${coordi.lat}`;
    }
  }
  return String(coordi);
};

// 处理地图坐标变化
const handleCoordChange = (coord: {longitude: number, latitude: number}) => {
  currentCoord.value = coord;
  // 转换为后端需要的格式：{"lng": 116.4074, "lat": 39.9042}
  formData.coordi = JSON.stringify({
    lng: coord.longitude,
    lat: coord.latitude
  });
  console.log('设备坐标已更新:', formData.coordi);
};

// 处理地图坐标确认（点击地图时）
const handleCoordConfirm = (coord: {longitude: number, latitude: number}) => {
  ElMessage.success(`已选择坐标: ${coord.longitude.toFixed(6)}, ${coord.latitude.toFixed(6)}`);
};

// 加载树数据
const loadTreeData = async () => {
  treeLoading.value = true;
  try {
    const response = await generalDeviceAPI.getMapTree();
    if (response.code === 0) {
      treeData.value = response.data || [];
    } else {
      ElMessage.error('加载地图树失败：' + response.msg);
    }
  } catch (error: any) {
    ElMessage.error('加载地图树失败：' + error.message);
  } finally {
    treeLoading.value = false;
  }
};

// 刷新树数据
const refreshTree = () => {
  loadTreeData();
};

// 处理节点点击
const handleNodeClick = (data: MapTreeNode) => {
  selectedNode.value = data;
  formData.par_node_id = data.id;
  
  // 如果父节点有坐标，可以将地图中心移动到该位置
  if (data.coordi) {
    try {
      let coord = data.coordi;
      if (typeof coord === 'string') {
        coord = JSON.parse(coord);
      }
      if (coord.lng && coord.lat && mapPickerRef.value) {
        mapPickerRef.value.setCoordinate(coord.lng, coord.lat);
        ElMessage.info(`已切换至父节点坐标位置`);
      }
    } catch (e) {
      console.warn('解析父节点坐标失败:', e);
    }
  }
  
  ElMessage.success(`已选择父节点: ${data.name} (ID: ${data.id})`);
};

// 提交创建设备
const handleSubmit = async () => {
  if (!formRef.value) return;
  
  await formRef.value.validate(async (valid: boolean) => {
    if (!valid) {
      ElMessage.error('请检查表单输入');
      return;
    }
    
    submitting.value = true;
    try {
      console.log('创建设备请求:', formData);
      
      // 准备提交数据（包含安装信息）
      const submitData = {
        device_code: formData.device_code,
        device_name: formData.device_name,
        par_node_id: formData.par_node_id,
        coordi: formData.coordi || undefined,
        // 【新增】安装信息（如果有值才传递）
        install_time: formData.install_time || undefined,
        installer: formData.installer || undefined,
        install_location: formData.install_location || undefined,
        maintenance_date: formData.maintenance_date || undefined,
      };

      let response;
      
      // 根据设备类型调用对应API
      switch (formData.device_type) {
        case 'tn':
          response = await adminDeviceAPI.addLeafNodeWithTn(submitData);
          break;
        case 'fe':
          response = await adminDeviceAPI.addLeafNodeWithFe(submitData);
          break;
        case 'wt':
          response = await adminDeviceAPI.addLeafNodeWithWt(submitData);
          break;
        default:
          throw new Error('未知的设备类型');
      }
      
      console.log('创建响应:', response);

      if (response.code === 0) {
        result.type = 'success';
        result.title = '设备创建成功';
        result.data = {
          device_id: response.data?.device_id,
          device_code: formData.device_code,
          device_name: formData.device_name,
          device_type: formData.device_type,
          coordi: response.data?.coordi,
          node_name: selectedNode.value?.name,
        };
        result.visible = true;

        ElMessage.success(`${getDeviceTypeName(formData.device_type)}设备创建成功`);
        
        // 重置表单
        handleReset();
      } else {
        throw new Error(response.msg || '创建失败');
      }
    } catch (error: any) {
      console.error('创建设备失败:', error);
      result.type = 'error';
      result.title = `创建失败：${error.message}`;
      result.visible = true;
      
      ElMessage.error(error.message || '创建设备失败');
    } finally {
      submitting.value = false;
    }
  });
};

// 重置表单
const handleReset = () => {
  formRef.value?.resetFields();
  selectedNode.value = null;
  result.visible = false;
  
  // 重置地图选择器
  if (mapPickerRef.value) {
    mapPickerRef.value.clearMarker();
  }
  currentCoord.value = null;
  
  // 【新增】重置安装信息
  formData.install_time = '';
  formData.installer = '';
  formData.install_location = '';
  formData.maintenance_date = '';
};

onMounted(() => {
  loadTreeData();
});
</script>

<style scoped lang="scss">
.device-manager {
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

  /* 表单区域 */
  .form-section {
    background: #fff;
    padding: 32px;
    border-radius: 8px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
    margin-bottom: 24px;

    .compact-form {
      max-width: 800px;
      margin: 0 auto;
    }

    .form-tip {
      font-size: 12px;
      color: #909399;
      margin-top: 4px;
      line-height: 1.4;
    }

    .map-picker-wrapper {
      width: 100%;
      max-width: 500px;
      border-radius: 4px;
      overflow: hidden;
      border: 1px solid #dcdfe6;
      margin-bottom: 4px;
    }

    .node-selector {
      display: flex;
      align-items: flex-start;
      gap: 12px;

      .node-info {
        flex: 1;
        padding: 8px 12px;
        background: #f0f7ff;
        border-radius: 4px;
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
        flex: 1;
        padding: 8px 12px;
        background: #fef0f0;
        border-radius: 4px;
        border-left: 4px solid #f56c6c;
        color: #f56c6c;
        font-size: 14px;
        display: flex;
        align-items: center;
        gap: 6px;
      }
    }

    /* 【新增】安装信息区块样式 */
    .el-divider {
      margin: 32px 0 24px 0;
      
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

    .result-alert {
      margin-top: 24px;
      
      .result-content {
        margin-top: 12px;
        
        .node-tag {
          word-break: break-all;
          line-height: 1.5;
        }
      }
    }
  }

  /* 树形区域 */
  .tree-section {
    background: #fff;
    padding: 24px;
    border-radius: 8px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);

    .section-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 20px;
      padding-bottom: 12px;
      border-bottom: 1px solid #e4e7ed;

      .section-title {
        font-size: 18px;
        font-weight: 600;
        color: #303133;
        margin: 0;
      }

      .el-button {
        font-size: 16px;
      }
    }

    .tree-container {
      max-height: 500px;
      overflow-y: auto;
      padding: 12px;
      background: #fafafa;
      border-radius: 6px;

      .location-tree {
        background: transparent;

        .tree-node-content {
          display: flex;
          align-items: center;
          gap: 10px;
          padding: 6px 0;

          .node-icon {
            font-size: 18px;
            color: #409eff;
          }

          .node-label {
            font-size: 15px;
            color: #303133;
            font-weight: 500;
          }

          .node-id-tag {
            margin-left: 8px;
            font-weight: normal;
          }
        }

        :deep(.el-tree-node__content) {
          height: 40px;
          border-radius: 6px;
          transition: all 0.3s;
          margin: 2px 0;

          &:hover {
            background-color: #e6f7ff;
          }
        }

        :deep(.el-tree-node.is-current > .el-tree-node__content) {
          background-color: #409eff;
          color: #fff;

          .node-label {
            color: #fff;
          }
        }

        :deep(.el-tree-node__expand-icon) {
          font-size: 16px;
        }
      }
    }

    .tree-empty {
      padding: 40px 0;
    }
  }
}
</style>