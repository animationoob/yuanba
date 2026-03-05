<template>
  <div class="annotation-manager">
    <div class="page-header">
      <h2 class="page-title">图片标注修正</h2>
      <p class="page-desc">选择设备并手动修正YOLO检测框，提高识别准确率</p>
    </div>

    <div class="content-container">
      <!-- 左侧：地图树 -->
      <div class="tree-panel">
        <div class="panel-header">
          <span class="panel-title">选择地图节点</span>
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
              </div>
            </template>
          </el-tree>
          
          <el-empty v-else description="暂无数据" />
        </div>

        <div class="selected-info" v-if="selectedNode">
          <el-divider />
          <div class="info-item">
            <span class="info-label">已选择节点:</span>
            <span class="info-value">{{ selectedNode.name }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">节点ID:</span>
            <span class="info-value">{{ selectedNode.id }}</span>
          </div>
        </div>
      </div>

      <!-- 中间：设备列表 -->
      <div class="device-panel">
        <div class="panel-header">
          <span class="panel-title">选择设备</span>
          <el-tag type="info">共 {{ tnDevices.length + feDevices.length }} 个设备</el-tag>
        </div>
        
        <div class="device-container">
          <!-- 天牛设备 -->
          <div v-if="tnDevices.length > 0" class="device-section">
            <div class="section-title">
              <el-icon><Crop /></el-icon>
              天牛设备
            </div>
            <el-radio-group v-model="selectedDeviceId" @change="handleDeviceSelect" class="device-radio-group">
              <div v-for="device in tnDevices" :key="device.id" class="device-item">
                <el-radio :value="device.id" class="device-radio">
                  <div class="device-info">
                    <span class="device-name">{{ device.name }}</span>
                    <el-tag size="small" type="success">{{ device.code }}</el-tag>
                  </div>
                </el-radio>
              </div>
            </el-radio-group>
          </div>

          <!-- 飞蛾设备 -->
          <div v-if="feDevices.length > 0" class="device-section">
            <div class="section-title">
              <el-icon><Opportunity /></el-icon>
              飞蛾设备
            </div>
            <el-radio-group v-model="selectedDeviceId" @change="handleDeviceSelect" class="device-radio-group">
              <div v-for="device in feDevices" :key="device.id" class="device-item">
                <el-radio :value="device.id" class="device-radio">
                  <div class="device-info">
                    <span class="device-name">{{ device.name }}</span>
                    <el-tag size="small" type="warning">{{ device.code }}</el-tag>
                  </div>
                </el-radio>
              </div>
            </el-radio-group>
          </div>

          <el-empty v-if="tnDevices.length === 0 && feDevices.length === 0" description="该节点下暂无设备" />
        </div>
      </div>

      <!-- 右侧：标注区域 -->
      <div class="annotation-panel">
        <div class="panel-header" v-if="selectedDevice">
          <span class="panel-title">
            设备: {{ selectedDevice.name }} ({{ selectedDevice.code }})
          </span>
          <div class="header-actions">
            <el-tag type="info">共 {{ images.length }} 张图片</el-tag>
          </div>
        </div>

        <!-- 图片列表 -->
        <div class="image-list" v-if="images.length > 0">
          <el-scrollbar height="120px">
            <div class="image-thumbs">
              <div
                v-for="img in images"
                :key="img.imageid"
                class="image-thumb"
                :class="{ active: selectedImage?.imageid === img.imageid }"
                @click="selectImage(img)"
              >
                <el-image :src="getImageUrl(img.imgpath)" fit="cover" class="thumb-img">
                  <template #error>
                    <div class="image-error">
                      <el-icon><Picture /></el-icon>
                    </div>
                  </template>
                </el-image>
                <div class="thumb-info">
                  <span class="thumb-quantity">{{ img.quantity || 0 }}个</span>
                </div>
              </div>
            </div>
          </el-scrollbar>
        </div>

        <!-- ✅ 使用 Konva 标注组件 -->
        <div v-if="selectedImage" class="annotator-container">
          <ImageAnnotator
            :image-src="getImageUrl(selectedImage.imgpath)"
            :initial-boxes="selectedImage.box_coords || ''"
            @update:boxes="onBoxesUpdate"
          />
          
          <!-- 保存按钮 -->
          <div class="action-bar">
            <el-button 
              type="success" 
              @click="saveAnnotations"
              :loading="saving"
            >
              <el-icon><Check /></el-icon> 保存标注
            </el-button>
          </div>
        </div>

        <el-empty v-else-if="selectedDevice" description="请选择一张图片开始标注" />
        <el-empty v-else description="请选择设备" />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, nextTick, computed } from 'vue';
import { ElMessage } from 'element-plus';
import ImageAnnotator from '@/components/HomeComponents/ImageAnnotator.vue';
import { generalDeviceAPI } from '@/api/generalDevice';
import { adminDeviceAPI } from '@/api/adminDevice';
import { OfficeBuilding, Location, Refresh, Picture, Crop, Opportunity, Check } from '@element-plus/icons-vue';
import config from '@/api/config.json';

// 类型定义
interface MapTreeNode {
  id: number;
  name: string;
  level: number;
  children?: MapTreeNode[];
}

interface DeviceOption {
  id: string;
  code: string;
  name: string;
  type: 'tn' | 'fe';
}

interface AnnotatableImage {
  imageid: string;
  imgpath: string;
  box_coords: string;
  quantity: number;
}

// 状态
const treeLoading = ref(false);
const deviceLoading = ref(false);
const saving = ref(false);

const treeData = ref<MapTreeNode[]>([]);
const tnDevices = ref<DeviceOption[]>([]);
const feDevices = ref<DeviceOption[]>([]);
const images = ref<AnnotatableImage[]>([]);

const selectedNode = ref<MapTreeNode | null>(null);
const selectedDevice = ref<DeviceOption | null>(null);
const selectedDeviceId = ref('');
const selectedImage = ref<AnnotatableImage | null>(null);

const deviceType = ref<'tn' | 'fe'>('tn');

// 树形配置
const treeProps = {
  children: 'children',
  label: 'name',
};

// 获取图片URL
const getImageUrl = (imgpath: string): string => {
  // 对路径中的每一部分进行编码，处理空格和特殊字符
  const encodedPath = imgpath.split('/').map(part => encodeURIComponent(part)).join('/');
  return `${config.api.baseURL}/data/images${encodedPath}`;
};

// 加载地图树
const loadTreeData = async () => {
  treeLoading.value = true;
  try {
    const response = await generalDeviceAPI.getMapTree();
    if (response.code === 0 && Array.isArray(response.data)) {
      treeData.value = response.data;
    } else {
      ElMessage.error('加载地图树失败');
    }
  } catch (error: any) {
    ElMessage.error('加载地图树失败：' + error.message);
  } finally {
    treeLoading.value = false;
  }
};

// 刷新树
const refreshTree = () => {
  loadTreeData();
};

// 节点点击
const handleNodeClick = async (data: MapTreeNode) => {
  selectedNode.value = data;
  selectedDeviceId.value = '';
  selectedDevice.value = null;
  images.value = [];
  
  await loadDevices(data.id);
};

// 加载设备
const loadDevices = async (nodeId: number) => {
  deviceLoading.value = true;
  try {
    const rawResponse = await generalDeviceAPI['apiClient'].get('/general_device/devices_list_tree');
    const originalData = rawResponse.data;
    
    tnDevices.value = [];
    feDevices.value = [];
    
    function findDevicesInNestedObj(obj: any, targetId: number): any {
      for (const key in obj) {
        const node = obj[key];
        if (node.ID === targetId) {
          const allDevices = { tn_device: [], fe_device: [] };
          
          if (node.device?.tn_device) allDevices.tn_device.push(...node.device.tn_device);
          if (node.device?.fe_device) allDevices.fe_device.push(...node.device.fe_device);
          
          if (node.children) {
            for (const childKey in node.children) {
              const child = node.children[childKey];
              if (child.device?.tn_device) allDevices.tn_device.push(...child.device.tn_device);
              if (child.device?.fe_device) allDevices.fe_device.push(...child.device.fe_device);
            }
          }
          
          return allDevices;
        }
        
        if (node.children) {
          const found = findDevicesInNestedObj(node.children, targetId);
          if (found && (found.tn_device?.length > 0 || found.fe_device?.length > 0)) {
            return found;
          }
        }
      }
      return { tn_device: [], fe_device: [] };
    }
    
    const deviceData = findDevicesInNestedObj(originalData, nodeId);
    
    if (deviceData.tn_device?.length > 0) {
      tnDevices.value = deviceData.tn_device.map((d: any) => ({
        id: d.id, code: d.code || '', name: d.name || '未命名设备', type: 'tn' as const
      }));
    }
    if (deviceData.fe_device?.length > 0) {
      feDevices.value = deviceData.fe_device.map((d: any) => ({
        id: d.id, code: d.code || '', name: d.name || '未命名设备', type: 'fe' as const
      }));
    }
    
    if (tnDevices.value.length > 0) {
      selectedDeviceId.value = tnDevices.value[0].id;
      handleDeviceSelect(tnDevices.value[0].id);
    } else if (feDevices.value.length > 0) {
      selectedDeviceId.value = feDevices.value[0].id;
      handleDeviceSelect(feDevices.value[0].id);
    }
  } catch (error: any) {
    ElMessage.error('加载设备失败：' + error.message);
  } finally {
    deviceLoading.value = false;
  }
};

// 设备选择
const handleDeviceSelect = async (deviceId: string) => {
  const devices = [...tnDevices.value, ...feDevices.value];
  selectedDevice.value = devices.find(d => d.id === deviceId) || null;
  
  if (selectedDevice.value) {
    deviceType.value = selectedDevice.value.type;
    await loadImages(deviceId);
  }
};

// 加载图片
const loadImages = async (deviceId: string) => {
  try {
    const response = await generalDeviceAPI.getAllImagesForAnnotation(deviceId, deviceType.value);
    if (response.code === 0 && Array.isArray(response.data)) {
      images.value = response.data;
      if (images.value.length > 0) {
        selectImage(images.value[0]);
      }
    } else {
      images.value = [];
    }
  } catch (error: any) {
    ElMessage.error('加载图片失败：' + error.message);
    images.value = [];
  }
};

// 选择图片
const selectImage = (image: AnnotatableImage) => {
  selectedImage.value = image;
};

// ✅ 框更新回调
const onBoxesUpdate = (newBoxCoords: string) => {
  if (!selectedImage.value) return;
  
  // 实时更新当前图片的标注数据
  selectedImage.value.box_coords = newBoxCoords;
  selectedImage.value.quantity = newBoxCoords ? newBoxCoords.split(';').filter(s => s.trim()).length : 0;
  
  // 同步更新列表中的显示
  const idx = images.value.findIndex(img => img.imageid === selectedImage.value!.imageid);
  if (idx !== -1) {
    images.value[idx].box_coords = newBoxCoords;
    images.value[idx].quantity = selectedImage.value.quantity;
  }
};

// ✅ 保存标注
const saveAnnotations = async () => {
  if (!selectedImage.value) return;
  
  saving.value = true;
  try {
    await adminDeviceAPI.setImageDesc({
      image_id: selectedImage.value.imageid,
      quantity: selectedImage.value.quantity,
      box_coords: selectedImage.value.box_coords
    });
    
    ElMessage.success('标注保存成功！');
  } catch (error: any) {
    ElMessage.error('保存失败：' + error.message);
  } finally {
    saving.value = false;
  }
};

// 初始化
onMounted(() => {
  loadTreeData();
});
</script>

<style scoped lang="scss">
.annotation-manager {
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
    height: calc(100vh - 180px);

    .tree-panel, .device-panel {
      flex: 1;
      background: #fff;
      padding: 24px;
      border-radius: 4px;
      box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
      overflow-y: auto;
    }

    .annotation-panel {
      flex: 2;
      background: #fff;
      padding: 24px;
      border-radius: 4px;
      box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
      display: flex;
      flex-direction: column;

      .image-list {
        margin-bottom: 16px;
        border-bottom: 1px solid #e4e7ed;
        padding-bottom: 16px;

        .image-thumbs {
          display: flex;
          gap: 8px;
          padding: 8px 0;

          .image-thumb {
            position: relative;
            cursor: pointer;
            border: 2px solid transparent;
            border-radius: 4px;
            transition: all 0.3s;

            &:hover {
              border-color: #409eff;
            }

            &.active {
              border-color: #67c23a;
            }

            .thumb-img {
              width: 100px;
              height: 100px;
              display: block;
            }

            .thumb-info {
              position: absolute;
              bottom: 0;
              left: 0;
              right: 0;
              background: rgba(0, 0, 0, 0.7);
              color: #fff;
              padding: 2px 4px;
              font-size: 12px;
              text-align: center;
            }
          }
        }
      }

      .annotator-container {
        flex: 1;
        position: relative;
        min-height: 500px;
      }

      .action-bar {
        margin-top: 16px;
        padding-top: 16px;
        border-top: 1px solid #e4e7ed;
        display: flex;
        gap: 12px;
      }
    }
  }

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
  }
}
</style>