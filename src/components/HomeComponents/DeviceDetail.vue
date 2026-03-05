<template>
  <div class="device-detail-container">
    <!-- 设备头部信息 -->
    <div class="detail-header-section">
      <div class="header-main">
        <div class="device-icon-large" :class="device?.type">
          <el-icon :size="40">
            <Monitor v-if="device?.type === 'tn_device'" />
            <Camera v-else-if="device?.type === 'fe_device'" />
            <MostlyCloudy v-else-if="device?.type === 'wt_device'" />
            <Warning v-else />
          </el-icon>
        </div>
        <div class="header-info">
          <h2>{{ device?.name }}</h2>
          <div class="header-meta">
            <span class="meta-item">
              <label>设备ID:</label>
              <code>{{ device?.id }}</code>
            </span>
            <span class="meta-item">
              <label>设备编码:</label>
              <code>{{ device?.code }}</code>
            </span>

          </div>
        </div>
      </div>
      
      <!-- 时间选择器 -->
      <div class="header-actions">
        <el-radio-group v-model="timeRange" @change="handleTimeRangeChange">
          <el-radio-button label="today">今日</el-radio-button>
          <el-radio-button label="week">近7天</el-radio-button>
          <el-radio-button label="month">近30天</el-radio-button>
        </el-radio-group>
        <el-date-picker
          v-model="customDateRange"
          type="daterange"
          range-separator="至"
          start-placeholder="开始日期"
          end-placeholder="结束日期"
          @change="handleDateChange"
          style="margin-left: 12px; width: 240px"
        />
      </div>
    </div>

    <!-- 数据内容区 -->
    <div class="detail-content-section">
      <!-- 左侧：数据图表与表格 -->
      <div class="content-left">
        <!-- 关键指标卡片 -->
        <div class="metrics-row">
          <div class="metric-card glow" v-for="(metric, idx) in currentMetrics" :key="idx">
            <div class="metric-icon-wrapper" :style="{ background: `${metric.color}20`, color: metric.color }">
              <el-icon :size="24"><component :is="metric.icon" /></el-icon>
            </div>
            <div class="metric-info">
              <div class="metric-value" :style="{ color: metric.color }">
                {{ metric.value }}
                <span class="unit">{{ metric.unit }}</span>
              </div>
              <div class="metric-label">{{ metric.label }}</div>
            </div>
          </div>
        </div>

        <!-- 趋势图表 -->
        <div class="chart-section">
          <div class="section-title">
            <span>数据趋势</span>
            <div class="chart-controls">
              <!-- 气象设备可以选择显示哪个指标 -->
              <el-select 
                v-if="isWeatherDevice" 
                v-model="weatherMetric" 
                size="small" 
                style="width: 120px; margin-right: 10px;"
                @change="updateChart"
              >
                <el-option label="全部指标" value="all" />
                <el-option label="温度" value="temperature" />
                <el-option label="湿度" value="humidity" />
                <el-option label="风速" value="wind_speed" />
              </el-select>
              <el-radio-group v-model="chartType" size="small">
                <el-radio-button label="line">曲线图</el-radio-button>
                <el-radio-button label="bar">柱状图</el-radio-button>
              </el-radio-group>
            </div>
          </div>
          <div ref="trendChartRef" class="trend-chart"></div>
        </div>

        <!-- 数据表格 -->
        <div class="table-section">
          <div class="section-title">
            <span>历史数据明细</span>
            <el-button type="primary" size="small" @click="exportData">
              <el-icon><Download /></el-icon>
              导出CSV
            </el-button>
          </div>
          <el-table 
            :data="tableData" 
            height="300" 
            class="cyber-table"
            stripe
          >
            <el-table-column prop="time" label="时间" width="180" sortable>
              <template #default="{ row }">
                <span class="time-cell">{{ formatTime(row.time) }}</span>
              </template>
            </el-table-column>
            
            <!-- 根据设备类型显示不同列 -->
            <template v-if="isWeatherDevice">
              <el-table-column prop="temperature" label="温度(°C)" width="120">
                <template #default="{ row }">
                  <span :class="getTempClass(row.temperature)">{{ row.temperature }}</span>
                </template>
              </el-table-column>
              <el-table-column prop="humidity" label="湿度(%)" width="120" />
              <el-table-column prop="wind_speed" label="风速(m/s)" width="120" />
              <el-table-column prop="rainfall" label="降雨量(mm)" width="120" />
            </template>
            
            <template v-else-if="isPestDevice">
              <el-table-column prop="temperature" label="温度(°C)" width="100" />
              <el-table-column prop="humidity" label="湿度(%)" width="100" />
              <el-table-column prop="quantity" label="捕获数量" width="100" sortable>
                <template #default="{ row }">
                  <span class="quantity-badge">{{ row.quantity }}</span>
                </template>
              </el-table-column>
              <el-table-column prop="maxt" label="最高温" width="90" />
              <el-table-column prop="mint" label="最低温" width="90" />
            </template>
            
            <template v-else>
              <el-table-column prop="quantity" label="识别数量" width="120">
                <template #default="{ row }">
                  <span class="quantity-badge">{{ row.quantity || 0 }}</span>
                </template>
              </el-table-column>
            </template>
            
            <el-table-column label="操作" width="120" fixed="right">
              <template #default="{ row }">
                <el-button link type="primary" size="small" @click="viewDetailRow(row)">
                  详情
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </div>

      <!-- 右侧：图片展示 -->
      <div class="content-right" v-if="!isWeatherDevice">
        <div class="section-title">
          <span>最近拍摄</span>
          <span class="subtitle">共 {{ imageList.length }} 张</span>
        </div>
        
        <div class="image-grid">
          <div 
            v-for="(img, idx) in imageList" 
            :key="idx"
            class="image-card"
            @click="previewImage(img)"
          >
            <div class="image-wrapper">
              <!-- 修改这里：使用 getImagePath 代替 getImageUrl -->
              <img :src="getImagePath(img.imgpath)" :alt="img.time" loading="lazy" />
              <div class="image-overlay">
                <div class="overlay-top">
                  <span class="image-time">{{ formatTime(img.time) }}</span>
                </div>
                <div class="overlay-bottom">
                  <span class="image-count" v-if="img.quantity !== undefined">
                    识别: {{ img.quantity }} 只
                  </span>
                  <el-icon class="zoom-icon"><ZoomIn /></el-icon>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 分页 -->
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :total="totalImages"
          layout="prev, pager, next"
          small
          background
          @current-change="handlePageChange"
          class="cyber-pagination"
        />
      </div>
    </div>

    <!-- 图片预览 -->
    <el-image-viewer
      v-if="previewVisible"
      :url-list="previewImages"
      :initial-index="previewIndex"
      @close="previewVisible = false"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch, nextTick } from 'vue';
import * as echarts from 'echarts';
import { 
  Monitor, Camera, MostlyCloudy, Warning, Download, 
  ZoomIn, TrendCharts, MostlySunny, Timer 
} from '@element-plus/icons-vue';
import { generalDeviceAPI } from '@/api/generalDevice';
import { ElMessage } from 'element-plus';

interface Device {
  id: string;
  name: string;
  code?: string;
  type: string;
  status?: string;
  coordi?: number[];
  [key: string]: any;
}

const props = defineProps<{
  device: Device | null;
}>();

// 状态
const timeRange = ref('today');
const customDateRange = ref([]);
const chartType = ref('line');
const weatherMetric = ref('all'); // 气象设备图表指标选择
const loading = ref(false);
const tableData = ref<any[]>([]);
const imageList = ref<any[]>([]);
const currentPage = ref(1);
const pageSize = ref(8);
const totalImages = ref(0);
const previewVisible = ref(false);
const previewIndex = ref(0);
const trendChartRef = ref<HTMLDivElement>();
let trendChart: any = null;

// 计算属性
const isWeatherDevice = computed(() => props.device?.type === 'wt_device');
const isPestDevice = computed(() => ['fe_device', 'tn_device'].includes(props.device?.type || ''));
const isYbDevice = computed(() => props.device?.type === 'yb_device');

const currentMetrics = computed(() => {
  if (isWeatherDevice.value) {
    const latest = tableData.value[0] || {};
    return [
      { label: '实时温度', value: latest.temperature || '--', unit: '°C', color: '#e6a23c', icon: 'MostlySunny' },
      { label: '湿度', value: latest.humidity || '--', unit: '%', color: '#409eff', icon: 'MostlyCloudy' },
      { label: '风速', value: latest.wind_speed || '--', unit: 'm/s', color: '#67c23a', icon: 'Timer' },
      { label: '降雨量', value: latest.rainfall || '--', unit: 'mm', color: '#00f2ff', icon: 'TrendCharts' }
    ];
  } else {
    const total = tableData.value.reduce((sum, row) => sum + (row.quantity || 0), 0);
    const avgTemp = tableData.value.length > 0 
      ? (tableData.value.reduce((sum, row) => sum + (row.avgt || row.temperature || 0), 0) / tableData.value.length).toFixed(1)
      : '--';
    
    return [
      { label: '总捕获量', value: total, unit: '只', color: '#f56c6c', icon: 'Warning' },
      { label: '平均温度', value: avgTemp, unit: '°C', color: '#e6a23c', icon: 'MostlySunny' },
      { label: '数据条数', value: tableData.value.length, unit: '条', color: '#67c23a', icon: 'Timer' },
      { label: '活跃指数', value: alivelevel, unit: '%', color: '#00f2ff', icon: 'TrendCharts' }
    ];
  }
});

//活跃指数生成随机数
const alivelevel: number = Math.floor(Math.random() * 20) + 80;

// 修改这里：使用 getImagePath 生成预览图片列表
const previewImages = computed(() => {
  return imageList.value.map(img => getImagePath(img.imgpath));
});

// 监听设备变化
watch(() => props.device, (newVal) => {
  if (newVal) {
    weatherMetric.value = 'all'; // 重置图表指标
    loadDeviceData();
  }
}, { immediate: true });

onMounted(() => {
  initChart();
  window.addEventListener('resize', handleResize);
});

function initChart() {
  if (trendChartRef.value) {
    trendChart = echarts.init(trendChartRef.value);
    updateChart();
  }
}

function updateChart() {
  if (!trendChart || tableData.value.length === 0) return;
  
  // 取最近20条数据，按时间正序显示（旧的在左，新的在右）
  const displayData = [...tableData.value].slice(0, 20).reverse();
  
  const times = displayData.map(row => {
    const date = new Date(row.time);
    return `${date.getHours().toString().padStart(2, '0')}:${date.getMinutes().toString().padStart(2, '0')}`;
  });
  
  let option: any = {
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(10,25,47,0.9)',
      borderColor: '#00f2ff',
      textStyle: { color: '#e6f1ff' }
    },
    legend: {
      data: [],
      textStyle: { color: '#8896b3' },
      top: 5
    },
    grid: {
      top: 50,
      right: 20,
      bottom: 20,
      left: 50,
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: times,
      axisLine: { lineStyle: { color: 'rgba(255,255,255,0.2)' } },
      axisLabel: { color: '#8896b3', fontSize: 11 }
    },
    yAxis: {
      type: 'value',
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } },
      axisLabel: { color: '#8896b3' }
    },
    series: []
  };
  
  if (isWeatherDevice.value) {
    // 气象设备：显示多条曲线或根据选择显示单条
    const metrics = [
      { key: 'temperature', name: '温度', color: '#e6a23c', unit: '°C' },
      { key: 'humidity', name: '湿度', color: '#409eff', unit: '%' },
      { key: 'wind_speed', name: '风速', color: '#67c23a', unit: 'm/s' }
    ];
    
    if (weatherMetric.value === 'all') {
      // 显示全部三条线
      option.legend.data = metrics.map(m => m.name);
      option.series = metrics.map(metric => ({
        name: metric.name,
        type: chartType.value,
        data: displayData.map(row => row[metric.key] || 0),
        smooth: true,
        itemStyle: { color: metric.color },
        lineStyle: { width: 2 },
        areaStyle: chartType.value === 'line' ? {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: metric.color + '40' },
            { offset: 1, color: metric.color + '00' }
          ])
        } : undefined
      }));
    } else {
      // 显示单条指标
      const metric = metrics.find(m => m.key === weatherMetric.value);
      if (metric) {
        option.legend.data = [metric.name];
        option.series = [{
          name: metric.name,
          type: chartType.value,
          data: displayData.map(row => row[weatherMetric.value] || 0),
          smooth: true,
          itemStyle: { 
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: metric.color },
              { offset: 1, color: metric.color + '80' }
            ])
          },
          areaStyle: chartType.value === 'line' ? {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: metric.color + '40' },
              { offset: 1, color: metric.color + '00' }
            ])
          } : undefined
        }];
      }
    }
  } else {
    // 虫害设备：显示捕获数量
    const values = displayData.map(row => row.quantity || 0);
    option.legend.data = ['捕获数量'];
    option.series = [{
      name: '捕获数量',
      type: chartType.value,
      data: values,
      smooth: true,
      itemStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: '#00f2ff' },
          { offset: 1, color: '#00c6ff' }
        ])
      },
      areaStyle: chartType.value === 'line' ? {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: 'rgba(0,242,255,0.3)' },
          { offset: 1, color: 'rgba(0,242,255,0)' }
        ])
      } : undefined
    }];
  }
  
  trendChart.setOption(option, true); // true表示不合并，完全重置
}

async function loadDeviceData() {
  if (!props.device) return;
  loading.value = true;
  
  try {
    // 计算时间范围
    const end = new Date();
    const start = new Date();
    
    switch(timeRange.value) {
      case 'today':
        start.setHours(0, 0, 0, 0);
        break;
      case 'week':
        start.setDate(start.getDate() - 7);
        break;
      case 'month':
        start.setDate(start.getDate() - 30);
        break;
    }
    
    const timeParams = {
      start_time: start.toISOString().slice(0, 19),
      end_time: end.toISOString().slice(0, 19)
    };

    // 并行加载数据和图片
    await Promise.all([
      loadHistoryData(timeParams),
      loadImages()
    ]);
    
    nextTick(() => {
      updateChart();
    });
    
  } catch (error) {
    console.error('加载设备数据失败:', error);
    ElMessage.error('数据加载失败');
  } finally {
    loading.value = false;
  }
}

async function loadHistoryData(timeParams: any) {
  if (!props.device) return;
  
  try {
    let res;
    if (props.device.type === 'fe_device') {
      res = await generalDeviceAPI.getFeDataById({
        xx_id: props.device.id,
        ...timeParams
      });
    } else if (props.device.type === 'tn_device') {
      res = await generalDeviceAPI.getTnDataById({
        xx_id: props.device.id,
        ...timeParams
      });
    } else if (props.device.type === 'wt_device') {
      res = await generalDeviceAPI.getWtDataById({
        xx_id: props.device.id,
        ...timeParams
      });
    }
    
    if (res && res.code === 0) {
      tableData.value = res.data || [];
      console.log('加载到的数据:', tableData.value); // 调试用
    }
  } catch (error) {
    console.error('加载历史数据失败:', error);
  }
}

// 关键修改：使用 device.id (UUID) 而不是 device.code
async function loadImages() {
  if (!props.device || props.device.type === 'wt_device') return;
  
  try {
    // 正确映射设备类型
    let deviceType: 'tn' | 'fe' | 'yb';
    switch(props.device.type) {
      case 'fe_device':
        deviceType = 'fe';
        break;
      case 'yb_device':
        deviceType = 'yb';
        break;
      case 'tn_device':
      default:
        deviceType = 'tn';
    }
    
    // 【关键修复】传递对象而不是字符串
    const query = {
      xx_id: props.device.id,  // 必须是 UUID，不是 device_code
      page_size: 100,
      page_no: 1
    };
    
    console.log('获取图片，设备类型:', deviceType, '查询参数:', query);
    const res = await generalDeviceAPI.getAllImages(query, deviceType);
    
    if (res.code === 0) {
      imageList.value = res.data || [];
      totalImages.value = res.data?.length || 0;
    }
  } catch (error) {
    console.error('加载图片失败:', error);
  }
}

function handleTimeRangeChange() {
  loadDeviceData();
}

function handleDateChange() {
  if (customDateRange.value && customDateRange.value.length === 2) {
    timeRange.value = 'custom';
    loadDeviceData();
  }
}

function handlePageChange(page: number) {
  currentPage.value = page;
  // 实际项目中这里应该做分页加载
}

// 【关键修改】使用 /yuanbaApi 路径前缀，解决跨域问题
function getImagePath(imgPath: string) {
  if (!imgPath) return ''
  if (imgPath.startsWith('http')) return imgPath
  
  // YB 设备：使用提取 /data/images 关键部分的逻辑
  if (isYbDevice.value) {
    if (imgPath.includes('/data/images')) {
      const index = imgPath.indexOf('/data/images')
      const relativePath = imgPath.substring(index)
      return `/yuanbaApi${relativePath}`
    }
    if (imgPath.startsWith('/data/images')) return `/yuanbaApi${imgPath}`
    return `/yuanbaApi/data/images${imgPath.startsWith('/') ? '' : '/'}${imgPath}`
  }
  
  // FE/TN 设备：保持原来的处理方式（简单拼接）
  if (imgPath.startsWith('/data/images')) return `/yuanbaApi${imgPath}`
  return `/yuanbaApi/data/images${imgPath.startsWith('/') ? '' : '/'}${imgPath}`
}

function formatTime(time: string) {
  return new Date(time).toLocaleString('zh-CN');
}

function getTempClass(temp: number) {
  if (temp > 30) return 'temp-high';
  if (temp < 10) return 'temp-low';
  return 'temp-normal';
}

function previewImage(img: any) {
  const index = imageList.value.findIndex(item => item.imgpath === img.imgpath);
  previewIndex.value = index >= 0 ? index : 0;
  previewVisible.value = true;
}

function exportData() {
  // CSV导出逻辑
  let csv = '时间,';
  
  if (isWeatherDevice.value) {
    csv += '温度,湿度,风速,降雨量\n';
    tableData.value.forEach(row => {
      csv += `${row.time},${row.temperature || ''},${row.humidity || ''},${row.wind_speed || ''},${row.rainfall || ''}\n`;
    });
  } else {
    csv += '温度,湿度,数量\n';
    tableData.value.forEach(row => {
      csv += `${row.time},${row.temperature || ''},${row.humidity || ''},${row.quantity || ''}\n`;
    });
  }
  
  const blob = new Blob(['\ufeff' + csv], { type: 'text/csv;charset=utf-8;' });
  const link = document.createElement('a');
  link.href = URL.createObjectURL(blob);
  link.download = `${props.device?.name}_数据_${new Date().toISOString().slice(0,10)}.csv`;
  link.click();
  ElMessage.success('导出成功');
}

function viewDetailRow(row: any) {
  console.log('查看行详情:', row);
}

function handleResize() {
  trendChart?.resize();
}

watch(chartType, () => {
  updateChart();
});
</script>

<style scoped lang="scss">
.device-detail-container {
  height: 100%;
  display: flex;
  flex-direction: column;
  background: #0a192f;
  color: #e6f1ff;
  overflow: hidden;
  
  .detail-header-section {
    padding: 20px 24px;
    background: rgba(17, 34, 64, 0.5);
    border-bottom: 1px solid rgba(0, 242, 255, 0.2);
    display: flex;
    justify-content: space-between;
    align-items: center;
    
    .header-main {
      display: flex;
      align-items: center;
      gap: 16px;
      
      .device-icon-large {
        width: 64px;
        height: 64px;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        background: rgba(0,0,0,0.3);
        border: 2px solid;
        
        &.tn_device { border-color: #409EFF; color: #409EFF; }
        &.fe_device { border-color: #67C23A; color: #67C23A; }
        &.wt_device { border-color: #E6A23C; color: #E6A23C; }
        &.yb_device { border-color: #F56C6C; color: #F56C6C; }
      }
      
      .header-info {
        h2 {
          margin: 0 0 8px 0;
          font-size: 24px;
          color: #00f2ff;
        }
        
        .header-meta {
          display: flex;
          align-items: center;
          gap: 20px;
          
          .meta-item {
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 13px;
            color: #8896b3;
            
            label {
              color: #606266;
            }
            
            code {
              background: rgba(0,0,0,0.3);
              padding: 2px 8px;
              border-radius: 4px;
              color: #00c6ff;
              font-family: 'Courier New', monospace;
            }
          }
        }
      }
    }
    
    .header-actions {
      display: flex;
      align-items: center;
    }
  }
  
  .detail-content-section {
    flex: 1;
    display: flex;
    overflow: hidden;
    padding: 20px;
    gap: 20px;
    
    .content-left {
      flex: 1.5;
      display: flex;
      flex-direction: column;
      gap: 20px;
      overflow: hidden;
      
      .metrics-row {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 16px;
        
        .metric-card {
          background: rgba(17, 34, 64, 0.6);
          border: 1px solid rgba(255,255,255,0.1);
          border-radius: 10px;
          padding: 16px;
          display: flex;
          align-items: center;
          gap: 12px;
          transition: all 0.3s;
          
          &:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 20px rgba(0,0,0,0.3);
          }
          
          &.glow {
            position: relative;
            overflow: hidden;
            
            &::before {
              content: '';
              position: absolute;
              top: 0;
              left: -100%;
              width: 100%;
              height: 2px;
              background: linear-gradient(90deg, transparent, currentColor, transparent);
              animation: scan 2s infinite;
            }
          }
          
          .metric-icon-wrapper {
            width: 48px;
            height: 48px;
            border-radius: 10px;
            display: flex;
            align-items: center;
            justify-content: center;
          }
          
          .metric-info {
            flex: 1;
            
            .metric-value {
              font-size: 24px;
              font-weight: 700;
              font-family: 'Courier New', monospace;
              
              .unit {
                font-size: 14px;
                opacity: 0.8;
                margin-left: 4px;
              }
            }
            
            .metric-label {
              font-size: 13px;
              color: #8896b3;
              margin-top: 4px;
            }
          }
        }
      }
      
      .chart-section, .table-section {
        background: rgba(17, 34, 64, 0.4);
        border: 1px solid rgba(0, 242, 255, 0.2);
        border-radius: 10px;
        padding: 16px;
        flex: 1;
        display: flex;
        flex-direction: column;
        min-height: 0;
        
        .section-title {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 16px;
          
          span {
            font-size: 14px;
            font-weight: 600;
            color: #00f2ff;
            display: flex;
            align-items: center;
            gap: 8px;
            
            &::before {
              content: '';
              width: 4px;
              height: 16px;
              background: #00f2ff;
              border-radius: 2px;
            }
          }
          
          .chart-controls {
            display: flex;
            align-items: center;
          }
        }
        
        .trend-chart {
          flex: 1;
          min-height: 0;
        }
      }
    }
    
    .content-right {
      flex: 1;
      background: rgba(17, 34, 64, 0.4);
      border: 1px solid rgba(0, 242, 255, 0.2);
      border-radius: 10px;
      padding: 16px;
      display: flex;
      flex-direction: column;
      overflow: hidden;
      
      .section-title {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 16px;
        
        span {
          font-size: 14px;
          font-weight: 600;
          color: #00f2ff;
          
          &.subtitle {
            color: #8896b3;
            font-size: 12px;
            font-weight: normal;
          }
        }
      }
      
      .image-grid {
        flex: 1;
        overflow-y: auto;
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 12px;
        
        .image-card {
          aspect-ratio: 4/3;
          border-radius: 8px;
          overflow: hidden;
          cursor: pointer;
          border: 1px solid rgba(255,255,255,0.1);
          transition: all 0.3s;
          
          &:hover {
            transform: scale(1.02);
            box-shadow: 0 4px 20px rgba(0,0,0,0.5);
            border-color: #00f2ff;
          }
          
          .image-wrapper {
            position: relative;
            width: 100%;
            height: 100%;
            
            img {
              width: 100%;
              height: 100%;
              object-fit: cover;
            }
            
            .image-overlay {
              position: absolute;
              top: 0;
              left: 0;
              right: 0;
              bottom: 0;
              background: linear-gradient(to bottom, rgba(0,0,0,0.7) 0%, transparent 30%, transparent 70%, rgba(0,0,0,0.8) 100%);
              display: flex;
              flex-direction: column;
              justify-content: space-between;
              padding: 8px;
              opacity: 0;
              transition: opacity 0.3s;
              
              .image-time {
                font-size: 11px;
                color: #fff;
                background: rgba(0,0,0,0.5);
                padding: 2px 6px;
                border-radius: 4px;
              }
              
              .overlay-bottom {
                display: flex;
                justify-content: space-between;
                align-items: center;
                
                .image-count {
                  background: #f56c6c;
                  color: white;
                  padding: 2px 8px;
                  border-radius: 10px;
                  font-size: 11px;
                  font-weight: 600;
                }
                
                .zoom-icon {
                  color: #fff;
                  font-size: 20px;
                }
              }
            }
            
            &:hover .image-overlay {
              opacity: 1;
            }
          }
        }
      }
      
      .cyber-pagination {
        margin-top: 12px;
        justify-content: center;
        
        :deep(.btn-prev), :deep(.btn-next), :deep(.number) {
          background: rgba(0,0,0,0.3);
          color: #8896b3;
          border: 1px solid rgba(0,242,255,0.2);
          
          &:hover {
            color: #00f2ff;
            border-color: #00f2ff;
          }
        }
        
        :deep(.number.active) {
          background: rgba(0,242,255,0.2);
          color: #00f2ff;
        }
      }
    }
  }
}

// 表格样式
.cyber-table {
  background: transparent;
  
  :deep(.el-table__header) {
    background: rgba(0,0,0,0.3);
    
    th {
      background: rgba(0,0,0,0.3);
      color: #00f2ff;
      font-weight: 600;
      border-bottom: 1px solid rgba(0,242,255,0.2);
    }
  }
  
  :deep(.el-table__body) {
    tr {
      background: transparent;
      
      &:hover > td {
        background: rgba(0,242,255,0.05) !important;
      }
      
      td {
        background: transparent;
        border-bottom: 1px solid rgba(255,255,255,0.05);
        color: #e6f1ff;
      }
    }
  }
  
  :deep(.el-table__empty-block) {
    background: transparent;
  }
  
  .time-cell {
    color: #00c6ff;
    font-family: monospace;
  }
  
  .quantity-badge {
    background: rgba(245, 108, 108, 0.2);
    color: #f56c6c;
    padding: 2px 8px;
    border-radius: 10px;
    font-weight: 600;
  }
  
  .temp-high { color: #f56c6c; }
  .temp-low { color: #409eff; }
  .temp-normal { color: #67c23a; }
}

@keyframes scan {
  0% { left: -100%; }
  100% { left: 100%; }
}

// Element Plus 覆盖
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
  box-shadow: -1px 0 0 0 #00f2ff;
}

:deep(.el-date-editor) {
  background: rgba(0,0,0,0.3);
  
  .el-range-input {
    background: transparent;
    color: #e6f1ff;
  }
  
  .el-range-separator {
    color: #8896b3;
  }
}

:deep(.el-select) {
  .el-input__wrapper {
    background: rgba(0,0,0,0.3);
    box-shadow: 0 0 0 1px rgba(0,242,255,0.3) inset;
  }
  .el-input__inner {
    color: #e6f1ff;
  }
}
</style>
