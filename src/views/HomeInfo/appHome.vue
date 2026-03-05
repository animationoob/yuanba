<template>
  <div class="common-layout">
    <el-container>
      <el-container>
        <!-- 左侧：地图树 -->
        <el-aside class="left-aside">
          <div class="aside-header">
            <h3>设备地图</h3>
            <el-button link @click="loadMapTree" :loading="treeLoading">
              <el-icon><Refresh /></el-icon>
            </el-button>
          </div>
          <div class="tree-container">
            <el-tree
              v-if="mapTreeData.length > 0"
              :data="mapTreeData"
              :props="treeProps"
              node-key="id"
              :expand-on-click-node="true"
              @node-click="handleNodeClick"
              class="map-tree"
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
              :description="treeLoading ? '加载中...' : '暂无地图节点数据'"
            />
          </div>
        </el-aside>

        <!-- 中间：地图 + 折线图 -->
        <el-main class="main-content">
          <div class="map-container">
            <toMap></toMap>
          </div>

          <div class="chart-container">
            <div class="chart-header">
              <h3>设备数据趋势</h3>
            </div>
            <div ref="chartRef" class="chart"></div>
          </div>
        </el-main>

        <!-- 右侧：上下分栏 -->
        <el-aside class="right-aside">
          <!-- 上半部分：天气 -->
          <div class="top-section">
            <div class="section-header">
              <h3>天气预报</h3>
              <span class="subtitle">未来四天温度趋势</span>
            </div>
            <div class="weather-chart-wrapper">
              <wenList></wenList>
            </div>
          </div>

          <!-- 下半部分：公告 -->
          <div class="bottom-section">
            <notice-board></notice-board>
          </div>
        </el-aside>
      </el-container>
    </el-container>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from "vue";
import * as echarts from "echarts";
import toMap from "@/components/HomeComponents/toMap.vue";
import wenList from "@/components/HomeComponents/wenList.vue";
import NoticeBoard from "@/components/HomeComponents/NoticeBoard.vue";
import { useLocalCity } from "@/stores/localCityStore";
import { generalDeviceAPI } from "@/api/generalDevice";
import {
  OfficeBuilding,
  Location,
  Refresh,
} from "@element-plus/icons-vue";

const store = useLocalCity();
const city = ref("获取中...");

const mapTreeData = ref<any[]>([]);
const treeLoading = ref(false);
const treeProps = {
  children: "children",
  label: "name",
};

const chartRef = ref<HTMLDivElement>();

const convertNestedToArray = (obj: any): any[] => {
  if (!obj || typeof obj !== "object") return [];
  return Object.entries(obj).map(([name, node]: [string, any]) => ({
    id: node.ID || node.id,
    name: name,
    level: 0,
    path: name,
    device: node.device || {},
    children: node.children ? convertNestedToArray(node.children) : [],
  }));
};

const loadMapTree = async () => {
  treeLoading.value = true;
  try {
    const response = await generalDeviceAPI.getMapTree();
    const rawData = response.code === 0 ? response.data : response;
    mapTreeData.value = Array.isArray(rawData)
      ? rawData
      : convertNestedToArray(rawData);
  } catch (error: any) {
    console.error("加载地图树异常:", error);
  } finally {
    treeLoading.value = false;
  }
};

const handleNodeClick = (data: any) => {
  console.log("点击地图节点:", data);
};

const initChart = () => {
  if (!chartRef.value) return;
  const chart = echarts.init(chartRef.value);
  const option = {
    title: {
      text: "设备监测数据",
      left: "center",
      textStyle: { fontSize: 14, color: '#303133' },
    },
    tooltip: { trigger: "axis", axisPointer: { type: "cross" } },
    legend: { data: ["温度", "湿度"], bottom: 0, textStyle: { color: '#606266' } },
    grid: { left: "3%", right: "4%", bottom: "15%", top: "15%", containLabel: true },
    xAxis: {
      type: "category",
      data: ["00:00", "04:00", "08:00", "12:00", "16:00", "20:00", "24:00"],
      axisLine: { lineStyle: { color: '#dcdfe6' } },
      axisLabel: { color: '#606266' }
    },
    yAxis: { 
      type: "value",
      axisLine: { show: false },
      axisTick: { show: false },
      splitLine: { lineStyle: { color: '#ebeef5' } },
      axisLabel: { color: '#606266' }
    },
    series: [
      {
        name: "温度",
        type: "line",
        smooth: true,
        data: [20, 22, 25, 28, 30, 26, 22],
        itemStyle: { color: "#409eff" },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(64, 158, 255, 0.3)' },
            { offset: 1, color: 'rgba(64, 158, 255, 0.05)' }
          ])
        }
      },
      {
        name: "湿度",
        type: "line",
        smooth: true,
        data: [60, 65, 70, 75, 72, 68, 65],
        itemStyle: { color: "#67c23a" },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(103, 194, 58, 0.3)' },
            { offset: 1, color: 'rgba(103, 194, 58, 0.05)' }
          ])
        }
      },
    ],
  };
  chart.setOption(option);
  window.addEventListener("resize", () => chart.resize());
};

onMounted(async () => {
  await store.getLocalCityData();
  city.value = store.cityData.data?.city || "未知城市";
  await loadMapTree();
  initChart();
});
</script>

<style scoped lang="scss">
.common-layout {
  height: 100vh;
  background: #f5f7fa;

  .left-aside {
    width: 260px;
    height: calc(100vh - 50px);
    background-color: #fff;
    border-right: 1px solid #e4e7ed;
    display: flex;
    flex-direction: column;
    padding: 16px;
    box-shadow: 2px 0 8px rgba(0, 0, 0, 0.04);

    .aside-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 16px;
      padding-bottom: 12px;
      border-bottom: 1px solid #e4e7ed;

      h3 {
        margin: 0;
        font-size: 16px;
        font-weight: 600;
        color: #303133;
      }
    }

    .tree-container {
      flex: 1;
      overflow-y: auto;

      .map-tree {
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
            margin-left: 6px;
            font-size: 11px;
          }
        }

        :deep(.el-tree-node__content) {
          height: 36px;
          border-radius: 6px;
          transition: all 0.3s;

          &:hover {
            background-color: #f5f7fa;
          }
        }

        :deep(.el-tree-node.is-current > .el-tree-node__content) {
          background-color: #ecf5ff;
          color: #409eff;
        }
      }
    }
  }

  .main-content {
    padding: 0;
    display: flex;
    flex-direction: column;
    background: #f5f7fa;
    gap: 16px;

    .map-container {
      flex: 1.2;
      min-height: 0;
      background: #fff;
      border-radius: 0 0 12px 12px;
      margin: 0 16px;
      box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
      position: relative;
      overflow: hidden;
    }

    .chart-container {
      flex: 0.8;
      background: #fff;
      margin: 0 16px 16px;
      border-radius: 12px;
      box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
      padding: 16px;
      display: flex;
      flex-direction: column;

      .chart-header {
        margin-bottom: 12px;
        display: flex;
        align-items: center;
        justify-content: space-between;

        h3 {
          margin: 0;
          font-size: 15px;
          font-weight: 600;
          color: #303133;
        }
      }

      .chart {
        flex: 1;
        width: 100%;
      }
    }
  }

  // 右侧上下分栏布局 - 关键修改
  .right-aside {
    width: 340px;
    height: calc(100vh - 50px);
    background-color: #fff;
    border-left: 1px solid #e4e7ed;
    display: flex;
    flex-direction: column;
    padding: 16px;
    box-shadow: -2px 0 8px rgba(0, 0, 0, 0.04);
    gap: 16px; // 上下区块间距

    // 上半部分：天气 - 固定55%高度
    .top-section {
      height: 55%;
      display: flex;
      flex-direction: column;
      min-height: 0;

      .section-header {
        display: flex;
        flex-direction: column;
        gap: 4px;
        margin-bottom: 12px;
        padding-bottom: 12px;
        border-bottom: 1px solid #ebeef5;
        flex-shrink: 0;

        h3 {
          margin: 0;
          font-size: 16px;
          font-weight: 600;
          color: #303133;
        }

        .subtitle {
          font-size: 12px;
          color: #909399;
        }
      }

      .weather-chart-wrapper {
        flex: 1;
        min-height: 0;
        background: #fafbfc;
        border-radius: 8px;
        overflow: hidden;
      }
    }

    // 下半部分：公告 - 占据剩余45%
    .bottom-section {
      flex: 1;
      min-height: 0;
      display: flex;
      flex-direction: column;
    }
  }
}

::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}

::-webkit-scrollbar-track {
  background: transparent;
}

::-webkit-scrollbar-thumb {
  background: #c0c4cc;
  border-radius: 3px;
}

::-webkit-scrollbar-thumb:hover {
  background: #909399;
}
</style>