<script setup lang="ts">
import { isCollapse } from '@/utils/isCollapse'
import { Expand, Fold, ArrowDown } from "@element-plus/icons-vue"
import { useRouter } from 'vue-router'
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'

const router = useRouter()

// 用户名
const username = ref('用户')

// 页面加载时获取用户名
onMounted(() => {
  // 从 localStorage 获取用户名（登录时存储的）
  const storedUsername = localStorage.getItem('username')
  if (storedUsername) {
    username.value = storedUsername
  }
})

// 跳转到数据大屏
const goToScreen = () => {
  router.push('/screen')
}

// 退出登录
const handleLogout = () => {
  ElMessageBox.confirm(
    '确定要退出登录吗？',
    '退出确认',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning',
    }
  ).then(() => {
    // 清除登录信息
    localStorage.removeItem('token')
    localStorage.removeItem('username')
    
    ElMessage.success('已退出登录')
    
    // 跳转到登录页
    router.push('/login')
  }).catch(() => {
    // 取消退出，不做操作
  })
}
</script>

<template>
    <el-header>
        <el-icon @click="isCollapse = !isCollapse" style="color: aliceblue;">
            <Expand v-show="isCollapse" />
            <Fold v-show="!isCollapse" />
        </el-icon>

        <el-breadcrumb separator="/">
            <el-breadcrumb-item :to="{ path: '/home' }">
                <span style="color: white;"><strong>首页</strong></span>
            </el-breadcrumb-item>
            <el-divider direction="vertical" style="height: 100%; border-color: rgba(255,255,255,0.3);" />
            <el-breadcrumb-item>
                <el-button 
                    link 
                    type="primary" 
                    @click="goToScreen"
                    style="color: white; font-weight: bold; font-size: 14px; padding: 0;"
                >
                    数据大屏
                </el-button>
            </el-breadcrumb-item>
        </el-breadcrumb>

        <!-- 用户区域：显示用户名和头像 -->
        <el-dropdown @command="handleCommand">
            <span class="el-dropdown-link">
                <span class="username-text">{{ username }}</span>
                <el-avatar :size="36" :src="'https://cube.elemecdn.com/3/7c/3ea6beec64369c2642b92c6726f1epng.png'" />
                <el-icon class="el-icon--right" style="color: white; margin-left: 8px;">
                    <ArrowDown />
                </el-icon>
            </span>
            <template #dropdown>
                <el-dropdown-menu>
                    <el-dropdown-item disabled>
                        当前用户：{{ username }}
                    </el-dropdown-item>
                    <el-dropdown-item divided @click="handleLogout">
                        <span style="color: #f56c6c;">
                            <el-icon style="margin-right: 5px;"><SwitchButton /></el-icon>
                            退出登录
                        </span>
                    </el-dropdown-item>
                </el-dropdown-menu>
            </template>
        </el-dropdown>
    </el-header>
</template>

<style lang="scss" scoped>
.el-header {
    display: flex;
    background-color: #3c8dbc;
    align-items: center;
    height: 50px;

    .el-icon {
        margin-right: 16px;
    }
}

.el-breadcrumb {
    display: flex;
    align-items: center;
    flex: 1;  // 占据剩余空间
    
    :deep(.el-breadcrumb__item) {
        display: flex;
        align-items: center;
    }
    
    :deep(.el-breadcrumb__inner) {
        display: flex;
        align-items: center;
    }
    
    :deep(.el-button.is-link) {
        color: white;
        
        &:hover {
            color: #ecf5ff;
        }
    }
}

.el-dropdown {
    margin-left: auto;

    .el-dropdown-link {
        display: flex;
        justify-content: center;
        align-items: center;
        border: none;
        cursor: pointer;
        padding: 0 10px;
        height: 50px;
        transition: background-color 0.3s;

        &:hover {
            background-color: rgba(255, 255, 255, 0.1);
        }

        &:focus {
            outline: 0;
        }

        .username-text {
            color: white;
            margin-right: 10px;
            font-size: 14px;
            font-weight: 500;
            max-width: 100px;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }
    }
}

// 下拉菜单样式调整
:deep(.el-dropdown-menu) {
    min-width: 150px;
}
</style>