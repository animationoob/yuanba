<template>
  <div class="delete-manager">
    <div class="page-header">
      <h2 class="page-title">数据删除管理</h2>
      <p class="page-desc">删除地图节点、用户或设备（操作不可恢复，请谨慎操作）</p>
    </div>

    <el-tabs v-model="activeTab" type="border-card" class="delete-tabs">
      <!-- ==================== 删除地图节点 ==================== -->
      <el-tab-pane label="🗑️ 删除地图节点" name="node">
        <el-row :gutter="24">
          <el-col :span="10">
            <div class="panel-card">
              <div class="panel-header">
                <span class="panel-title">选择要删除的节点</span>
                <el-button link type="primary" @click="loadNodeTree" :loading="nodeLoading">
                  <el-icon><Refresh /></el-icon>
                </el-button>
              </div>
              <div class="tree-wrapper">
                <el-tree
                  v-if="nodeTreeData.length > 0"
                  ref="nodeTreeRef"
                  :data="nodeTreeData"
                  :props="{ children: 'children', label: 'name' }"
                  node-key="id"
                  highlight-current
                  @node-click="handleNodeSelect"
                  class="delete-tree"
                >
                  <template #default="{ node, data }">
                    <div class="tree-node-content">
                      <el-icon class="node-icon">
                        <OfficeBuilding v-if="data.level === 0" />
                        <Location v-else />
                      </el-icon>
                      <span class="node-label">{{ node.label }}</span>
                      <el-tag size="small" type="info">ID: {{ data.id }}</el-tag>
                    </div>
                  </template>
                </el-tree>
                <el-empty v-else description="暂无节点数据" />
              </div>
            </div>
          </el-col>

          <el-col :span="14">
            <div class="panel-card danger-zone" v-if="selectedNode">
              <div class="danger-header">
                <el-icon><Warning /></el-icon>
                <span>即将删除以下节点</span>
              </div>
              
              <el-descriptions :column="1" border class="danger-desc">
                <el-descriptions-item label="节点ID">{{ selectedNode.id }}</el-descriptions-item>
                <el-descriptions-item label="节点名称">{{ selectedNode.name }}</el-descriptions-item>
                <el-descriptions-item label="节点层级">Level {{ selectedNode.level }}</el-descriptions-item>
                <el-descriptions-item label="完整路径">
                  <el-tag type="info" class="path-tag">{{ selectedNode.path }}</el-tag>
                </el-descriptions-item>
                <el-descriptions-item label="坐标" v-if="selectedNode.coordi">
                  {{ formatCoordi(selectedNode.coordi) }}
                </el-descriptions-item>
              </el-descriptions>

              <div class="danger-tip">
                <el-alert
                  title="警告：删除节点前请确保该节点下没有子节点和设备，否则会删除失败！"
                  type="warning"
                  :closable="false"
                  show-icon
                />
              </div>

              <el-button 
                type="danger" 
                size="large" 
                @click="handleDeleteNode"
                :loading="deletingNode"
                class="delete-btn"
              >
                <el-icon><Delete /></el-icon>
                确认删除该节点
              </el-button>
            </div>

            <div v-else class="panel-card empty-selection">
              <el-empty description="请在左侧选择要删除的节点" />
            </div>
          </el-col>
        </el-row>
      </el-tab-pane>

      <!-- ==================== 删除用户 ==================== -->
      <el-tab-pane label="👤 删除用户" name="user">
        <div class="panel-card">
          <div class="panel-header">
            <span class="panel-title">用户列表</span>
            <el-button type="primary" link @click="loadUsers" :loading="userLoading">
              <el-icon><Refresh /></el-icon>
              刷新列表
            </el-button>
          </div>

          <el-table 
            :data="users" 
            v-loading="userLoading"
            style="width: 100%"
            :row-class-name="tableRowClassName"
          >
            <el-table-column prop="id" label="用户ID" width="280" />
            <el-table-column prop="name" label="用户名" width="150" />
            <el-table-column prop="mapname" label="所属节点">
              <template #default="{ row }">
                <el-tag type="success" v-if="row.mapname">{{ row.mapname }}</el-tag>
                <span v-else class="text-gray">未分配</span>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="120" fixed="right">
              <template #default="{ row }">
                <el-popconfirm
                  title="确定删除该用户吗？此操作不可恢复！"
                  confirm-button-text="确定"
                  cancel-button-text="取消"
                  confirm-button-type="danger"
                  @confirm="handleDeleteUser(row)"
                >
                  <template #reference>
                    <el-button type="danger" link size="small">
                      <el-icon><Delete /></el-icon>
                      删除
                    </el-button>
                  </template>
                </el-popconfirm>
              </template>
            </el-table-column>
          </el-table>

          <div class="user-tips">
            <el-alert
              title="注意：超级管理员（authority=1）无法被删除"
              type="info"
              :closable="false"
              show-icon
            />
          </div>
        </div>
      </el-tab-pane>

      <!-- ==================== 删除设备 ==================== -->
      <el-tab-pane label="🔧 删除设备" name="device">
        <el-row :gutter="24">
          <el-col :span="8">
            <div class="panel-card">
              <div class="panel-header">
                <span class="panel-title">选择节点查看设备</span>
                <el-button link type="primary" @click="loadNodeTree" :loading="nodeLoading">
                  <el-icon><Refresh /></el-icon>
                </el-button>
              </div>
              <div class="tree-wrapper">
                <!-- 使用与删除地图节点相同的 nodeTreeData -->
                <el-tree
                  v-if="nodeTreeData.length > 0"
                  :data="nodeTreeData"
                  :props="{ children: 'children', label: 'name' }"
                  node-key="id"
                  highlight-current
                  @node-click="handleDeviceNodeSelect"
                  class="delete-tree"
                >
                  <template #default="{ node, data }">
                    <div class="tree-node-content">
                      <el-icon class="node-icon">
                        <OfficeBuilding v-if="data.level === 0" />
                        <Location v-else />
                      </el-icon>
                      <span class="node-label">{{ node.label }}</span>
                      <el-tag size="small" type="info">ID: {{ data.id }}</el-tag>
                    </div>
                  </template>
                </el-tree>
                <el-empty v-else description="暂无节点数据" />
              </div>
            </div>
          </el-col>

          <el-col :span="16">
            <div class="panel-card" v-if="selectedDeviceNode">
              <div class="panel-header">
                <span class="panel-title">
                  {{ selectedDeviceNode.name }} 下的设备
                  <el-tag type="info" class="device-count">
                    共 {{ allDevices.length }} 个
                  </el-tag>
                </span>
              </div>

              <!-- 天牛设备 -->
              <div v-if="tnDevices.length > 0" class="device-section">
                <div class="section-title">
                  <el-icon><Box /></el-icon>
                  天牛设备 ({{ tnDevices.length }})
                </div>
                <el-table :data="tnDevices" size="small">
                  <el-table-column prop="code" label="设备编码" width="120" />
                  <el-table-column prop="name" label="设备名称" />
                  <el-table-column label="坐标" width="180">
                    <template #default="{ row }">
                      {{ formatCoordi(row.coordi) }}
                    </template>
                  </el-table-column>
                  <el-table-column label="操作" width="80" fixed="right">
                    <template #default="{ row }">
                      <el-button type="danger" link size="small" @click="handleDeleteDevice(row, 'tn')">
                        删除
                      </el-button>
                    </template>
                  </el-table-column>
                </el-table>
              </div>

              <!-- 飞蛾设备 -->
              <div v-if="feDevices.length > 0" class="device-section">
                <div class="section-title">
                  <el-icon><Opportunity /></el-icon>
                  飞蛾设备 ({{ feDevices.length }})
                </div>
                <el-table :data="feDevices" size="small">
                  <el-table-column prop="code" label="设备编码" width="120" />
                  <el-table-column prop="name" label="设备名称" />
                  <el-table-column label="坐标" width="180">
                    <template #default="{ row }">
                      {{ formatCoordi(row.coordi) }}
                    </template>
                  </el-table-column>
                  <el-table-column label="操作" width="80" fixed="right">
                    <template #default="{ row }">
                      <el-button type="danger" link size="small" @click="handleDeleteDevice(row, 'fe')">
                        删除
                      </el-button>
                    </template>
                  </el-table-column>
                </el-table>
              </div>

              <!-- 气象设备 -->
              <div v-if="wtDevices.length > 0" class="device-section">
                <div class="section-title">
                  <el-icon><PartlyCloudy /></el-icon>
                  气象设备 ({{ wtDevices.length }})
                </div>
                <el-table :data="wtDevices" size="small">
                  <el-table-column prop="code" label="设备编码" width="120" />
                  <el-table-column prop="name" label="设备名称" />
                  <el-table-column label="坐标" width="180">
                    <template #default="{ row }">
                      {{ formatCoordi(row.coordi) }}
                    </template>
                  </el-table-column>
                  <el-table-column label="操作" width="80" fixed="right">
                    <template #default="{ row }">
                      <el-button type="danger" link size="small" @click="handleDeleteDevice(row, 'wt')">
                        删除
                      </el-button>
                    </template>
                  </el-table-column>
                </el-table>
              </div>

              <!-- 测报灯设备 -->
              <div v-if="ybDevices.length > 0" class="device-section">
                <div class="section-title">
                  <el-icon><FirstAidKit /></el-icon>
                  测报灯设备 ({{ ybDevices.length }})
                </div>
                <el-table :data="ybDevices" size="small">
                  <el-table-column prop="code" label="设备编码" width="120" />
                  <el-table-column prop="name" label="设备名称" />
                  <el-table-column label="坐标" width="180">
                    <template #default="{ row }">
                      {{ formatCoordi(row.coordi) }}
                    </template>
                  </el-table-column>
                  <el-table-column label="操作" width="80" fixed="right">
                    <template #default="{ row }">
                      <el-button type="danger" link size="small" @click="handleDeleteDevice(row, 'yb')">
                        删除
                      </el-button>
                    </template>
                  </el-table-column>
                </el-table>
              </div>

              <el-empty 
                v-if="allDevices.length === 0" 
                description="该节点下暂无设备" 
                class="device-empty"
              />
            </div>

            <div v-else class="panel-card empty-selection">
              <el-empty description="请在左侧选择节点查看设备" />
            </div>
          </el-col>
        </el-row>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue';
import { ElMessage, ElMessageBox } from 'element-plus';
import { adminDeviceAPI } from '@/api/adminDevice';
import { adminUserAPI } from '@/api/adminUser';
import { generalDeviceAPI } from '@/api/generalDevice';
import type { MapTreeNode } from '@/api/types';
import { 
  Refresh, 
  OfficeBuilding, 
  Location, 
  Delete, 
  Warning,
  Box,
  Opportunity,
  PartlyCloudy,
  FirstAidKit
} from '@element-plus/icons-vue';

const activeTab = ref('node');

// ==================== 地图节点删除（共享树数据）====================
const nodeTreeRef = ref();
const nodeTreeData = ref<MapTreeNode[]>([]);
const nodeLoading = ref(false);

// 加载地图节点树（共享方法）
const loadNodeTree = async () => {
  nodeLoading.value = true;
  try {
    const response = await generalDeviceAPI.getMapTree();
    if (response.code === 0) {
      nodeTreeData.value = response.data || [];
    } else {
      ElMessage.error('加载节点失败：' + response.msg);
    }
  } catch (error: any) {
    ElMessage.error('加载节点失败：' + error.message);
  } finally {
    nodeLoading.value = false;
  }
};

// ==================== 地图节点删除专用 ====================
const selectedNode = ref<MapTreeNode | null>(null);
const deletingNode = ref(false);

const handleNodeSelect = (data: MapTreeNode) => {
  selectedNode.value = data;
};

const handleDeleteNode = async () => {
  if (!selectedNode.value) return;
  
  try {
    await ElMessageBox.confirm(
      `确定要删除节点 "${selectedNode.value.name}" (ID: ${selectedNode.value.id}) 吗？<br><strong>该节点下的所有子节点和设备也将被一并删除！</strong>`,
      '危险操作确认',
      {
        confirmButtonText: '确认删除',
        cancelButtonText: '取消',
        type: 'warning',
        dangerouslyUseHTMLString: true,
        confirmButtonClass: 'el-button--danger'
      }
    );
    
    deletingNode.value = true;
    const response = await adminDeviceAPI.removeMapNode({
      map_node_id: selectedNode.value.id
    });
    
    if (response.code === 0) {
      ElMessage.success('节点删除成功');
      selectedNode.value = null;
      await loadNodeTree();
    } else {
      throw new Error(response.msg);
    }
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败：' + error.message);
    }
  } finally {
    deletingNode.value = false;
  }
};

// ==================== 用户删除 ====================
const users = ref<any[]>([]);
const userLoading = ref(false);

const loadUsers = async () => {
  userLoading.value = true;
  try {
    const response = await adminUserAPI.getUsersList();
    if (response.code === 0) {
      users.value = response.data || [];
    } else {
      ElMessage.error('加载用户失败：' + response.msg);
    }
  } catch (error: any) {
    ElMessage.error('加载用户失败：' + error.message);
  } finally {
    userLoading.value = false;
  }
};

const handleDeleteUser = async (row: any) => {
  try {
    const response = await adminUserAPI.deleteUser(row.id);
    if (response.code === 0) {
      ElMessage.success(`用户 ${row.name} 已删除`);
      await loadUsers();
    } else {
      throw new Error(response.msg);
    }
  } catch (error: any) {
    ElMessage.error('删除失败：' + error.message);
  }
};

const tableRowClassName = ({ row }: { row: any }) => {
  return row.authority === '1' ? 'super-admin-row' : '';
};

// ==================== 设备删除 ====================
const selectedDeviceNode = ref<MapTreeNode | null>(null);
const tnDevices = ref<any[]>([]);
const feDevices = ref<any[]>([]);
const wtDevices = ref<any[]>([]);
const ybDevices = ref<any[]>([]);

const allDevices = computed(() => [
  ...tnDevices.value,
  ...feDevices.value,
  ...wtDevices.value,
  ...ybDevices.value
]);

// 选择设备节点 - 使用与地图节点相同的树组件
const handleDeviceNodeSelect = async (data: MapTreeNode) => {
  selectedDeviceNode.value = data;
  await loadDevicesByNode(data);
};

// 根据节点加载设备 - 在设备树中查找对应节点的设备
const loadDevicesByNode = async (node: MapTreeNode) => {
  tnDevices.value = [];
  feDevices.value = [];
  wtDevices.value = [];
  ybDevices.value = [];
  
  try {
    // 使用新接口直接获取该节点下的设备
    const response = await generalDeviceAPI.getDevicesByNodeId(node.id);
    if (response.code === 0 && response.data) {
      tnDevices.value = response.data.tn_device || [];
      feDevices.value = response.data.fe_device || [];
      wtDevices.value = response.data.wt_device || [];
      ybDevices.value = response.data.yb_device || [];
    } else {
      ElMessage.error('加载设备失败：' + response.msg);
    }
  } catch (error: any) {
    console.error('加载设备失败:', error);
    ElMessage.error('加载设备失败：' + error.message);
  }
};

const handleDeleteDevice = async (row: any, type: 'tn' | 'fe' | 'wt' | 'yb') => {
  const typeNames = { tn: '天牛', fe: '飞蛾', wt: '气象', yb: '测报灯' };
  
  try {
    await ElMessageBox.confirm(
      `确定要删除${typeNames[type]}设备 "${row.name}" (${row.code}) 吗？`,
      '确认删除',
      {
        confirmButtonText: '确认',
        cancelButtonText: '取消',
        type: 'warning'
      }
    );
    
    let response;
    switch (type) {
      case 'tn':
        response = await adminDeviceAPI.removeTnDevice(row.id);
        break;
      case 'fe':
        response = await adminDeviceAPI.removeFeDevice(row.id);
        break;
      case 'wt':
        response = await adminDeviceAPI.removeWtDevice(row.id);
        break;
      case 'yb':
        response = await adminDeviceAPI.removeYbDevice(row.id);
        break;
    }
    
    if (response!.code === 0) {
      ElMessage.success('设备删除成功');
      if (selectedDeviceNode.value) {
        await loadDevicesByNode(selectedDeviceNode.value);
      }
    } else {
      throw new Error(response!.msg);
    }
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败：' + error.message);
    }
  }
};

// ==================== 工具函数 ====================
const formatCoordi = (coordi: any): string => {
  if (!coordi) return '无';
  if (typeof coordi === 'string') {
    try {
      const parsed = JSON.parse(coordi);
      if (parsed.lng !== undefined && parsed.lat !== undefined) {
        return `${parsed.lng.toFixed(4)}, ${parsed.lat.toFixed(4)}`;
      }
    } catch {
      return coordi;
    }
  }
  if (typeof coordi === 'object' && coordi.lng !== undefined) {
    return `${coordi.lng.toFixed(4)}, ${coordi.lat.toFixed(4)}`;
  }
  return String(coordi).substring(0, 20);
};

onMounted(() => {
  loadNodeTree(); // 加载共享的树数据
  loadUsers();
});
</script>

<style scoped lang="scss">
.delete-manager {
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

  .delete-tabs {
    background: #fff;
    
    :deep(.el-tabs__header) {
      margin-bottom: 0;
    }
    
    :deep(.el-tabs__content) {
      padding: 24px;
      background: #f5f7fa;
      min-height: 600px;
    }
  }

  .panel-card {
    background: #fff;
    border-radius: 8px;
    padding: 20px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
    height: 100%;

    .panel-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 16px;
      padding-bottom: 12px;
      border-bottom: 1px solid #e4e7ed;

      .panel-title {
        font-size: 16px;
        font-weight: 600;
        color: #303133;
        
        .device-count {
          margin-left: 8px;
          font-weight: normal;
        }
      }
    }

    .tree-wrapper {
      height: 500px;
      overflow-y: auto;

      .delete-tree {
        .tree-node-content {
          display: flex;
          align-items: center;
          gap: 8px;
          padding: 4px 0;

          .node-icon {
            color: #409eff;
          }

          .node-label {
            flex: 1;
          }
        }

        :deep(.el-tree-node__content) {
          height: 40px;
          border-radius: 4px;
          
          &:hover {
            background-color: #f5f7fa;
          }
        }

        :deep(.el-tree-node.is-current > .el-tree-node__content) {
          background-color: #fef0f0;
          color: #f56c6c;
        }
      }
    }
  }

  .danger-zone {
    border: 1px solid #fde2e2;
    background: #fff5f5;
    
    .danger-header {
      display: flex;
      align-items: center;
      gap: 8px;
      color: #f56c6c;
      font-size: 18px;
      font-weight: 600;
      margin-bottom: 20px;
    }

    .danger-desc {
      background: #fff;
      margin-bottom: 20px;

      .path-tag {
        word-break: break-all;
        line-height: 1.5;
      }
    }

    .danger-tip {
      margin-bottom: 20px;
    }

    .delete-btn {
      width: 100%;
    }
  }

  .empty-selection {
    display: flex;
    align-items: center;
    justify-content: center;
    height: 500px;
  }

  .user-tips {
    margin-top: 16px;
  }

  .device-section {
    margin-bottom: 24px;
    
    .section-title {
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 14px;
      font-weight: 600;
      color: #606266;
      margin-bottom: 12px;
      padding: 8px 12px;
      background: #f5f7fa;
      border-radius: 4px;
      
      .el-icon {
        color: #409eff;
      }
    }
  }

  .device-empty {
    padding: 60px 0;
  }

  .text-gray {
    color: #909399;
  }
}

// 表格行样式
:deep(.super-admin-row) {
  background-color: #fdf6ec;
  
  td {
    color: #e6a23c;
  }
}
</style>