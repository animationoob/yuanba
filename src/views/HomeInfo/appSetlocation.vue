<template>
  <div class="node-manager">
    <div class="page-header">
      <h2 class="page-title">创建地图节点</h2>
      <p class="page-desc">在设备树中添加新的地理位置节点，支持地图选点</p>
    </div>

    <div class="content-container">
      <!-- 左侧：地图树 -->
      <div class="tree-panel">
        <div class="panel-header">
          <span class="panel-title">选择父节点</span>
          <el-button link type="primary" @click="refreshTree" :loading="treeLoading">
            <el-icon><Refresh /></el-icon>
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
                <el-tag v-if="data.coordi" size="small" type="success" class="coordi-tag" title="已设置坐标">
                  <el-icon><MapLocation /></el-icon>
                </el-tag>
              </div>
            </template>
          </el-tree>
          
          <el-empty v-else description="暂无数据" />
        </div>

        <div class="selected-info" v-if="selectedNode">
          <el-divider />
          <div class="info-item">
            <span class="info-label">已选择父节点:</span>
            <span class="info-value">{{ selectedNode.name }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">节点ID:</span>
            <span class="info-value">{{ selectedNode.id }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">完整路径:</span>
            <span class="info-value path-text">{{ selectedNode.path }}</span>
          </div>
          <div class="info-item" v-if="selectedNode.coordi">
            <span class="info-label">父节点坐标:</span>
            <span class="info-value">{{ formatCoordi(selectedNode.coordi) }}</span>
          </div>
        </div>
      </div>

      <!-- 右侧：表单 -->
      <div class="form-panel">
        <el-form
          ref="formRef"
          :model="formData"
          :rules="formRules"
          label-width="100px"
          class="compact-form"
        >
          <el-form-item label="父节点ID" prop="par_node_id">
            <el-input-number
              v-model="formData.par_node_id"
              :min="0"
              :precision="0"
              controls-position="right"
              style="width: 200px"
              disabled
            />
            <div class="form-tip">* 从左侧树中选择父节点，自动填充ID</div>
          </el-form-item>

          <el-form-item label="节点名称" prop="name">
            <el-input
              v-model="formData.name"
              placeholder="如：北京园区/监测点A"
              clearable
              style="width: 400px"
            />
          </el-form-item>

          <!-- 修改：使用地图选择器替代 JSON 输入 -->
          <el-form-item label="节点坐标" prop="coordi">
            <div class="map-picker-wrapper">
              <MapPicker
                ref="mapPickerRef"
                :center="defaultMapCenter"
                :zoom="12"
                :draggable="true"
                :show-card="true"
                height="300px"
                @change="handleCoordChange"
                @confirm="handleCoordConfirm"
              />
            </div>
            <div class="form-tip">
              * 点击地图选择节点坐标，支持拖拽标记微调位置
              <br>
              * 当前坐标: {{ currentCoordDisplay || '未选择' }}
            </div>
          </el-form-item>

          <el-form-item>
            <el-button
              type="primary"
              @click="handleSubmit"
              :loading="loading"
              icon="Plus"
            >
              创建节点
            </el-button>
            <el-button @click="handleReset" icon="Refresh">
              重置
            </el-button>
          </el-form-item>
        </el-form>

        <!-- 结果提示 -->
        <el-alert
          v-if="result.visible"
          :title="result.title"
          :type="result.type === 'success' ? 'success' : 'error'"
          :closable="true"
          @close="result.visible = false"
          class="result-alert"
        >
          <div v-if="result.data" class="result-content">
            <el-descriptions :column="2" size="small" border>
              <el-descriptions-item label="节点ID">
                <strong>{{ result.data.id }}</strong>
              </el-descriptions-item>
              <el-descriptions-item label="节点名称">
                {{ result.data.name }}
              </el-descriptions-item>
              <el-descriptions-item label="节点层级">
                <el-tag size="small" type="info">
                  Level {{ result.data.level }}
                </el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="节点坐标" v-if="result.data.coordi">
                <el-tag size="small" type="success">
                  {{ formatCoordi(result.data.coordi) }}
                </el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="完整路径" :span="result.data.coordi ? 1 : 2">
                <el-tag size="small" type="success" class="path-tag">
                  {{ result.data.path }}
                </el-tag>
              </el-descriptions-item>
            </el-descriptions>
          </div>
        </el-alert>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed } from 'vue';
import { ElMessage, type FormInstance, type FormRules } from 'element-plus';
import { adminDeviceAPI } from '@/api/adminDevice';
import { generalDeviceAPI } from '@/api/generalDevice';
import type { AddMapNodeRequest, AddMapNodeResponse } from '@/api/types';
import type { MapTreeNode } from '@/api/types';
import { OfficeBuilding, Location, Refresh, MapLocation } from '@element-plus/icons-vue';
import MapPicker from '@/components/HomeComponents/MapPicker.vue';

const formRef = ref<FormInstance>();
const treeRef = ref();
const mapPickerRef = ref<InstanceType<typeof MapPicker>>();
const loading = ref(false);
const treeLoading = ref(false);

// 默认地图中心点（昆明）
const defaultMapCenter = [102.7146, 25.0664];

const formData = reactive<AddMapNodeRequest>({
  name: '',
  par_node_id: 0,
  coordi: '',  // 仍存储 JSON 字符串供后端使用
});

// 当前坐标对象（内部使用）
const currentCoord = ref<{longitude: number, latitude: number} | null>(null);

// 坐标显示文本
const currentCoordDisplay = computed(() => {
  if (!currentCoord.value) return '';
  return `${currentCoord.value.longitude.toFixed(6)}, ${currentCoord.value.latitude.toFixed(6)}`;
});

const treeData = ref<MapTreeNode[]>([]);
const selectedNode = ref<MapTreeNode | null>(null);

const treeProps = {
  children: 'children',
  label: 'name',
};

// 自定义坐标验证：现在主要验证是否已选择坐标（如果必填的话）
const validateCoordi = (rule: any, value: any, callback: any) => {
  // 如果坐标是必填的，取消下面注释
  // if (!value || !currentCoord.value) {
  //   callback(new Error('请在地图上选择坐标'));
  //   return;
  // }
  callback();
};

const formRules: FormRules = {
  name: [
    { required: true, message: '请输入节点名称', trigger: 'blur' },
    { min: 2, max: 50, message: '长度在 2 到 50 个字符', trigger: 'blur' },
  ],
  par_node_id: [
    { required: true, message: '请选择父节点', trigger: 'blur' },
    { type: 'number', min: 0, message: '父节点ID必须大于等于0', trigger: 'blur' },
  ],
  coordi: [
    { validator: validateCoordi, trigger: 'change' },
  ],
};

const result = reactive<{
  visible: boolean;
  type: 'success' | 'error';
  title: string;
  data?: AddMapNodeResponse;
}>({
  visible: false,
  type: 'success',
  title: '',
});

// 格式化坐标显示
const formatCoordi = (coordi: any): string => {
  if (!coordi) return '无';
  if (typeof coordi === 'string') {
    try {
      const parsed = JSON.parse(coordi);
      if (parsed.lng !== undefined && parsed.lat !== undefined) {
        return `${parsed.lng}, ${parsed.lat}`;
      }
      if (parsed.longitude !== undefined && parsed.latitude !== undefined) {
        return `${parsed.longitude}, ${parsed.latitude}`;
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
    if (coordi.longitude !== undefined && coordi.latitude !== undefined) {
      return `${coordi.longitude}, ${coordi.latitude}`;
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
  console.log('坐标已更新:', formData.coordi);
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
    
    console.log('原始响应:', response);
    
    if (response.code === 0 && Array.isArray(response.data)) {
      treeData.value = response.data;
      
      if (treeData.value.length > 0 && !treeData.value.find(node => node.id === 0)) {
        const rootNode = treeData.value[0];
        selectedNode.value = rootNode;
        formData.par_node_id = rootNode.id;
        ElMessage.info(`已自动选择第一个节点: ${rootNode.name}`);
      } else if (treeData.value.length > 0) {
        const firstNode = treeData.value[0];
        selectedNode.value = firstNode;
        formData.par_node_id = firstNode.id;
      }
    } else {
      console.error('数据格式错误:', response);
      ElMessage.error('加载地图树失败：数据格式错误');
    }
  } catch (error: any) {
    console.error('加载错误:', error);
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

const handleSubmit = async () => {
  if (!formRef.value) return;

  await formRef.value.validate(async (valid) => {
    if (!valid) {
      ElMessage.error('请检查表单输入');
      return;
    }

    loading.value = true;
    try {
      // coordi 已经在 handleCoordChange 中设置好了，直接提交即可
      const response = await adminDeviceAPI.addMapNode(formData);
      
      if (response.code === 0) {
        result.type = 'success';
        result.title = '节点创建成功';
        result.data = response.data;
        result.visible = true;

        ElMessage.success('节点创建成功');
        await loadTreeData();
        handleReset();
      } else {
        throw new Error(response.msg || '创建失败');
      }
    } catch (error: any) {
      result.type = 'error';
      result.title = `创建失败：${error.message}`;
      result.visible = true;
      
      ElMessage.error(error.message || '创建节点失败，请重试');
    } finally {
      loading.value = false;
    }
  });
};

const handleReset = () => {
  if (!formRef.value) return;
  formRef.value.resetFields();
  result.visible = false;
  
  // 重置地图选择器
  if (mapPickerRef.value) {
    mapPickerRef.value.clearMarker();
  }
  currentCoord.value = null;
  
  const rootNode = treeData.value.find(node => node.id === 0);
  if (rootNode) {
    selectedNode.value = rootNode;
    formData.par_node_id = rootNode.id;
  }
};

onMounted(() => {
  loadTreeData();
});
</script>

<style scoped lang="scss">
.node-manager {
  padding: 24px;
  background-color: #f5f7fa;
  min-height: 100%;

  .page-header {
    margin-bottom: 24px;
    
    .page-title {
      font-size: 20px;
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

  .content-container {
    display: flex;
    gap: 24px;

    .tree-panel {
      flex: 1;
      background: #fff;
      padding: 24px;
      border-radius: 4px;
      box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
      max-height: 700px;
      display: flex;
      flex-direction: column;

      .panel-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 16px;

        .panel-title {
          font-size: 16px;
          font-weight: 600;
          color: #303133;
        }
      }

      .tree-container {
        flex: 1;
        overflow-y: auto;

        .location-tree {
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
            }

            .node-id-tag {
              margin-left: 8px;
            }

            .coordi-tag {
              margin-left: 4px;
            }
          }

          :deep(.el-tree-node__content) {
            height: 36px;
            border-radius: 4px;
            transition: background-color 0.3s;

            &:hover {
              background-color: #f5f7fa;
            }
          }

          :deep(.el-tree-node.is-current > .el-tree-node__content) {
            background-color: #e6f7ff;
          }
        }
      }

      .selected-info {
        margin-top: 16px;
        padding-top: 16px;

        .info-item {
          display: flex;
          margin-bottom: 8px;
          font-size: 14px;

          .info-label {
            color: #909399;
            margin-right: 8px;
          }

          .info-value {
            color: #303133;
            font-weight: 500;
          }

          .path-text {
            word-break: break-all;
          }
        }
      }
    }

    .form-panel {
      flex: 1.2;
      background: #fff;
      padding: 24px;
      border-radius: 4px;
      box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);

      .compact-form {
        max-width: 100%;
      }

      .map-picker-wrapper {
        width: 100%;
        border-radius: 4px;
        overflow: hidden;
        border: 1px solid #dcdfe6;
      }

      .form-tip {
        font-size: 12px;
        color: #909399;
        margin-top: 8px;
        line-height: 1.4;
      }

      .result-alert {
        margin-top: 24px;
        
        .result-content {
          margin-top: 12px;
          
          .path-tag {
            word-break: break-all;
            line-height: 1.5;
          }
        }
      }
    }
  }
}
</style>