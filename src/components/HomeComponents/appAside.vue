<script setup lang="ts">
import { ref, computed, onMounted } from "vue";
import { isCollapse } from "@/utils/isCollapse";
import {
  Management,
  HomeFilled,
  Operation,
  LocationInformation,
  Eleme,
} from "@element-plus/icons-vue";
import { generalDeviceAPI } from "@/api/generalDevice";

// ==================== 动态设备类型控制 ====================

// 存储当前用户可查看的设备类型数组
const availableDeviceTypes = ref<string[]>([]);

// 计算属性：各类设备是否可见
const hasDeviceType = computed(() => ({
  tn: availableDeviceTypes.value.includes("tn_device"), // 天牛
  fe: availableDeviceTypes.value.includes("fe_device"), // 白蛾/飞蛾
  wt: availableDeviceTypes.value.includes("wt_device"), // 气象
  yb: availableDeviceTypes.value.includes("yb_device"), // 测报灯（源霸）
}));

// 是否有任何测报设备（控制"测报设备管理"父菜单显示）
const hasAnySurveyDevice = computed(() => {
  return (
    hasDeviceType.value.tn ||
    hasDeviceType.value.fe ||
    hasDeviceType.value.wt ||
    hasDeviceType.value.yb
  );
});

// 加载设备类型
const loadDeviceTypes = async () => {
  try {
    const res = await generalDeviceAPI.getAvailableDeviceTypes();
    if (res.code === 0 && res.data) {
      availableDeviceTypes.value = res.data.types || [];
      console.log(
        "【导航栏】当前用户可查看的设备类型:",
        availableDeviceTypes.value
      );
    }
  } catch (error) {
    console.error("加载设备类型失败:", error);
    // 失败时默认显示所有，避免页面空白
    availableDeviceTypes.value = [
      "tn_device",
      "fe_device",
      "wt_device",
      "yb_device",
    ];
  }
};

// 组件挂载时获取设备类型
onMounted(() => {
  loadDeviceTypes();
});
</script>

<template>
  <el-aside style="overflow: hidden">
    <el-scrollbar>
      <el-menu
        router
        unique-opened
        :collapse-transition="true"
        :collapse="isCollapse"
      >
        <!-- Logo -->
        <a href="" class="logo">
          <img src="@/assets/logo.png" alt="" />
          <div v-show="!isCollapse">
            <span style="font-size: 18px; color: aliceblue">
              <strong>智慧林业测报平台</strong>
            </span>
          </div>
        </a>

        <!-- 首页 -->
        <el-menu-item :index="'/home'">
          <el-icon><HomeFilled /></el-icon>
          <span><strong>首页</strong></span>
        </el-menu-item>

        <!-- 用户管理 - 保持原有逻辑 -->
        <el-sub-menu index="1">
          <template #title>
            <el-icon><Operation /></el-icon>
            <span><strong>用户管理</strong></span>
          </template>
          <el-menu-item :index="'/home/setuser'">
            <el-icon><LocationInformation /></el-icon>
            <span><strong>设置用户</strong></span>
          </el-menu-item>
          <el-menu-item :index="'/home/setdevice'">
            <el-icon><LocationInformation /></el-icon>
            <span><strong>设置用户设备</strong></span>
          </el-menu-item>
          <el-menu-item :index="'/home/setfor'">
            <el-icon><LocationInformation /></el-icon>
            <span><strong>设置测报灯设备</strong></span>
          </el-menu-item>
          <el-menu-item :index="'/home/setlocal'">
            <el-icon><LocationInformation /></el-icon>
            <span><strong>设置地图节点</strong></span>
          </el-menu-item>
          <el-menu-item :index="'/home/photo'">
            <el-icon><LocationInformation /></el-icon>
            <span><strong>重新标注照片</strong></span>
          </el-menu-item>
                    <!-- 删除设备 -->
                    <el-menu-item v-if="hasDeviceType.yb" :index="'/home/deleteall'">
            <el-icon><LocationInformation /></el-icon>
            <span><strong>删除</strong></span>
          </el-menu-item>
        </el-sub-menu>

        <!-- 系统管理 -->
        <el-sub-menu index="2">
          <template #title>
            <el-icon><Operation /></el-icon>
            <span><strong>系统管理</strong></span>
          </template>
          <el-menu-item :index="'/home/note'">
            <el-icon><LocationInformation /></el-icon>
            <span><strong>公告通知</strong></span>
          </el-menu-item>
        </el-sub-menu>

        <!-- ==================== 测报设备管理（动态显示） ==================== -->
        <el-sub-menu index="3" v-if="hasAnySurveyDevice">
          <template #title>
            <el-icon><Operation /></el-icon>
            <span><strong>测报设备管理</strong></span>
          </template>

          <!-- 白蛾设备 -->
          <el-menu-item v-if="hasDeviceType.fe" :index="'/home/Fe'">
            <el-icon><LocationInformation /></el-icon>
            <span><strong>白蛾设备管理</strong></span>
          </el-menu-item>

          <!-- 天牛设备 -->
          <el-menu-item v-if="hasDeviceType.tn" :index="'/home/weather'">
            <el-icon><LocationInformation /></el-icon>
            <span><strong>天牛设备管理</strong></span>
          </el-menu-item>

          <!-- 气象设备 -->
          <el-menu-item v-if="hasDeviceType.wt" :index="'/home/Wt'">
            <el-icon><LocationInformation /></el-icon>
            <span><strong>气象设备管理</strong></span>
          </el-menu-item>

          <!-- 测报灯设备 -->
          <el-menu-item v-if="hasDeviceType.yb" :index="'/home/forecast'">
            <el-icon><LocationInformation /></el-icon>
            <span><strong>测报灯设备管理</strong></span>
          </el-menu-item>


        </el-sub-menu>

        <!-- ==================== 数据分析（也根据设备类型动态显示） ==================== -->
        <el-sub-menu index="4">
          <template #title>
            <el-icon><Operation /></el-icon>
            <span><strong>数据查看和数据分析</strong></span>
          </template>
          <el-menu-item v-if="hasDeviceType.fe" :index="'/home/compare'">
            <el-icon><LocationInformation /></el-icon>
            <span><strong>诱捕器数据分析</strong></span>
          </el-menu-item>
        </el-sub-menu>

        <!-- 昆虫科普 -->
        <el-menu-item :index="'/home/insect'">
          <el-icon><Management /></el-icon>
          <span><strong>昆虫识别图鉴</strong></span>
        </el-menu-item>


      </el-menu>
    </el-scrollbar>
  </el-aside>
</template>

<style lang="scss" scoped>
.el-aside {
  background-color: #3a526c;
  height: 100vh;
  width: auto;
}

.el-menu {
  --el-menu-bg-color: #3a526c;
  --el-menu-text-color: #a3a6ad;
  --el-menu-active-color: white;
  border-right: none;
  width: 200px;

  &.el-menu--collapse {
    width: 60px;
  }
}

.logo {
  background-color: #367fa9;
  display: flex;
  justify-content: center;
  align-items: center;
  height: 50px;
  text-decoration: none;
  color: black;
  overflow: hidden;
  position: relative;

  img {
    left: 15px;
    width: 32px;
    height: 32px;
    border-radius: 2px;
    position: absolute;
  }

  span {
    top: 15px;
    left: 49px;
    white-space: nowrap;
    position: absolute;
  }
}
</style>
