<script lang="ts" setup>
    import { onMounted, ref, onBeforeUnmount, watch, computed } from "vue";
    import * as echarts from "echarts";
    import type { ECharts, EChartsOption } from "echarts";
    import { useLocalCity } from "@/stores/localCityStore";
    import { Loading, Warning } from "@element-plus/icons-vue";
    
    const store = useLocalCity();
    
    const chartDom = ref<HTMLElement | null>(null);
    let myChart: ECharts | null = null;
    
    // ✅ 数据就绪检查
    const isDataReady = computed(() => {
      return !!store.cityData?.weather?.forecasts?.length;
    });
    
    // ✅ 初始化图表
    const initChart = () => {
      if (!chartDom.value || !isDataReady.value) return;
    
      // 如果图表已存在，先销毁
      if (myChart) {
        myChart.dispose();
      }
    
      myChart = echarts.init(chartDom.value);
    
      const weather = store.cityData.weather;
      const timeData = weather.forecasts.map((i: any) => i.date.slice(-5));
      const highTemps = weather.forecasts.map((i: any) => parseInt(i.dayTemp));
      const lowTemps = weather.forecasts.map((i: any) => parseInt(i.nightTemp));
    
      const option: EChartsOption = {
        title: {
          text: "",
        },
        tooltip: {
          trigger: "axis",
        },
        legend: {
          data: ["最高温度", "最低温度"],
          bottom: 0,
        },
        toolbox: {
          show: true,
          feature: {
            magicType: { type: ["line", "bar"] },
            restore: {},
          },
        },
        grid: {
          top: "20%",
          right: "12%",
          bottom: "13%",
          left: "16%",
          containLabel: true,
        },
        xAxis: {
          type: "category",
          boundaryGap: true,
          data: timeData,
        },
        yAxis: {
          type: "value",
          axisLabel: {
            formatter: "{value} °C",
          },
        },
        series: [
          {
            name: "最高温度",
            type: "line",
            smooth: true,
            data: highTemps,
            itemStyle: { color: "#409eff" },
            markPoint: {
              symbolSize: 30,
              data: [{ type: "max", name: "Max" }],
            },
            markLine: {
              data: [{ type: "average", name: "Avg" }],
            },
          },
          {
            name: "最低温度",
            type: "line",
            smooth: true,
            data: lowTemps,
            itemStyle: { color: "#67c23a" },
            markPoint: {
              symbolSize: 30,
              data: [{ name: "最低", value: -2, xAxis: 1, yAxis: -1.5 }],
            },
            markLine: {
              data: [{ type: "average", name: "Avg" }],
            },
          },
        ],
      };
    
      myChart.setOption(option);
      window.addEventListener("resize", () => myChart?.resize());
    };
    
    // ✅ 等待数据就绪后初始化
    onMounted(() => {
      // 如果数据已就绪，立即初始化
      if (isDataReady.value && chartDom.value) {
        initChart();
      }
    
      // 监听数据变化
      const stopWatch = watch(
        () => store.cityData.weather,
        (newData) => {
          if (newData?.forecasts?.length && chartDom.value) {
            initChart();
            stopWatch(); // 初始化成功后停止监听
          }
        },
        { immediate: true, deep: true }
      );
    });
    
    // ✅ 清理资源
    onBeforeUnmount(() => {
      if (myChart) {
        myChart.dispose();
        myChart = null;
      }
    });
    </script>

<template>
    <div ref="chartDom" style="width: 100%; top: 5px;height: calc(100% - 28px);margin: 0;"></div>
</template>

<style scoped></style>