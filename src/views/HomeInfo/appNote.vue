<!-- src/views/AnnouncementView.vue -->
<template>
    <div class="announcement-container">
      <!-- 页面头部 -->
      <div class="page-header">
        <div class="header-left">
          <h2>公告通知</h2>
          <el-tag v-if="unreadCount > 0" type="danger" effect="dark">{{ unreadCount }} 条未读</el-tag>
        </div>
        <div class="header-right">
          <el-button 
            v-if="canPublish" 
            type="primary" 
            :icon="Plus"
            @click="openPublishDialog"
          >
            发布公告
          </el-button>
          <el-button :icon="Refresh" @click="refreshList">刷新</el-button>
        </div>
      </div>
  
      <!-- 筛选栏 -->
      <el-card class="filter-card" shadow="never">
        <el-form :model="filterForm" inline>
          <el-form-item label="阅读状态">
            <el-select v-model="filterForm.readStatus" placeholder="全部" clearable @change="handleFilterChange">
              <el-option label="全部" value="" />
              <el-option label="未读" value="unread" />
              <el-option label="已读" value="read" />
            </el-select>
          </el-form-item>
          <el-form-item label="优先级">
            <el-select v-model="filterForm.priority" placeholder="全部" clearable @change="handleFilterChange">
              <el-option label="全部" value="" />
              <el-option label="紧急" value="urgent" />
              <el-option label="普通" value="normal" />
              <el-option label="系统" value="system" />
            </el-select>
          </el-form-item>
          <el-form-item label="日期范围">
            <el-date-picker
              v-model="filterForm.dateRange"
              type="daterange"
              range-separator="至"
              start-placeholder="开始日期"
              end-placeholder="结束日期"
              value-format="YYYY-MM-DD"
              @change="handleFilterChange"
            />
          </el-form-item>
          <el-form-item>
            <el-input 
              v-model="filterForm.keyword" 
              placeholder="搜索标题/内容" 
              clearable
              style="width: 200px"
              @keyup.enter="handleFilterChange"
            >
              <template #prefix>
                <el-icon><Search /></el-icon>
              </template>
            </el-input>
          </el-form-item>
        </el-form>
      </el-card>
  
      <!-- 公告列表 -->
      <el-card class="list-card" shadow="never" v-loading="loading">
        <el-table 
          :data="announcementList" 
          style="width: 100%"
          @row-click="handleRowClick"
          highlight-current-row
        >
          <el-table-column width="60" align="center">
            <template #default="{ row }">
              <el-icon v-if="!row.is_read" size="18" color="#F56C6C"><Message /></el-icon>
              <el-icon v-else size="18" color="#909399"><Message /></el-icon>
            </template>
          </el-table-column>
          
          <el-table-column label="标题" min-width="300">
            <template #default="{ row }">
              <div class="title-cell" :class="{ 'unread': !row.is_read }">
                <el-tag v-if="row.priority === 'urgent'" type="danger" size="small" effect="dark" style="margin-right: 8px;">紧急</el-tag>
                <el-tag v-else-if="row.priority === 'system'" type="warning" size="small" style="margin-right: 8px;">系统</el-tag>
                <span class="title-text">{{ row.title }}</span>
                <el-tag v-if="!row.is_read" type="danger" effect="plain" size="small" style="margin-left: 8px;">未读</el-tag>
              </div>
            </template>
          </el-table-column>
  
          <el-table-column label="发送人" width="120" prop="sender_name" />
          
          <el-table-column label="发送时间" width="180" sortable>
            <template #default="{ row }">
              {{ formatDateTime(row.created_at) }}
            </template>
          </el-table-column>
  
          <el-table-column label="操作" width="150" fixed="right">
            <template #default="{ row }">
              <el-button link type="primary" @click.stop="viewDetail(row)">查看</el-button>
              <el-button v-if="canPublish && isSender(row)" link type="danger" @click.stop="deleteAnnounce(row)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
  
        <!-- 分页 -->
        <div class="pagination-wrapper">
          <el-pagination
            v-model:current-page="pagination.page"
            v-model:page-size="pagination.pageSize"
            :page-sizes="[10, 20, 50, 100]"
            :total="pagination.total"
            layout="total, sizes, prev, pager, next, jumper"
            @size-change="handleSizeChange"
            @current-change="handlePageChange"
          />
        </div>
      </el-card>
  
      <!-- 发布公告弹窗 -->
      <el-dialog
        v-model="publishVisible"
        title="发布公告"
        width="700px"
        destroy-on-close
      >
        <el-form 
          ref="publishFormRef"
          :model="publishForm"
          :rules="publishRules"
          label-width="100px"
        >
          <el-form-item label="标题" prop="title">
            <el-input 
              v-model="publishForm.title" 
              placeholder="请输入公告标题"
              maxlength="255"
              show-word-limit
            />
          </el-form-item>
  
          <el-form-item label="接收范围" prop="target_node_id">
            <el-tree-select
              v-model="publishForm.target_node_id"
              :data="nodeTree"
              :props="{ label: 'name', value: 'id', children: 'children' }"
              placeholder="选择接收节点（不选则发给所有人）"
              clearable
              check-strictly
              style="width: 100%"
            />
            <div class="form-tip" v-if="!isAdmin">只能选择您管辖范围内的节点</div>
          </el-form-item>
  
          <el-form-item label="优先级" prop="priority">
            <el-radio-group v-model="publishForm.priority">
              <el-radio label="normal">普通</el-radio>
              <el-radio label="urgent">紧急</el-radio>
              <el-radio label="system">系统</el-radio>
            </el-radio-group>
          </el-form-item>
  
          <el-form-item label="过期时间" prop="expires_at">
            <el-date-picker
              v-model="publishForm.expires_at"
              type="datetime"
              placeholder="选择公告过期时间（可选）"
              format="YYYY-MM-DD HH:mm"
              value-format="YYYY-MM-DDTHH:mm:ss"
              style="width: 100%"
            />
          </el-form-item>
  
          <el-form-item label="内容" prop="content">
            <el-input
              v-model="publishForm.content"
              type="textarea"
              :rows="8"
              placeholder="请输入公告内容..."
              maxlength="2000"
              show-word-limit
            />
          </el-form-item>
        </el-form>
  
        <template #footer>
          <span class="dialog-footer">
            <el-button @click="publishVisible = false">取消</el-button>
            <el-button type="primary" @click="submitPublish" :loading="publishLoading">发布</el-button>
          </span>
        </template>
      </el-dialog>
  
      <!-- 公告详情抽屉 -->
      <el-drawer
        v-model="detailVisible"
        :title="currentDetail?.title"
        size="600px"
      >
        <div v-if="currentDetail" class="detail-container">
          <div class="detail-meta">
            <div class="meta-item">
              <span class="label">发送人：</span>
              <span class="value">{{ currentDetail.sender_name || '系统管理员' }}</span>
            </div>
            <div class="meta-item">
              <span class="label">发送时间：</span>
              <span class="value">{{ formatDateTime(currentDetail.created_at) }}</span>
            </div>
            <div class="meta-item" v-if="currentDetail.expires_at">
              <span class="label">过期时间：</span>
              <span class="value">{{ formatDateTime(currentDetail.expires_at) }}</span>
            </div>
            <div class="meta-item">
              <span class="label">优先级：</span>
              <el-tag :type="getPriorityType(currentDetail.priority)" size="small">
                {{ getPriorityText(currentDetail.priority) }}
              </el-tag>
            </div>
          </div>
          
          <el-divider />
          
          <div class="detail-content">
            <pre>{{ currentDetail.content }}</pre>
          </div>
  
          <div class="detail-actions" v-if="!currentDetail.is_read">
            <el-button type="primary" @click="markAsRead(currentDetail.id)">标记为已读</el-button>
          </div>
        </div>
      </el-drawer>
    </div>
  </template>
  
  <script setup lang="ts">
  import { ref, reactive, onMounted, computed } from 'vue'
  import { useRouter } from 'vue-router'
  import { ElMessage, ElMessageBox } from 'element-plus'
  import { Plus, Refresh, Search, Message } from '@element-plus/icons-vue'
  import { adminUserAPI } from '@/api/adminUser'
  import { generalDeviceAPI } from '@/api/generalDevice'
  import { useUserStore } from '@/stores/user'
  
  const router = useRouter()
  const userStore = useUserStore()
  
  // 权限判断
  const isAdmin = computed(() => userStore.userInfo?.authority === '1')
  const canPublish = computed(() => true) // 可根据实际业务调整，比如检查是否有下级节点
  
  // 列表数据
  const loading = ref(false)
  const announcementList = ref<any[]>([])
  const unreadCount = ref(0)
  
  // 筛选表单
  const filterForm = reactive({
    readStatus: '',
    priority: '',
    dateRange: null as string[] | null,
    keyword: ''
  })
  
  // 分页
  const pagination = reactive({
    page: 1,
    pageSize: 10,
    total: 0
  })
  
  // 发布相关
  const publishVisible = ref(false)
  const publishLoading = ref(false)
  const publishFormRef = ref()
  const nodeTree = ref<any[]>([])
  
  const publishForm = reactive({
    title: '',
    content: '',
    target_node_id: null as number | null,
    priority: 'normal',
    expires_at: null as string | null
  })
  
  const publishRules = {
    title: [{ required: true, message: '请输入标题', trigger: 'blur' }],
    content: [{ required: true, message: '请输入内容', trigger: 'blur' }]
  }
  
  // 详情相关
  const detailVisible = ref(false)
  const currentDetail = ref<any>(null)
  
  // 方法
  const loadList = async () => {
    loading.value = true
    try {
      const params: any = {
        page: pagination.page,
        page_size: pagination.pageSize
      }
  
      if (filterForm.readStatus === 'unread') {
        params.unread_only = true
      }
  
      const res = await adminUserAPI.getAnnouncements(params)
      if (res.code === 0) {
        announcementList.value = res.data.items
        pagination.total = res.data.total
        unreadCount.value = res.data.unread_count
      }
    } catch (error) {
      ElMessage.error('加载公告列表失败')
    } finally {
      loading.value = false
    }
  }
  
  const loadUnreadCount = async () => {
    try {
      const res = await adminUserAPI.getUnreadAnnouncementCount()
      if (res.code === 0) {
        unreadCount.value = res.data.count
      }
    } catch (error) {
      console.error('获取未读数失败', error)
    }
  }
  
  const loadNodeTree = async () => {
    try {
      const res = await generalDeviceAPI.getMapTree()
      if (res.code === 0) {
        nodeTree.value = res.data || []
      }
    } catch (error) {
      console.error('加载节点树失败', error)
    }
  }
  
  const handleFilterChange = () => {
    pagination.page = 1
    loadList()
  }
  
  const handlePageChange = (page: number) => {
    pagination.page = page
    loadList()
  }
  
  const handleSizeChange = (size: number) => {
    pagination.pageSize = size
    pagination.page = 1
    loadList()
  }
  
  const refreshList = () => {
    loadList()
    loadUnreadCount()
  }
  
  const openPublishDialog = () => {
    publishVisible.value = true
    // 重置表单
    publishForm.title = ''
    publishForm.content = ''
    publishForm.target_node_id = null
    publishForm.priority = 'normal'
    publishForm.expires_at = null
  }
  
  const submitPublish = async () => {
    if (!publishFormRef.value) return
    
    await publishFormRef.value.validate(async (valid: boolean) => {
      if (!valid) return
      
      publishLoading.value = true
      try {
        const res = await adminUserAPI.createAnnouncement(publishForm)
        if (res.code === 0) {
          ElMessage.success('公告发布成功')
          publishVisible.value = false
          refreshList()
        }
      } catch (error: any) {
        ElMessage.error(error.response?.data?.detail || '发布失败')
      } finally {
        publishLoading.value = false
      }
    })
  }
  
  const viewDetail = async (row: any) => {
    try {
      const res = await adminUserAPI.getAnnouncementDetail(row.id)
      if (res.code === 0) {
        currentDetail.value = res.data
        detailVisible.value = true
        
        // 如果是未读，刷新列表
        if (!row.is_read) {
          refreshList()
        }
      }
    } catch (error) {
      ElMessage.error('获取详情失败')
    }
  }
  
  const handleRowClick = (row: any) => {
    viewDetail(row)
  }
  
  const markAsRead = async (id: string) => {
    try {
      const res = await adminUserAPI.markAnnouncementRead(id)
      if (res.code === 0) {
        ElMessage.success('已标记为已读')
        if (currentDetail.value) {
          currentDetail.value.is_read = true
        }
        refreshList()
      }
    } catch (error) {
      ElMessage.error('操作失败')
    }
  }
  
  const deleteAnnounce = (row: any) => {
    ElMessageBox.confirm('确定要删除这条公告吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }).then(async () => {
      try {
        const res = await adminUserAPI.deleteAnnouncement(row.id)
        if (res.code === 0) {
          ElMessage.success('删除成功')
          refreshList()
        }
      } catch (error) {
        ElMessage.error('删除失败')
      }
    }).catch(() => {})
  }
  
  const isSender = (row: any) => {
    return row.sender_id === userStore.userInfo?.id
  }
  
  const formatDateTime = (datetime: string) => {
    if (!datetime) return '--'
    const date = new Date(datetime)
    return date.toLocaleString('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit'
    })
  }
  
  const getPriorityType = (priority: string) => {
    const map: Record<string, any> = {
      'urgent': 'danger',
      'system': 'warning',
      'normal': 'info'
    }
    return map[priority] || 'info'
  }
  
  const getPriorityText = (priority: string) => {
    const map: Record<string, string> = {
      'urgent': '紧急',
      'system': '系统',
      'normal': '普通'
    }
    return map[priority] || '普通'
  }
  
  onMounted(() => {
    loadList()
    loadUnreadCount()
    loadNodeTree()
  })
  </script>
  
  <style scoped lang="scss">
  .announcement-container {
    padding: 20px;
    background-color: #f5f7fa;
    min-height: 100vh;
  
    .page-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 20px;
  
      .header-left {
        display: flex;
        align-items: center;
        gap: 12px;
  
        h2 {
          margin: 0;
          font-size: 24px;
          color: #303133;
        }
      }
    }
  
    .filter-card {
      margin-bottom: 20px;
  
      :deep(.el-card__body) {
        padding-bottom: 0;
      }
    }
  
    .list-card {
      .title-cell {
        display: flex;
        align-items: center;
        
        .title-text {
          color: #606266;
        }
  
        &.unread {
          .title-text {
            color: #303133;
            font-weight: 600;
          }
        }
      }
  
      .pagination-wrapper {
        margin-top: 20px;
        display: flex;
        justify-content: flex-end;
      }
    }
  
    .form-tip {
      font-size: 12px;
      color: #909399;
      margin-top: 4px;
    }
  
    .detail-container {
      padding: 20px;
  
      .detail-meta {
        display: flex;
        flex-wrap: wrap;
        gap: 20px;
        margin-bottom: 20px;
  
        .meta-item {
          .label {
            color: #909399;
            margin-right: 8px;
          }
          .value {
            color: #606266;
          }
        }
      }
  
      .detail-content {
        pre {
          white-space: pre-wrap;
          word-wrap: break-word;
          font-family: inherit;
          font-size: 14px;
          line-height: 1.8;
          color: #303133;
          margin: 0;
          padding: 16px;
          background-color: #f5f7fa;
          border-radius: 4px;
        }
      }
  
      .detail-actions {
        margin-top: 30px;
        text-align: center;
      }
    }
  }
  </style>