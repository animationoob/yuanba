<template>
  <div class="user-node-manager">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2 class="page-title">用户管理</h2>
      <p class="page-desc">创建用户、分配地图节点、修改密码</p>
    </div>

    <!-- 创建用户表单 -->
    <div class="form-section">
      <el-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        label-width="100px"
        class="compact-form"
      >
        <el-form-item label="用户名" prop="username">
          <el-input
            v-model="formData.username"
            placeholder="输入用户名"
            clearable
            style="width: 300px"
          />
        </el-form-item>

        <el-form-item label="密码" prop="password">
          <el-input
            v-model="formData.password"
            placeholder="输入密码"
            show-password
            clearable
            style="width: 300px"
          />
        </el-form-item>

        <el-form-item label="地图节点" prop="map_node_id">
          <div class="node-selector">
            <el-input-number
              v-model="formData.map_node_id"
              :min="0"
              :precision="0"
              controls-position="right"
              style="width: 120px"
              disabled
            />
            <span class="selected-node-name" v-if="selectedNode">
              已选择: {{ selectedNode.name }}
            </span>
            <span class="selected-node-empty" v-else>
              请在右侧选择节点
            </span>
          </div>
        </el-form-item>

        <el-form-item>
          <el-button
            type="primary"
            @click="handleSubmit"
            :loading="submitting"
            icon="Plus"
          >
            创建用户
          </el-button>
          <el-button @click="handleReset" icon="Refresh">
            重置
          </el-button>
        </el-form-item>
      </el-form>

      <!-- 创建结果提示 -->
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
            <el-descriptions-item label="用户ID">
              <strong>{{ result.data.id }}</strong>
            </el-descriptions-item>
            <el-descriptions-item label="用户名">
              {{ result.data.username }}
            </el-descriptions-item>
            <el-descriptions-item label="节点ID">
              <el-tag size="small" type="info">
                {{ result.data.map_node_id }}
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="节点名称">
              <el-tag size="small" type="success">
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
        <h3 class="section-title">选择地图节点</h3>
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
        
        <el-empty v-else :description="treeLoading ? '加载中...' : '暂无数据'" />
      </div>
    </div>

    <!-- 用户列表（显示当前选中节点的用户） -->
    <div class="list-section">
      <div class="section-header">
        <h3 class="section-title">
          {{ selectedNode ? `${selectedNode.name} - 用户列表` : '全部用户列表' }}
          <el-tag size="small" type="info" v-if="users.length > 0" style="margin-left: 8px;">
            {{ users.length }} 人
          </el-tag>
        </h3>
        <div class="header-actions">
          <el-button 
            v-if="selectedNode" 
            link 
            type="info" 
            @click="showAllUsers"
            size="small"
          >
            显示全部
          </el-button>
          <el-button link type="primary" @click="refreshUsers" :loading="usersLoading">
            <el-icon><Refresh /></el-icon>
          </el-button>
        </div>
      </div>

      <div class="users-list">
        <el-scrollbar>
          <!-- 显示用户列表 -->
          <div
            v-for="user in users"
            :key="user.user_id || user.id"
            class="user-item"
          >
            <div class="user-info">
              <div class="user-main">
                <span class="user-name">{{ user.username || user.name }}</span>
                <el-tag 
                  size="small" 
                  :type="user.authority === '1' ? 'danger' : 'primary'"
                  class="user-role"
                >
                  {{ user.authority === '1' ? '超管' : '用户' }}
                </el-tag>
              </div>
              <div class="user-meta">
                <el-tag size="small" type="info">ID: {{ user.user_id || user.id }}</el-tag>
                <el-tag size="small" type="success" v-if="user.map_node_name || user.mapname">
                  {{ user.map_node_name || user.mapname }}
                </el-tag>
              </div>
            </div>
            <!-- 操作按钮 -->
            <div class="user-actions">
              <el-button 
                type="primary" 
                link 
                size="small"
                @click="handleResetPassword(user)"
              >
                <el-icon><Key /></el-icon>
                重置密码
              </el-button>
            </div>
          </div>
        </el-scrollbar>
        
        <!-- 空状态 -->
        <el-empty 
          v-if="users.length === 0 && !usersLoading" 
          :description="selectedNode ? '该节点下暂无用户' : '暂无用户'" 
        />
        
        <!-- 加载状态 -->
        <div v-if="usersLoading" class="loading-tip">
          <el-icon class="is-loading"><Refresh /></el-icon>
          <span>加载中...</span>
        </div>
      </div>
    </div>

    <!-- 修改密码对话框 -->
    <el-dialog
      v-model="passwordDialog.visible"
      title="重置用户密码"
      width="400px"
      :close-on-click-modal="false"
    >
      <div class="password-reset-info" v-if="passwordDialog.user">
        <p>
          <strong>用户：</strong>
          {{ passwordDialog.user.username || passwordDialog.user.name }}
        </p>
        <p>
          <strong>ID：</strong>
          {{ passwordDialog.user.user_id || passwordDialog.user.id }}
        </p>
      </div>
      
      <el-form 
        :model="passwordDialog.form" 
        :rules="passwordDialog.rules"
        ref="passwordFormRef"
        label-width="80px"
      >
        <el-form-item label="新密码" prop="newPassword">
          <el-input
            v-model="passwordDialog.form.newPassword"
            type="password"
            placeholder="请输入新密码"
            show-password
            clearable
          />
        </el-form-item>
        
        <el-form-item label="确认密码" prop="confirmPassword">
          <el-input
            v-model="passwordDialog.form.confirmPassword"
            type="password"
            placeholder="请再次输入新密码"
            show-password
            clearable
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <div class="dialog-footer">
          <el-button @click="passwordDialog.visible = false">取消</el-button>
          <el-button 
            type="primary" 
            @click="confirmResetPassword"
            :loading="passwordDialog.loading"
          >
            确认重置
          </el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, nextTick } from 'vue';
import { ElMessage, ElMessageBox } from 'element-plus';
import { adminUserAPI } from '@/api/adminUser';
import { generalDeviceAPI } from '@/api/generalDevice';
import type { MapTreeNode } from '@/api/types';
import { OfficeBuilding, Location, Refresh, Key } from '@element-plus/icons-vue';

const formRef = ref();
const treeRef = ref();
const passwordFormRef = ref();
const submitting = ref(false);
const usersLoading = ref(false);
const treeLoading = ref(false);

// 当前选中的节点
const selectedNode = ref<MapTreeNode | null>(null);

// 表单数据
const formData = reactive({
  username: '',
  password: '',
  map_node_id: 0,
});

const formRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 2, max: 50, message: '长度在 2 到 50 个字符', trigger: 'blur' },
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码至少6位', trigger: 'blur' },
  ],
  map_node_id: [
    { required: true, message: '请选择地图节点', trigger: 'blur' },
    { type: 'number', min: 0, message: '节点ID必须大于等于0', trigger: 'blur' },
  ],
};

// 结果提示
const result = reactive({
  visible: false,
  type: 'success' as 'success' | 'error',
  title: '',
  data: null as any,
});

// 用户列表（现在支持两种格式：全部用户和节点用户）
const users = ref<any[]>([]);

// 树数据
const treeData = ref<MapTreeNode[]>([]);
const treeProps = {
  children: 'children',
  label: 'name',
};

// 修改密码对话框状态
const passwordDialog = reactive({
  visible: false,
  loading: false,
  user: null as any,
  form: {
    newPassword: '',
    confirmPassword: ''
  },
  rules: {
    newPassword: [
      { required: true, message: '请输入新密码', trigger: 'blur' },
      { min: 6, message: '密码至少6位', trigger: 'blur' }
    ],
    confirmPassword: [
      { required: true, message: '请确认密码', trigger: 'blur' },
      {
        validator: (rule: any, value: string, callback: Function) => {
          if (value !== passwordDialog.form.newPassword) {
            callback(new Error('两次输入的密码不一致'));
          } else {
            callback();
          }
        },
        trigger: 'blur'
      }
    ]
  }
});

// 加载所有用户列表（原始方法）
const loadAllUsers = async () => {
  usersLoading.value = true;
  selectedNode.value = null; // 清除选中状态
  try {
    const response = await adminUserAPI.getUsersList();
    if (response.code === 0) {
      users.value = response.data || [];
    } else {
      ElMessage.error('加载用户列表失败：' + response.msg);
    }
  } catch (error: any) {
    ElMessage.error('加载用户列表失败：' + error.message);
  } finally {
    usersLoading.value = false;
  }
};

// 加载指定节点下的用户（新增方法）
const loadUsersByNode = async (nodeId: number) => {
  usersLoading.value = true;
  try {
    const response = await adminUserAPI.getUsersByMapNode(nodeId, false);
    if (response.code === 0) {
      // 新接口返回的数据结构不同，需要适配
      users.value = response.data?.users || [];
      const stats = response.data?.stats;
      if (stats) {
        ElMessage.success(`该节点下共有 ${stats.total} 位用户（超管${stats.admin}人，普通用户${stats.normal}人）`);
      }
    } else {
      ElMessage.error('加载节点用户失败：' + response.msg);
      users.value = [];
    }
  } catch (error: any) {
    ElMessage.error('加载节点用户失败：' + error.message);
    users.value = [];
  } finally {
    usersLoading.value = false;
  }
};

// 刷新用户列表（根据当前状态决定加载全部还是节点用户）
const refreshUsers = () => {
  if (selectedNode.value) {
    loadUsersByNode(selectedNode.value.id);
  } else {
    loadAllUsers();
  }
};

// 显示全部用户
const showAllUsers = () => {
  selectedNode.value = null;
  // 清空树的选择状态
  treeRef.value?.setCurrentKey(null);
  loadAllUsers();
  ElMessage.info('显示全部用户');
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

// 处理节点点击（修改后：自动加载该节点下的用户）
const handleNodeClick = async (data: MapTreeNode) => {
  selectedNode.value = data;
  formData.map_node_id = data.id;
  ElMessage.success(`已选择节点: ${data.name} (ID: ${data.id})，正在加载该节点下的用户...`);
  
  // 自动加载该节点下的用户
  await loadUsersByNode(data.id);
};

// 处理重置密码按钮点击
const handleResetPassword = (user: any) => {
  passwordDialog.user = user;
  passwordDialog.form.newPassword = '';
  passwordDialog.form.confirmPassword = '';
  passwordDialog.visible = true;
  
  // 等待对话框打开后重置表单验证
  nextTick(() => {
    passwordFormRef.value?.resetFields();
  });
};

// 确认重置密码
const confirmResetPassword = async () => {
  if (!passwordFormRef.value || !passwordDialog.user) return;
  
  await passwordFormRef.value.validate(async (valid: boolean) => {
    if (!valid) {
      ElMessage.error('请检查表单输入');
      return;
    }
    
    // 二次确认
    try {
      await ElMessageBox.confirm(
        `确定要重置用户 "${passwordDialog.user.username || passwordDialog.user.name}" 的密码吗？`,
        '确认重置',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }
      );
    } catch {
      return; // 用户取消
    }
    
    passwordDialog.loading = true;
    try {
      const userId = passwordDialog.user.user_id || passwordDialog.user.id;
      const response = await adminUserAPI.updateUserPassword(
        userId,
        passwordDialog.form.newPassword
      );
      
      if (response.code === 0) {
        ElMessage.success('密码重置成功');
        passwordDialog.visible = false;
      } else {
        throw new Error(response.msg || '重置失败');
      }
    } catch (error: any) {
      ElMessage.error('密码重置失败：' + error.message);
    } finally {
      passwordDialog.loading = false;
    }
  });
};

// 提交创建用户
const handleSubmit = async () => {
  if (!formRef.value) return;
  
  await formRef.value.validate(async (valid: boolean) => {
    if (!valid) {
      ElMessage.error('请检查表单输入');
      return;
    }
    
    submitting.value = true;
    try {
      console.log('创建用户请求:', formData);
      
      const response = await adminUserAPI.createUser({
        username: formData.username,
        password: formData.password,
        map_node_id: formData.map_node_id
      });
      
      if (response.code === 0) {
        result.type = 'success';
        result.title = '用户创建成功';
        result.data = {
          id: response.data?.id,
          username: formData.username,
          map_node_id: formData.map_node_id,
          node_name: selectedNode.value?.name,
        };
        result.visible = true;

        ElMessage.success(`用户 ${formData.username} 创建成功`);
        
        // 重置表单（保留节点选择）
        formData.username = '';
        formData.password = '';
        
        // 刷新用户列表（根据当前状态）
        await refreshUsers();
      } else {
        throw new Error(response.msg || '创建失败');
      }
    } catch (error: any) {
      console.error('创建失败:', error);
      result.type = 'error';
      result.title = `创建失败：${error.message}`;
      result.visible = true;
      
      ElMessage.error(error.message || '创建用户失败');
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
  // 重置后显示全部用户
  loadAllUsers();
  // 清空树选择
  treeRef.value?.setCurrentKey(null);
};

onMounted(() => {
  loadTreeData();
  loadAllUsers(); // 默认加载全部用户
});
</script>

<style scoped lang="scss">
.user-node-manager {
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

  /* 表单区域 */
  .form-section {
    background: #fff;
    padding: 24px;
    border-radius: 4px;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    margin-bottom: 24px;

    .compact-form {
      max-width: 600px;
    }

    .node-selector {
      display: flex;
      align-items: center;
      gap: 12px;

      .selected-node-name {
        font-size: 14px;
        color: #303133;
        font-weight: 500;
      }

      .selected-node-empty {
        font-size: 14px;
        color: #909399;
      }
    }

    .result-alert {
      margin-top: 24px;
    }
  }

  /* 地图树区域 */
  .tree-section {
    background: #fff;
    padding: 24px;
    border-radius: 4px;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    margin-bottom: 24px;

    .section-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 16px;

      .section-title {
        font-size: 16px;
        font-weight: 600;
        color: #303133;
      }
    }

    .tree-container {
      max-height: 400px;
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
  }

  /* 用户列表区域 */
  .list-section {
    background: #fff;
    padding: 24px;
    border-radius: 4px;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);

    .section-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 16px;

      .section-title {
        font-size: 16px;
        font-weight: 600;
        color: #303133;
        display: flex;
        align-items: center;
      }

      .header-actions {
        display: flex;
        gap: 8px;
      }
    }

    .users-list {
      max-height: 400px;
      overflow-y: auto;
      position: relative;

      .loading-tip {
        display: flex;
        align-items: center;
        justify-content: center;
        padding: 20px;
        color: #909399;
        gap: 8px;
      }

      .user-item {
        padding: 12px 16px;
        border-radius: 4px;
        margin-bottom: 8px;
        background: #f5f7fa;
        transition: all 0.3s;
        border-left: 3px solid transparent;
        display: flex;
        justify-content: space-between;
        align-items: center;

        &:hover {
          background: #e6f7ff;
          border-left-color: #409eff;
        }

        .user-info {
          flex: 1;
          
          .user-main {
            display: flex;
            align-items: center;
            gap: 8px;
            margin-bottom: 6px;

            .user-name {
              font-size: 14px;
              font-weight: 600;
              color: #303133;
            }

            .user-role {
              font-size: 12px;
            }
          }

          .user-meta {
            display: flex;
            gap: 8px;
            flex-wrap: wrap;
          }
        }

        .user-actions {
          margin-left: 12px;
          
          .el-button {
            padding: 4px 8px;
          }
        }
      }
    }
  }

  /* 密码重置对话框 */
  .password-reset-info {
    background: #f5f7fa;
    padding: 12px 16px;
    border-radius: 4px;
    margin-bottom: 20px;
    
    p {
      margin: 4px 0;
      color: #606266;
      font-size: 14px;
      
      strong {
        color: #303133;
        margin-right: 8px;
      }
    }
  }

  .dialog-footer {
    display: flex;
    justify-content: flex-end;
    gap: 12px;
  }
}
</style>