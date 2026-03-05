// 值导入
import { apiClient } from './adminDevice';
// 类型导入
import type { 
  ApiResponse, 
  DevicesListTreeResponse, 
  MapTreeNode,
  TnDataRequest,
  TnDataItem,
  TnImagesQuery,
  TnImageItem,
  FeDataItem,
  FeImageItem,
  AnnotatableImage,
  WtDataRequest,        // 新增
  WtDataItem,           // 新增
  FeHourDataItem,        // 新增
  YbDeviceDetail,
  YbImagesQuery,    // 新增导入
  YbImageItem,      // 新增导入
  LabelStatsRequest, // 新增导入
  LabelStatsItem,    // 新增导入
  LabelSummaryRequest, // 新增导入
  LabelSummaryResponse, // 新增导入
  LabelTrendRequest, // 新增导入
  LabelTrendItem,    // 新增导入
  DeviceCompareRequest, // 新增导入
  DeviceCompareItem,    // 新增导入
  DeviceLabelsResponse   // 新增导入
  

} from './types';

// 在 generalDevice.ts 中找到这个函数并替换
function convertNestedObjToArray(obj: any): MapTreeNode[] {
  if (!obj || typeof obj !== 'object') return [];
  
  return Object.entries(obj).map(([name, data]: [string, any]) => {
    const device = data.device || {};
    
    // 为每个设备添加类型标记（如果存在）
    if (device.tn_device && Array.isArray(device.tn_device)) {
      device.tn_device = device.tn_device.map((dev: any) => ({
        ...dev,
        device_type: 'tn_device'  // 统一使用 _device 后缀
      }));
    }
    
    if (device.fe_device && Array.isArray(device.fe_device)) {
      device.fe_device = device.fe_device.map((dev: any) => ({
        ...dev,
        device_type: 'fe_device'
      }));
    }

    // 【修复】wt_device 和 yb_device 应该是平级，不是嵌套
    if (device.wt_device && Array.isArray(device.wt_device)) {
      device.wt_device = device.wt_device.map((dev: any) => ({
        ...dev,
        device_type: 'wt_device'
      }));
    }

    // 【修复】移出 wt_device 的 if 块
    if (device.yb_device && Array.isArray(device.yb_device)) {
      device.yb_device = device.yb_device.map((dev: any) => ({
        ...dev,
        device_type: 'yb_device'
      }));
    }
    
    return {
      id: data.ID,
      name: name,
      level: data.level || 0,
      path: data.path || name,
      coordi: data.coordi,
      device: device,
      children: data.children ? convertNestedObjToArray(data.children) : []
    };
  });
}

// 统一的响应包装函数（兼容所有后端返回格式）
function wrapApiResponse<T>(rawResponse: any): ApiResponse<T> {
  // 【关键】第一行就解包 axios 响应
  if (rawResponse && typeof rawResponse === 'object' && 'status' in rawResponse && 'data' in rawResponse) {
    rawResponse = rawResponse.data;
  }
  
  // 防御：如果解包后是 undefined/null，返回空数组
  if (!rawResponse) {
    console.warn('API 返回了空数据');
    return { code: 0, msg: 'ok', data: [] as T };
  }
  
  // 如果已经是标准格式 {code: 0, msg: 'ok', data: {...}}，直接返回
  if (typeof rawResponse === 'object' && 'code' in rawResponse && 'data' in rawResponse) {
    return rawResponse as ApiResponse<T>;
  }
  
  // 如果是数组，包装成标准格式
  if (Array.isArray(rawResponse)) {
    return { code: 0, msg: 'ok', data: rawResponse as T };
  }
  
  // 如果是嵌套对象（设备树），转换格式
  // 【关键修改】改为检查 rawResponse 本身，而不是 rawResponse.data
  if (typeof rawResponse === 'object' && 
      !Array.isArray(rawResponse) && 
      !('code' in rawResponse)) {  // 没有code字段说明是设备树而非标准响应
    
    const converted = convertNestedObjToArray(rawResponse);
    return {
      code: 0,
      msg: 'ok',
      data: converted as T
    };
  }
  
  console.warn('包装函数检测到未知响应格式', rawResponse);
  return { code: 0, msg: 'ok', data: [] as T };
}

export const generalDeviceAPI = {
  /**
   * 获取设备树列表
   */
  async getDevicesListTree(): Promise<ApiResponse<DevicesListTreeResponse>> {
    const rawResponse = await apiClient.get('/general_device/devices_list_tree');
    return wrapApiResponse<DevicesListTreeResponse>(rawResponse);
  },

 // 修改 getAllImages 方法（支持所有设备类型）
async getAllImages(
  query: { xx_id: string; page_size: number; page_no: number },
  deviceType: 'tn' | 'fe' | 'yb' | 'wt'
): Promise<ApiResponse<any[]>> {
  let endpoint: string
  
  switch(deviceType) {
    case 'tn':
      endpoint = '/general_device/get_tnimages_by_id'
      break
    case 'fe':
      endpoint = '/general_device/get_feimages_by_id'
      break
    case 'yb':
      endpoint = '/general_device/get_ybimages_by_id'
      break
    default:
      endpoint = '/general_device/get_feimages_by_id'
  }
  
  const rawResponse = await apiClient.post(endpoint, query);
  return wrapApiResponse<any[]>(rawResponse);
},

  /**
   * 获取地图树结构（用于节点选择）
   */
  async getMapTree(): Promise<ApiResponse<MapTreeNode[]>> {
    const response = await apiClient.get('/general_device/map_tree');
    // 地图树接口返回的是对象，需要转换
    const convertedData = convertNestedObjToArray(response.data);
    return {
      code: response.data.code || 0,
      msg: response.data.msg || 'ok',
      data: convertedData
    };
  },

  // ==================== 天牛设备接口 ====================
  
  /**
   * 获取单个天牛设备数据
   */
  async getTnDataById(request: TnDataRequest): Promise<ApiResponse<TnDataItem[]>> {
    const rawResponse = await apiClient.post('/general_device/get_tndata_by_id', request);
    return wrapApiResponse<TnDataItem[]>(rawResponse);
  },

  /**
   * 批量获取天牛设备数据
   */
  async getTnDataByList(deviceIds: string[]) {
    const rawResponse = await apiClient.post('/general_device/get_tndata_by_list', deviceIds);
    return wrapApiResponse<TnDataItem[]>(rawResponse);
  },

  /**
   * 获取天牛设备图片列表
   */
  async getTnImages(query: TnImagesQuery): Promise<ApiResponse<TnImageItem[]>> {
    const rawResponse = await apiClient.post('/general_device/get_tnimages_by_id', query);
    return wrapApiResponse<TnImageItem[]>(rawResponse);
  },

  async getDevicesByNodeId(mapNodeId: number): Promise<ApiResponse<{
    tn_device: any[];
    fe_device: any[];
    wt_device: any[];
    yb_device: any[];
  }>> {
    const response = await apiClient.get(`/general_device/get_devices_by_node?map_node_id=${mapNodeId}`);
    return response.data;
  },

  /**
   * 获取单个天牛设备最新一条数据
   */
  async getTnLatestData(deviceId: string): Promise<ApiResponse<TnDataItem | null>> {
    const endTime = new Date();
    const startTime = new Date();
    startTime.setDate(startTime.getDate() - 1);
    
    const response = await this.getTnDataById({
      xx_id: deviceId,
      start_time: formatDateForBackend(startTime),
      end_time: formatDateForBackend(endTime)
    });
    
    if (response.code === 0 && response.data && response.data.length > 0) {
      return {
        code: 0,
        msg: 'ok',
        data: response.data[0]
      };
    }
    
    return {
      code: response.code,
      msg: response.msg,
      data: null
    };
  },
  /**
 * 多设备标签对比（用于多设备同标签数量对比）
 */
async compareDevicesLabel(request: DeviceCompareRequest): Promise<ApiResponse<DeviceCompareItem[]>> {
  const rawResponse = await apiClient.post('/general_device/compare_devices_label', request);
  return wrapApiResponse<DeviceCompareItem[]>(rawResponse);
},

/**
 * 获取测报灯设备指定标签的趋势数据（单标签时间趋势）
 */
async getYbLabelTrend(request: LabelTrendRequest): Promise<ApiResponse<LabelTrendItem[]>> {
  const rawResponse = await apiClient.post('/general_device/get_yb_label_trend', request);
  return wrapApiResponse<LabelTrendItem[]>(rawResponse);
},
  // ==================== 白蛾设备接口 ====================

  /**
   * 获取单个白蛾设备数据
   */
  async getFeDataById(request: TnDataRequest): Promise<ApiResponse<FeDataItem[]>> {
    const rawResponse = await apiClient.post('/general_device/get_fedata_by_id', request);
    return wrapApiResponse<FeDataItem[]>(rawResponse);
  },

  /**
   * 批量获取白蛾设备数据
   */
  async getFeDataByList(deviceIds: string[]) {
    const rawResponse = await apiClient.post('/general_device/get_fedata_by_list', deviceIds);
    return wrapApiResponse<FeDataItem[]>(rawResponse);
  },

  /**
   * 获取白蛾设备图片列表
   */
  async getFeImages(query: TnImagesQuery): Promise<ApiResponse<FeImageItem[]>> {
    const rawResponse = await apiClient.post('/general_device/get_feimages_by_id', query);
    return wrapApiResponse<FeImageItem[]>(rawResponse);
  },

  /**
   * 获取单个白蛾设备最新一条数据
   */
  async getFeLatestData(deviceId: string): Promise<ApiResponse<FeDataItem | null>> {
    const endTime = new Date();
    const startTime = new Date();
    startTime.setDate(startTime.getDate() - 1);
    
    const response = await this.getFeDataById({
      xx_id: deviceId,
      start_time: formatDateForBackend(startTime),
      end_time: formatDateForBackend(endTime)
    });
    
    if (response.code === 0 && response.data && response.data.length > 0) {
      return {
        code: 0,
        msg: 'ok',
        data: response.data[0]
      };
    }
    
    return {
      code: response.code,
      msg: response.msg,
      data: null
    };
  },

  async getNodeDetail(
    mapNodeId: number, 
    includeChildren: boolean = true
  ): Promise<ApiResponse<{
    node: {
      id: number;
      name: string;
      level: number;
      path: string;
      coordi: { lng: number; lat: number } | null;
    };
    devices: {
      tn_device: any[];
      fe_device: any[];
      wt_device: any[];
      yb_device: any[];
    };
    stats: {
      total: number;
      tn_count: number;
      fe_count: number;
      wt_count: number;
      yb_count: number;
    };
  }>> {
    const response = await apiClient.get(
      `/general_device/get_node_detail?map_node_id=${mapNodeId}&include_children=${includeChildren}`
    );
    return response.data;
  },

  /**
   * 获取飞蛾设备小时数据（新增）
   * 用于获取每日实时气象数据（温湿度按小时分布）
   */
  async getFeHourData(request: TnDataRequest): Promise<ApiResponse<FeHourDataItem[]>> {
    const rawResponse = await apiClient.post('/general_device/get_fehour_by_id', request);
    return wrapApiResponse<FeHourDataItem[]>(rawResponse);
  },

  // ==================== 气象设备接口（新增）====================

  /**
   * 获取单个气象设备数据
   */
  async getWtDataById(request: WtDataRequest): Promise<ApiResponse<WtDataItem[]>> {
    const rawResponse = await apiClient.post('/general_device/get_wtdata_by_id', request);
    return wrapApiResponse<WtDataItem[]>(rawResponse);
  },

  /**
   * 批量获取气象设备数据
   */
  async getWtDataByList(deviceIds: string[]): Promise<ApiResponse<WtDataItem[]>> {
    const rawResponse = await apiClient.post('/general_device/get_wtdata_by_list', deviceIds);
    return wrapApiResponse<WtDataItem[]>(rawResponse);
  },

  /**
   * 获取单个气象设备最新数据
   */
  async getWtLatestData(deviceId: string): Promise<ApiResponse<WtDataItem | null>> {
    const endTime = new Date();
    const startTime = new Date();
    startTime.setDate(startTime.getDate() - 1);
    
    const response = await this.getWtDataById({
      xx_id: deviceId,
      start_time: formatDateForBackend(startTime),
      end_time: formatDateForBackend(endTime)
    });
    
    if (response.code === 0 && response.data && response.data.length > 0) {
      return {
        code: 0,
        msg: 'ok',
        data: response.data[0]
      };
    }
    
    return {
      code: response.code,
      msg: response.msg,
      data: null
    };
  },

  // ==================== 通用接口 ====================

  /**
   * 获取设备下所有图片（不分页，用于标注）
   */
  async getAllImagesForAnnotation(deviceId: string, deviceType: 'tn' | 'fe'): Promise<ApiResponse<AnnotatableImage[]>> {
    const query = {
      xx_id: deviceId,
    };
    
    const endpoint = deviceType === 'tn' 
      ? '/general_device/get_tnimages_by_id' 
      : '/general_device/get_feimages_by_id';
      
    const rawResponse = await apiClient.post(endpoint, query);
    return wrapApiResponse<AnnotatableImage[]>(rawResponse);
  },

    /**
   * 获取测报灯设备图片列表（含YOLO识别框）
   */
    async getYbImages(query: YbImagesQuery): Promise<ApiResponse<YbImageItem[]>> {
      const rawResponse = await apiClient.post('/general_device/get_ybimages_by_id', query);
      return wrapApiResponse<YbImageItem[]>(rawResponse);
    },
  
    /**
     * 批量获取测报灯设备列表数据
     */
    async getYbDataByList(deviceIds: string[]): Promise<ApiResponse<any[]>> {
      const rawResponse = await apiClient.post('/general_device/get_ybdata_by_list', deviceIds);
      return wrapApiResponse<any[]>(rawResponse);
    },
      /**
     * 获取当前用户可查看的设备类型列表（用于导航栏动态显示）
     * 返回如：{ types: ["tn_device", "fe_device"] }
     */
    async getAvailableDeviceTypes(): Promise<ApiResponse<{ types: string[] }>> {
      const response = await apiClient.get('/general_device/get_available_device_types');
      return response.data;
    },
   // ==================== 标签统计接口（新增）====================

/**
 * 获取源霸设备指定时间范围内的标签统计（用于折线图）
 * 返回: [{"date": "2025-01-19", "class_name": "moth", "total": 10}, ...]
 */
async getYbLabelStats(request: LabelStatsRequest): Promise<ApiResponse<LabelStatsItem[]>> {
  const rawResponse = await apiClient.post('/general_device/get_yb_label_stats', request);
  return wrapApiResponse<LabelStatsItem[]>(rawResponse);
},

/**
 * 获取源霸设备最近 N 天的标签汇总（用于卡片统计）
 * 返回: {"moth": 25, "larva": 10, "beetle": 5, "total": 40, "days": 7}
 */
async getYbLabelSummary(request: LabelSummaryRequest): Promise<ApiResponse<LabelSummaryResponse>> {
  const rawResponse = await apiClient.post('/general_device/get_yb_label_summary', request);
  return wrapApiResponse<LabelSummaryResponse>(rawResponse);
},



/**
 * 获取飞蛾设备指定时间范围内的标签统计（用于折线图）
 * 返回: [{"date": "2025-01-19", "class_name": "moth", "total": 10}, ...]
 */
async getFeLabelStats(request: LabelStatsRequest): Promise<ApiResponse<LabelStatsItem[]>> {
  const rawResponse = await apiClient.post('/general_device/get_fe_label_stats', request);
  return wrapApiResponse<LabelStatsItem[]>(rawResponse);
},

/**
 * 获取飞蛾设备最近 N 天的标签汇总（用于卡片统计）
 * 返回: {"moth": 25, "larva": 10, "total": 35, "days": 7}
 */
async getFeLabelSummary(request: LabelSummaryRequest): Promise<ApiResponse<LabelSummaryResponse>> {
  const rawResponse = await apiClient.post('/general_device/get_fe_label_summary', request);
  return wrapApiResponse<LabelSummaryResponse>(rawResponse);
},

/**
 * 获取天牛设备指定时间范围内的标签统计（用于折线图）
 * 天牛和飞蛾共用 t_image_label_stats 表，结构相同
 * 返回: [{"date": "2025-01-19", "class_name": "moth", "total": 10}, ...]
 */
async getTnLabelStats(request: LabelStatsRequest): Promise<ApiResponse<LabelStatsItem[]>> {
  const rawResponse = await apiClient.post('/general_device/get_tn_label_stats', request);
  return wrapApiResponse<LabelStatsItem[]>(rawResponse);
},
async getDeviceLabels(deviceCode: string): Promise<ApiResponse<DeviceLabelsResponse>> {
  const response = await apiClient.get(`/general_device/get_device_labels?device_code=${deviceCode}`);
  return response.data;
},

/**
 * 获取天牛设备最近 N 天的标签汇总（用于卡片统计）
 * 返回: {"moth": 25, "larva": 10, "total": 40, "days": 7}
 */
async getTnLabelSummary(request: LabelSummaryRequest): Promise<ApiResponse<LabelSummaryResponse>> {
  const rawResponse = await apiClient.post('/general_device/get_tn_label_summary', request);
  return wrapApiResponse<LabelSummaryResponse>(rawResponse);
},

/**
 * 获取天牛设备指定标签的趋势数据（单标签折线图）
 * 返回: [{"date": "2025-01-19", "count": 5}, ...]
 */
async getTnLabelTrend(request: LabelTrendRequest): Promise<ApiResponse<LabelTrendItem[]>> {
  const rawResponse = await apiClient.post('/general_device/get_tn_label_trend', request);
  return wrapApiResponse<LabelTrendItem[]>(rawResponse);
},

/**
   * 获取设备监控状态（诱芯剩余天数 + 捕捉警报状态）
   * @param deviceId 设备ID
   * @param deviceType 设备类型：'fe' 或 'tn'
   */
async getDeviceAlertStatus(deviceId: string, deviceType: 'fe' | 'tn'): Promise<ApiResponse<{
  device_id: string;
  device_type: string;
  config_exists: boolean;
  alert_enabled: boolean;
  lure_status: {
    install_date: string;
    valid_days: number;
    remaining_days: number;
    is_expired: boolean;
  };
  capture_alert: {
    threshold: number;
    today_count: number;
    is_alert: boolean;
  };
  has_alert: boolean;
}>> {
  const response = await apiClient.get(`/general_device/device_alert_status/${deviceType}/${deviceId}`);
  return response.data;
},

/**
 * 保存设备监控配置（诱芯设置 + 警报阈值）
 * @param data 配置数据
 */
async saveMonitorConfig(data: {
  device_id: string;
  device_type: 'fe' | 'tn';
  lure_install_date: string;
  lure_valid_days: number;
  alert_threshold: number;
  alert_enabled: boolean;
}): Promise<ApiResponse<{
  id: string;
  device_id: string;
  device_type: string;
  lure_install_date: string;
  lure_valid_days: number;
  alert_threshold: number;
  alert_enabled: boolean;
  remaining_days: number;
}>> {
  const rawResponse = await apiClient.post('/general_device/device_monitor_config', data);
  return wrapApiResponse(rawResponse);
},

/**
 * 获取诱芯即将过期或已过期的设备列表
 * @param daysThreshold 即将过期的天数阈值（默认7天）
 */
async getExpiredLureDevices(daysThreshold: number = 7): Promise<ApiResponse<{
  total: number;
  expired_count: number;
  urgent_count: number;
  list: Array<{
    device_id: string;
    device_type: string;
    device_name: string;
    device_code: string;
    lure_install_date: string;
    lure_valid_days: number;
    remaining_days: number;
    is_expired: boolean;
    is_urgent: boolean;
  }>;
}>> {
  const response = await apiClient.get(`/general_device/expired_lures?days_threshold=${daysThreshold}`);
  return response.data;
},



/**
 * 获取设备安装信息（安装时间、安装人员、安装地点、维护日期）
 * @param deviceCode 设备编码
 */
async getDeviceInstallationInfo(deviceCode: string): Promise<ApiResponse<{
  device_code: string;
  install_time: string | null;
  installer: string | null;
  install_location: string | null;
  maintenance_date: string | null;
}>> {
  const response = await apiClient.get(`/general_device/device_installation_info?device_code=${deviceCode}`);
  return response.data;
},



  // 暴露 apiClient 实例
  apiClient,

  async getYbDeviceById(deviceId: string): Promise<ApiResponse<YbDeviceDetail>> {
    const response = await apiClient.get(`/general_device/get_ybdevice_by_id?device_id=${deviceId}`);
    return response.data;
  }
};

// 后端日期格式化辅助函数
function formatDateForBackend(date: Date): string {
  return date.toISOString().slice(0, 19); // 格式: 2025-01-15T00:00:00
}



export default generalDeviceAPI;