import { ref } from "vue";
import { defineStore } from "pinia";
import {
  lazyAMapApiLoaderInstance,
  useCitySearch,
  useWeather,
} from "@vuemap/vue-amap";

export const useLocalCity = defineStore("useLocalCity", () => {
  const cityData = ref({
    data: null as any,
    weather: null as any,
  });
  const isLoading = ref(false);
  const isError = ref(false);
  const errorMsg = ref("");

  // 默认数据（北京）
  const setDefaultData = () => {
    cityData.value = {
      data: {
        city: "北京",
        adcode: "110000",
        bounds: {
          getCenter: () => ({
            toArray: () => [116.405285, 39.904989],
          }),
        },
      },
      weather: {
        forecasts: [
          { date: "01-20", dayTemp: "15", nightTemp: "5" },
          { date: "01-21", dayTemp: "18", nightTemp: "8" },
          { date: "01-22", dayTemp: "12", nightTemp: "2" },
          { date: "01-23", dayTemp: "20", nightTemp: "10" },
        ],
      },
    };
  };

  async function getLocalCityData() {
    isLoading.value = true;
    isError.value = false;
    errorMsg.value = "";

    try {
      // ==================== 🎯 精准定位 ====================
      const position = await getCurrentPosition();
      console.log("✅ GPS定位成功:", position);

      // 等待高德地图API加载完成
      const AMap = await getAMap();

      // 逆地理编码：经纬度 → 城市信息
      const geocoderResult = await reverseGeocode(AMap, [position.longitude, position.latitude]);
      
      if (!geocoderResult) {
        throw new Error("逆地理编码失败");
      }

      cityData.value.data = geocoderResult;

      // 获取天气
      const weatherService = await useWeather();
      const { getForecast } = weatherService;
      const forecastResult = await getForecast(cityData.value.data.city);
      
      if (!forecastResult?.forecast?.length) {
        throw new Error("无法获取天气数据");
      }

      cityData.value.weather = forecastResult;
      console.log("📍 当前城市:", cityData.value.data.city);
      
    } catch (error: any) {
      console.error("❌ GPS定位失败:", error);
      errorMsg.value = error.message || "定位失败";
      
      // 降级到IP定位
      console.warn("🔄 尝试IP定位降级...");
      await fallbackToIPLocation();
      
    } finally {
      isLoading.value = false;
    }
  }

  // ==================== 🌟 新增：浏览器原生定位 ====================
  function getCurrentPosition(): Promise<{ latitude: number; longitude: number; accuracy: number }> {
    return new Promise((resolve, reject) => {
      if (!navigator.geolocation) {
        reject(new Error("浏览器不支持定位功能"));
        return;
      }

      navigator.geolocation.getCurrentPosition(
        (position) => {
          resolve({
            latitude: position.coords.latitude,
            longitude: position.coords.longitude,
            accuracy: position.coords.accuracy,
          });
        },
        (error) => {
          const messages = {
            [error.PERMISSION_DENIED]: "用户拒绝了定位权限",
            [error.POSITION_UNAVAILABLE]: "位置信息不可用",
            [error.TIMEOUT]: "定位请求超时",
          } as const;
          reject(new Error(messages[error.code as keyof typeof messages] || "定位失败"));
        },
        {
          enableHighAccuracy: true,
          timeout: 10000,
          maximumAge: 60000,
        }
      );
    });
  }

  // ==================== 🗺️ 新增：逆地理编码 ====================
  function reverseGeocode(AMap: any, lnglat: [number, number]): Promise<any> {
    return new Promise((resolve, reject) => {
      const geocoder = new AMap.Geocoder({
        city: "全国",
        radius: 1000,
      });

      geocoder.getAddress(lnglat, (status: string, result: any) => {
        if (status === "complete" && result.info === "OK") {
          const address = result.regeocode.addressComponent;
          resolve({
            city: address.city || address.province || "北京",
            adcode: address.adcode,
            bounds: {
              getCenter: () => ({
                toArray: () => lnglat,
              }),
            },
          });
        } else {
          reject(new Error("逆地理编码失败"));
        }
      });
    });
  }

  // ==================== 📡 获取 AMap 实例 ====================
  async function getAMap(): Promise<any> {
    const instance = await lazyAMapApiLoaderInstance;
    return instance.AMap;
  }

  // ==================== 🔙 降级方案 ====================
  async function fallbackToIPLocation() {
    try {
      const citySearch = await useCitySearch();
      const { getLocalCity } = citySearch;
      const cityResult = await getLocalCity();

      if (!cityResult?.city) {
        throw new Error("IP定位失败");
      }

      cityData.value.data = cityResult;

      const weatherService = await useWeather();
      const { getForecast } = weatherService;
      const forecastResult = await getForecast(cityResult.city);

      cityData.value.weather = forecastResult;
      isError.value = false;
    } catch (error) {
      console.error("❌ IP定位也失败:", error);
      isError.value = true;
      setDefaultData();
    }
  }

  return { cityData, isLoading, isError, errorMsg, getLocalCityData };
});