
<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue';
import { 
  Bell, 
  CircleCheck, 
  Warning, 
  InfoFilled, 
  Check,
  MoreFilled,
  Timer
} from '@element-plus/icons-vue';
import { ElMessage } from 'element-plus';
import { adminUserAPI } from '@/api/adminUser';

// 公告类型定义（匹配后端）
interface Notice {
  id: string;
  title: string;
  content: string;
  type: 'urgent' | 'warning' | 'info' | 'success';
  createTime: string;
  isRead: boolean;
  senderName: string;
  priority: string;
}

// 状态
const notices = ref<Notice[]>([]);
const expandedId = ref<string | null>(null);
const loading = ref(false);
const filterType = ref<string>('all');
const showUnreadOnly = ref(false);
const autoRefreshTimer = ref<number | null>(null);

// 类型配置（映射后端 priority 到前端样式）
const typeConfig = {
  urgent: { label: '紧急', color: '#f56c6c', icon: Warning, bgColor: '#fef0f0' },
  warning: { label: '警告', color: '#e6a23c', icon: InfoFilled, bgColor: '#fdf6ec' },
  info: { label: '信息', color: '#909399', icon: InfoFilled, bgColor: '#f4f4f5' },
  success: { label: '成功', color: '#67c23a', icon: CircleCheck, bgColor: '#f0f9eb' }
};

// 优先级映射（后端 -> 前端）
const priorityMap: Record<string, 'urgent' | 'warning' | 'info' | 'success'> = {
  'urgent': 'urgent',
  'system': 'warning',
  'normal': 'info'
};

// 过滤后的公告列表
const filteredNotices = computed(() => {
  let list = notices.value;
  
  if (filterType.value !== 'all') {
    list = list.filter(n => n.type === filterType.value);
  }
  
  if (showUnreadOnly.value) {
    list = list.filter(n => !n.isRead);
  }
  
  // 未读排在前面，时间倒序
  return list.sort((a, b) => {
    if (a.isRead === b.isRead) {
      return new Date(b.createTime).getTime() - new Date(a.createTime).getTime();
    }
    return a.isRead ? 1 : -1;
  });
});

// 统计
const unreadCount = computed(() => notices.value.filter(n => !n.isRead).length);
const urgentCount = computed(() => notices.value.filter(n => n.type === 'urgent' && !n.isRead).length);

// 加载公告列表
const loadNotices = async () => {
  loading.value = true;
  try {
    const res = await adminUserAPI.getAnnouncements({ 
      page_size: 50,  // 组件内显示最近50条
      unread_only: false 
    });
    
    if (res.code === 0 && res.data) {
      notices.value = res.data.items.map((item: any) => ({
        id: item.id,
        title: item.title,
        content: item.content,
        type: priorityMap[item.priority] || 'info',
        createTime: item.created_at,
        isRead: item.is_read,
        senderName: item.sender_name || '系统管理员',
        priority: item.priority
      }));
    }
  } catch (error) {
    console.error('加载公告失败:', error);
  } finally {
    loading.value = false;
  }
};

// 切换详情展开
const toggleExpand = async (notice: Notice) => {
  const isExpanding = expandedId.value !== notice.id;
  expandedId.value = isExpanding ? notice.id : null;
  
  // 展开时如果是未读，自动标记为已读
  if (isExpanding && !notice.isRead) {
    await markAsRead(notice);
  }
};

// 标记已读
const markAsRead = async (notice: Notice) => {
  try {
    const res = await adminUserAPI.markAnnouncementRead(notice.id);
    if (res.code === 0) {
      notice.isRead = true;
    }
  } catch (error) {
    console.error('标记已读失败:', error);
  }
};

// 标记全部已读
const markAllAsRead = async () => {
  try {
    // 逐个标记未读公告（后端没有批量接口时）
    const unreadNotices = notices.value.filter(n => !n.isRead);
    for (const notice of unreadNotices) {
      await adminUserAPI.markAnnouncementRead(notice.id);
    }
    notices.value.forEach(n => n.isRead = true);
    ElMessage.success('全部标记为已读');
  } catch (error) {
    ElMessage.error('操作失败');
  }
};

// 格式化时间显示
const formatTime = (timeStr: string) => {
  if (!timeStr) return '--';
  const date = new Date(timeStr);
  const now = new Date();
  const diff = now.getTime() - date.getTime();
  
  // 小于1小时显示"X分钟前"
  if (diff < 3600000) {
    const minutes = Math.floor(diff / 60000);
    return minutes < 1 ? '刚刚' : `${minutes}分钟前`;
  }
  // 小于24小时显示"X小时前"
  if (diff < 86400000) {
    return `${Math.floor(diff / 3600000)}小时前`;
  }
  // 否则显示日期
  return `${date.getMonth() + 1}月${date.getDate()}日 ${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`;
};

// 自动刷新
onMounted(() => {
  loadNotices();
  // 每30秒刷新一次
  autoRefreshTimer.value = window.setInterval(() => {
    loadNotices();
  }, 30000);
});

onUnmounted(() => {
  if (autoRefreshTimer.value) {
    clearInterval(autoRefreshTimer.value);
  }
});
</script>

<template>
  <div class="notice-board" v-loading="loading">
    <!-- 头部 -->
    <div class="board-header">
      <div class="header-title">
        <el-badge :value="unreadCount" :hidden="unreadCount === 0" class="notice-badge">
          <el-icon class="title-icon"><Bell /></el-icon>
        </el-badge>
        <div class="title-text">
          <span class="main-title">系统公告</span>
          <span v-if="urgentCount > 0" class="urgent-tag">{{ urgentCount }}条紧急</span>
        </div>
      </div>
      
      <div class="header-actions">
        <el-tooltip content="刷新" placement="top">
          <el-button link type="primary" size="small" @click="loadNotices">
            <el-icon><Timer /></el-icon>
          </el-button>
        </el-tooltip>
        <el-tooltip content="全部标为已读" placement="top">
          <el-button 
            link 
            type="primary" 
            size="small" 
            @click="markAllAsRead"
            :disabled="unreadCount === 0"
          >
            <el-icon><Check /></el-icon>
          </el-button>
        </el-tooltip>
      </div>
    </div>

    <!-- 过滤器 -->
    <div class="filter-bar">
      <el-radio-group v-model="filterType" size="small">
        <el-radio-button label="all">全部</el-radio-button>
        <el-radio-button label="urgent">紧急</el-radio-button>
        <el-radio-button label="warning">系统</el-radio-button>
        <el-radio-button label="info">普通</el-radio-button>
      </el-radio-group>
      
      <el-checkbox v-model="showUnreadOnly" size="small">
        仅未读
      </el-checkbox>
    </div>

    <!-- 公告列表 -->
    <div class="notice-list">
      <div 
        v-for="notice in filteredNotices" 
        :key="notice.id"
        :class="['notice-item', { 
          unread: !notice.isRead, 
          expanded: expandedId === notice.id,
          urgent: notice.type === 'urgent'
        }]"
        @click="toggleExpand(notice)"
      >
        <!-- 左侧类型指示条 -->
        <div 
          class="type-indicator" 
          :style="{ backgroundColor: typeConfig[notice.type].color }"
        ></div>

        <div class="notice-content">
          <!-- 标题行 -->
          <div class="notice-header">
            <div class="title-row">
              <el-tag 
                size="small" 
                :type="notice.type as any"
                effect="light"
                class="type-tag"
              >
                {{ typeConfig[notice.type].label }}
              </el-tag>
              <span class="notice-title" :class="{ unread: !notice.isRead }">
                {{ notice.title }}
              </span>
              <el-icon v-if="!notice.isRead" class="unread-dot"><CircleCheck /></el-icon>
            </div>
            
            <div class="time-row">
              <el-icon class="time-icon"><Timer /></el-icon>
              <span class="time-text">{{ formatTime(notice.createTime) }}</span>
              <span class="sender-text">来自：{{ notice.senderName }}</span>
            </div>
          </div>

          <!-- 展开详情 -->
          <div v-show="expandedId === notice.id" class="notice-detail" @click.stop>
            <p class="detail-text">{{ notice.content }}</p>
            
            <div class="detail-meta">
              <span class="meta-item">发送人：{{ notice.senderName }}</span>
              <span class="meta-item">发送时间：{{ formatTime(notice.createTime) }}</span>
            </div>
          </div>
        </div>

        <!-- 展开箭头 -->
        <div class="expand-icon" :class="{ rotated: expandedId === notice.id }">
          <el-icon><MoreFilled /></el-icon>
        </div>
      </div>

      <!-- 空状态 -->
      <el-empty 
        v-if="filteredNotices.length === 0" 
        description="暂无公告"
        :image-size="60"
      >
        <template #description>
          <span style="color: #909399; font-size: 13px;">
            {{ showUnreadOnly ? '没有未读公告' : '暂无相关公告' }}
          </span>
        </template>
      </el-empty>
    </div>

    <!-- 底部统计 -->
    <div class="board-footer">
      <span class="footer-text">
        共 {{ notices.length }} 条公告，{{ unreadCount }} 条未读
      </span>
    </div>
  </div>
</template>
<style scoped lang="scss">
.notice-board {
  height: 100%;
  display: flex;
  flex-direction: column;
  background: #fff;
  border-radius: 12px;
  border: 1px solid #ebeef5;
  overflow: hidden;

  .board-header {
    padding: 16px 16px 12px;
    border-bottom: 1px solid #ebeef5;
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-shrink: 0;

    .header-title {
      display: flex;
      align-items: center;
      gap: 12px;

      .notice-badge {
        :deep(.el-badge__content) {
          border: none;
          font-size: 10px;
          height: 16px;
          line-height: 16px;
          padding: 0 5px;
        }
      }

      .title-icon {
        font-size: 20px;
        color: #409eff;
        background: #ecf5ff;
        padding: 8px;
        border-radius: 10px;
      }

      .title-text {
        display: flex;
        flex-direction: column;
        gap: 2px;

        .main-title {
          font-size: 16px;
          font-weight: 600;
          color: #303133;
          line-height: 1.2;
        }

        .urgent-tag {
          font-size: 11px;
          color: #f56c6c;
          background: #fef0f0;
          padding: 2px 6px;
          border-radius: 4px;
          width: fit-content;
          font-weight: 500;
        }
      }
    }

    .header-actions {
      display: flex;
      gap: 8px;
      
      .el-button {
        padding: 6px;
        border-radius: 6px;
        
        &:hover {
          background: #f5f7fa;
        }
      }
    }
  }

  .filter-bar {
    padding: 12px 16px;
    border-bottom: 1px solid #f0f2f5;
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-shrink: 0;
    gap: 12px;

    :deep(.el-radio-group) {
      .el-radio-button__inner {
        padding: 6px 12px;
        font-size: 12px;
      }
    }

    :deep(.el-checkbox__label) {
      font-size: 12px;
      color: #606266;
    }
  }

  .notice-list {
    flex: 1;
    overflow-y: auto;
    padding: 8px;

    .notice-item {
      display: flex;
      align-items: flex-start;
      padding: 12px;
      margin-bottom: 8px;
      background: #fafbfc;
      border-radius: 10px;
      cursor: pointer;
      transition: all 0.3s;
      position: relative;
      border: 1px solid transparent;

      &:hover {
        background: #f5f7fa;
        transform: translateX(2px);
      }

      &.unread {
        background: #fff;
        border-color: #e6f7ff;
        box-shadow: 0 2px 8px rgba(64, 158, 255, 0.08);
      }

      &.urgent {
        border-left: 3px solid #f56c6c;
      }

      &.expanded {
        background: #fff;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
      }

      .type-indicator {
        width: 3px;
        height: 100%;
        position: absolute;
        left: 0;
        top: 0;
        border-radius: 10px 0 0 10px;
        opacity: 0;
        transition: opacity 0.3s;
      }

      &:hover .type-indicator {
        opacity: 1;
      }

      .notice-content {
        flex: 1;
        min-width: 0;
        margin-right: 8px;

        .notice-header {
          .title-row {
            display: flex;
            align-items: center;
            gap: 8px;
            margin-bottom: 6px;

            .type-tag {
              font-size: 11px;
              height: 20px;
              padding: 0 6px;
              font-weight: 500;
            }

            .notice-title {
              font-size: 14px;
              color: #606266;
              font-weight: 500;
              flex: 1;
              overflow: hidden;
              text-overflow: ellipsis;
              white-space: nowrap;
              transition: color 0.3s;

              &.unread {
                color: #303133;
                font-weight: 600;
              }
            }

            .unread-dot {
              font-size: 8px;
              color: #409eff;
              animation: pulse 2s infinite;
            }
          }

          .time-row {
            display: flex;
            align-items: center;
            gap: 6px;
            font-size: 12px;
            color: #909399;

            .time-icon {
              font-size: 12px;
            }

            .sender-text {
              margin-left: 8px;
              padding-left: 8px;
              border-left: 1px solid #e4e7ed;
              color: #606266;
            }
          }
        }

        .notice-detail {
          margin-top: 12px;
          padding-top: 12px;
          border-top: 1px dashed #e4e7ed;
          animation: slideDown 0.3s ease;

          .detail-text {
            margin: 0 0 12px 0;
            font-size: 13px;
            color: #606266;
            line-height: 1.6;
          }

          .detail-meta {
            display: flex;
            flex-wrap: wrap;
            gap: 16px;
            font-size: 12px;
            color: #909399;
            margin-top: 8px;

            .meta-item {
              background: #f5f7fa;
              padding: 4px 8px;
              border-radius: 4px;
            }
          }
        }
      }

      .expand-icon {
        color: #c0c4cc;
        font-size: 12px;
        transition: transform 0.3s;
        margin-top: 4px;

        &.rotated {
          transform: rotate(180deg);
          color: #409eff;
        }
      }
    }
  }

  .board-footer {
    padding: 12px 16px;
    border-top: 1px solid #f0f2f5;
    text-align: center;
    flex-shrink: 0;

    .footer-text {
      font-size: 12px;
      color: #909399;
    }
  }
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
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

// 自定义滚动条
.notice-list::-webkit-scrollbar {
  width: 4px;
}

.notice-list::-webkit-scrollbar-track {
  background: transparent;
}

.notice-list::-webkit-scrollbar-thumb {
  background: #e4e7ed;
  border-radius: 2px;
}

.notice-list::-webkit-scrollbar-thumb:hover {
  background: #c0c4cc;
}
</style>