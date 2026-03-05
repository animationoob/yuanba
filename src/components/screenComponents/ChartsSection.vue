<template>
    <div class="charts-section">
      <div class="charts-grid">
        <!-- 温湿度趋势 -->
        <div class="chart-box glass">
          <div class="chart-header">
            <div class="header-left">
              <span>温湿度监测</span>
              <el-select 
                :model-value="selectedWtDevice"
                @update:model-value="$emit('update:selectedWtDevice', $event)"
                placeholder="选择气象设备"
                size="small"
                style="width: 140px; margin-left: 12px;"
              >
                <el-option 
                  v-for="dev in wtDevices" 
                  :key="dev.id" 
                  :label="dev.name" 
                  :value="dev.id" 
                />
              </el-select>
            </div>
            <el-radio-group :model-value="timeRange" @update:model-value="$emit('update:timeRange', $event)" size="small">
              <el-radio-button label="24h">24小时</el-radio-button>
              <el-radio-button label="7d">7天</el-radio-button>
              <el-radio-button label="30d">30天</el-radio-button>
            </el-radio-group>
          </div>
          <div ref="tempChartRef" class="chart-content"></div>
        </div>
  
        <!-- 虫情统计 -->
        <div class="chart-box glass">
          <div class="chart-header">
            <div class="header-left">
              <span>虫情趋势</span>
              <el-select 
                :model-value="selectedPestDevice"
                @update:model-value="$emit('update:selectedPestDevice', $event)"
                placeholder="选择监测设备"
                size="small"
                style="width: 140px; margin-left: 12px;"
              >
                <el-option 
                  v-for="dev in pestDevices" 
                  :key="dev.id" 
                  :label="dev.name" 
                  :value="dev.id" 
                />
              </el-select>
            </div>
            <el-tag type="warning" effect="dark" size="small">实时</el-tag>
          </div>
          <div ref="pestChartRef" class="chart-content"></div>
        </div>
      </div>
    </div>
  </template>
  
  <script setup lang="ts">
  import { ref, onMounted, onUnmounted, watch, nextTick } from 'vue';
  import * as echarts from 'echarts';
  
  const props = defineProps<{
    timeRange: string;
    wtDevices: any[];
    pestDevices: any[];
    selectedWtDevice: string;
    selectedPestDevice: string;
  }>();
  
  const emit = defineEmits(['update:timeRange', 'update:selectedWtDevice', 'update:selectedPestDevice']);
  
  const tempChartRef = ref<HTMLDivElement>();
  const pestChartRef = ref<HTMLDivElement>();
  
  let tempChart: echarts.ECharts | null = null;
  let pestChart: echarts.ECharts | null = null;
  
  const chartsInitialized = ref(false);
  
  const initCharts = () => {
    if (!tempChartRef.value || !pestChartRef.value) return;
  
    disposeCharts();
  
    try {
      // 1. 温湿度折线图
      tempChart = echarts.init(tempChartRef.value);
      tempChart.setOption({
        backgroundColor: 'transparent',
        grid: { top: 40, right: 20, bottom: 20, left: 50, containLabel: true },
        tooltip: { trigger: 'axis' },
        legend: { 
          data: ['温度', '湿度'],
          textStyle: { color: '#8896b3' },
          top: 5
        },
        xAxis: {
          type: 'category',
          data: [],
          axisLine: { lineStyle: { color: 'rgba(255,255,255,0.2)' } },
          axisLabel: { color: '#8896b3' }
        },
        yAxis: {
          type: 'value',
          splitLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } },
          axisLabel: { color: '#8896b3' }
        },
        series: [
          {
            name: '温度',
            type: 'line',
            smooth: true,
            data: [],
            lineStyle: { color: '#00f2ff', width: 2 },
            areaStyle: {
              color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: 'rgba(0,242,255,0.3)' },
                { offset: 1, color: 'rgba(0,242,255,0)' }
              ])
            }
          },
          {
            name: '湿度',
            type: 'line',
            smooth: true,
            data: [],
            lineStyle: { color: '#00c6ff', width: 2 },
            areaStyle: {
              color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: 'rgba(0,198,255,0.3)' },
                { offset: 1, color: 'rgba(0,198,255,0)' }
              ])
            }
          }
        ]
      });
  
      // 2. 虫情柱状图
      pestChart = echarts.init(pestChartRef.value);
      pestChart.setOption({
        backgroundColor: 'transparent',
        grid: { top: 30, right: 20, bottom: 20, left: 50, containLabel: true },
        tooltip: { trigger: 'axis' },
        xAxis: {
          type: 'category',
          data: [],
          axisLine: { lineStyle: { color: 'rgba(255,255,255,0.2)' } },
          axisLabel: { color: '#8896b3' }
        },
        yAxis: {
          type: 'value',
          splitLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } },
          axisLabel: { color: '#8896b3' }
        },
        series: [{
          type: 'bar',
          data: [],
          itemStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: '#f56c6c' },
              { offset: 1, color: '#ff9f7f' }
            ]),
            borderRadius: [4, 4, 0, 0]
          }
        }]
      });
  
      chartsInitialized.value = true;
    } catch (error) {
      console.error('图表初始化失败:', error);
    }
  };
  
  const disposeCharts = () => {
    tempChart?.dispose();
    pestChart?.dispose();
    tempChart = null;
    pestChart = null;
    chartsInitialized.value = false;
  };
  
  const resizeCharts = () => {
    if (!chartsInitialized.value) return;
    tempChart?.resize();
    pestChart?.resize();
  };
  
  // 暴露给父组件的数据更新方法
  const updateChartData = (type: 'temp' | 'pest', data: any) => {
    if (!chartsInitialized.value) {
      console.warn('图表尚未初始化，无法更新数据');
      return;
    }
  
    try {
      if (type === 'temp' && tempChart) {
        tempChart.setOption({
          xAxis: { data: data.categories || [] },
          series: [
            { data: data.temp || [] }, 
            { data: data.humidity || [] }
          ]
        });
      } else if (type === 'pest' && pestChart) {
        pestChart.setOption({
          xAxis: { data: data.categories || [] },
          series: [{ data: data.values || [] }]
        });
      }
    } catch (error) {
      console.error('图表数据更新失败:', error);
    }
  };
  
  let resizeObserver: ResizeObserver | null = null;
  
  onMounted(() => {
    nextTick(() => {
      setTimeout(() => {
        initCharts();
      }, 100);
    });
  
    if (window.ResizeObserver) {
      resizeObserver = new ResizeObserver(() => {
        resizeCharts();
      });
      if (tempChartRef.value) resizeObserver.observe(tempChartRef.value);
      if (pestChartRef.value) resizeObserver.observe(pestChartRef.value);
    }
  });
  
  onUnmounted(() => {
    resizeObserver?.disconnect();
    disposeCharts();
  });
  
  watch(() => props.timeRange, (newVal) => {
    emit('update:timeRange', newVal);
  });
  
  defineExpose({
    initCharts,
    resizeCharts,
    updateChartData
  });
  </script>
  
  <style scoped lang="scss">
  .charts-section {
    flex: 1;
    min-height: 0;
    
    .charts-grid {
      display: grid;
      grid-template-columns: 1fr;  // 改为单列，上下排列
      grid-template-rows: repeat(2, 1fr);  // 两行等高
      gap: 16px;
      height: 100%;
      
      .chart-box {
        background: rgba(17, 34, 64, 0.7);
        border: 1px solid rgba(0, 242, 255, 0.2);
        border-radius: 12px;
        padding: 16px;
        display: flex;
        flex-direction: column;
  
        .chart-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 12px;
          
          .header-left {
            display: flex;
            align-items: center;
            
            span {
              font-size: 14px;
              font-weight: 600;
              color: #e6f1ff;
            }
          }
        }
  
        .chart-content {
          flex: 1;
          min-height: 0;
        }
      }
    }
  }
  
  .glass {
    background: rgba(17, 34, 64, 0.7);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(255, 255, 255, 0.1);
  }
  
  :deep(.el-radio-button__inner) {
    background: rgba(0,0,0,0.3);
    border-color: rgba(0,242,255,0.3);
    color: #8896b3;
    
    &:hover {
      color: #00f2ff;
    }
  }
  
  :deep(.el-radio-button__original-radio:checked + .el-radio-button__inner) {
    background: rgba(0,242,255,0.2);
    border-color: #00f2ff;
    color: #00f2ff;
    box-shadow: 0 0 10px rgba(0,242,255,0.3);
  }
  
  :deep(.el-select) {
    .el-input__wrapper {
      background: rgba(0,0,0,0.3);
      box-shadow: 0 0 0 1px rgba(0,242,255,0.3) inset;
    }
    .el-select__placeholder {
      color: #8896b3;
    }
  }
  </style>