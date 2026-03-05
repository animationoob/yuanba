// adminDevice.ts（添加请求拦截器补充完整）
import axios from 'axios';
import type { AxiosInstance } from 'axios';
import router from '@/router'
import { ElMessage } from 'element-plus';
import config from './config.json';
import type {
  ApiResponse,
  AddMapNodeRequest,
  AddMapNodeResponse,
  RemoveMapNodeRequest,
  AddLeafNodeWithTnRequest,
  AddLeafNodeWithTnResponse,
  AddLeafNodeWithFeRequest,
  AddLeafNodeWithFeResponse,
  AddLeafNodeWithWtRequest,
  AddLeafNodeWithWtResponse,
  SetImageDescRequest,
  SetImageDescResponse,
  AnnotatableImage,
  AddLeafNodeWithYbRequest,
  AddLeafNodeWithYbResponse,
  GetYuanbaDevicesResponse,
  DeviceInstallationInfo,

} from './types';

console.log('API Base URL:', config.api.baseURL);

export { config };
export const API_BASE_URL = config.api.baseURL;

export const apiClient: AxiosInstance = axios.create({
  baseURL: config.api.baseURL,
  timeout: config.api.timeout,
  headers: {
    'Content-Type': 'application/json'
  }
});

// 请求拦截器：添加 Token
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// 响应拦截器：处理 401
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('[API Error]', error.response?.status, error.message)
    
    if (error.response?.status === 401) {
      console.log('[Auth] Token过期，清理并跳转')
      localStorage.removeItem('token')
      ElMessage.error('登录已过期，请重新登录')
      
      // 避免重复跳转
      if (router.currentRoute.value.path !== '/login') {
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  }
)

export const adminDeviceAPI = {
  async addMapNode(data: AddMapNodeRequest): Promise<ApiResponse<AddMapNodeResponse>> {
    const params = new URLSearchParams();
    params.append('name', data.name);
    params.append('par_node_id', data.par_node_id.toString());
    if (data.coordi) {
      params.append('coordi', data.coordi);
    }
    
    const response = await apiClient.post(
      `/admin_device/add_map_node?${params.toString()}`
    );
    return response.data;
  },

  async removeMapNode(data: RemoveMapNodeRequest): Promise<ApiResponse> {
    const params = new URLSearchParams();
    params.append('map_node_id', data.map_node_id.toString());
    
    const response = await apiClient.post(
      `/admin_device/remove_map_node?${params.toString()}`
    );
    return response.data;
  },

  // ==================== 【新增】删除设备接口 ====================
  
  async removeTnDevice(tnId: string): Promise<ApiResponse> {
    const params = new URLSearchParams();
    params.append('tn_id', tnId);
    const response = await apiClient.post(`/admin_device/remove_tndevice?${params.toString()}`);
    return response.data;
  },

  async removeFeDevice(feId: string): Promise<ApiResponse> {
    const params = new URLSearchParams();
    params.append('fe_id', feId);
    const response = await apiClient.post(`/admin_device/remove_fedevice?${params.toString()}`);
    return response.data;
  },

  async removeWtDevice(wtId: string): Promise<ApiResponse> {
    const params = new URLSearchParams();
    params.append('wt_id', wtId);
    const response = await apiClient.post(`/admin_device/remove_wtdevice?${params.toString()}`);
    return response.data;
  },

  async removeYbDevice(ybId: string): Promise<ApiResponse> {
    const params = new URLSearchParams();
    params.append('yb_id', ybId);
    const response = await apiClient.post(`/admin_device/remove_ybdevice?${params.toString()}`);
    return response.data;
  },

  // ==================== 原有其他接口 ====================

  async getAllImagesForAnnotation(deviceId: string, deviceType: 'tn' | 'fe'): Promise<ApiResponse<AnnotatableImage[]>> {
    const query = {
      xx_id: deviceId,
      page_size: 999,
      page_no: 1
    };
    
    const endpoint = deviceType === 'tn' 
      ? '/general_device/get_tnimages_by_id' 
      : '/general_device/get_feimages_by_id';
      
    const response = await apiClient.post(endpoint, query);
    return response.data;
  },

  async setImageDesc(data: SetImageDescRequest): Promise<ApiResponse<SetImageDescResponse>> {
    const response = await apiClient.post('/admin_device/set_image_desc', data);
    return response.data;
  },
  
  async getYuanbaDevices(): Promise<ApiResponse<GetYuanbaDevicesResponse>> {
    const response = await apiClient.get('/admin_device/get_yuanba_devices');
    return response.data;
  },
  
  async verifyToken(): Promise<ApiResponse<any>> {
    const response = await apiClient.get('/admin_device/get_yuanba_devices');
    return response.data;
  },

  async addLeafNodeWithTn(data: AddLeafNodeWithTnRequest): Promise<ApiResponse<AddLeafNodeWithTnResponse>> {
    const params = new URLSearchParams();
    params.append('device_code', data.device_code);
    params.append('device_name', data.device_name);
    params.append('par_node_id', data.par_node_id.toString());
    if (data.coordi) {
      params.append('coordi', data.coordi);
    }
    
    if (data.install_time) {
      params.append('install_time', data.install_time);
    }
    if (data.installer) {
      params.append('installer', data.installer);
    }
    if (data.install_location) {
      params.append('install_location', data.install_location);
    }
    if (data.maintenance_date) {
      params.append('maintenance_date', data.maintenance_date);
    }
    
    const response = await apiClient.post(
      `/admin_device/add_leaf_node_with_tn?${params.toString()}`
    );
    return response.data;
  },

  async addLeafNodeWithFe(data: AddLeafNodeWithFeRequest): Promise<ApiResponse<AddLeafNodeWithFeResponse>> {
    const params = new URLSearchParams();
    params.append('device_code', data.device_code);
    params.append('device_name', data.device_name);
    params.append('par_node_id', data.par_node_id.toString());
    if (data.coordi) {
      params.append('coordi', data.coordi);
    }
    
    if (data.install_time) {
      params.append('install_time', data.install_time);
    }
    if (data.installer) {
      params.append('installer', data.installer);
    }
    if (data.install_location) {
      params.append('install_location', data.install_location);
    }
    if (data.maintenance_date) {
      params.append('maintenance_date', data.maintenance_date);
    }
    
    const response = await apiClient.post(
      `/admin_device/add_leaf_node_with_fe?${params.toString()}`
    );
    return response.data;
  },

  async addLeafNodeWithWt(data: AddLeafNodeWithWtRequest): Promise<ApiResponse<AddLeafNodeWithWtResponse>> {
    const params = new URLSearchParams();
    params.append('device_code', data.device_code);
    params.append('device_name', data.device_name);
    params.append('par_node_id', data.par_node_id.toString());
    if (data.coordi) {
      params.append('coordi', data.coordi);
    }
    
    if (data.install_time) {
      params.append('install_time', data.install_time);
    }
    if (data.installer) {
      params.append('installer', data.installer);
    }
    if (data.install_location) {
      params.append('install_location', data.install_location);
    }
    if (data.maintenance_date) {
      params.append('maintenance_date', data.maintenance_date);
    }
    
    const response = await apiClient.post(
      `/admin_device/add_leaf_node_with_wt?${params.toString()}`
    );
    return response.data;
  },

  async addLeafNodeWithYb(data: AddLeafNodeWithYbRequest): Promise<ApiResponse<AddLeafNodeWithYbResponse>> {
    const params = new URLSearchParams();
    params.append('device_code', data.device_code);
    params.append('custom_name', data.custom_name);
    params.append('position', data.position);
    params.append('par_node_id', data.par_node_id.toString());
    params.append('coordi', data.coordi);
    
    if (data.install_time) {
      params.append('install_time', data.install_time);
    }
    if (data.installer) {
      params.append('installer', data.installer);
    }
    if (data.install_location) {
      params.append('install_location', data.install_location);
    }
    if (data.maintenance_date) {
      params.append('maintenance_date', data.maintenance_date);
    }
    
    const response = await apiClient.post(
      `/admin_device/add_leaf_node_with_yb?${params.toString()}`
    );
    return response.data;
  },

  async getDeviceInstallationInfo(deviceCode: string): Promise<ApiResponse<DeviceInstallationInfo>> {
    const response = await apiClient.get(`/admin_device/get_device_installation_info?device_code=${deviceCode}`);
    return response.data;
  },

  // 根据地图节点查询用户
async getUsersByMapNode(
  mapNodeId: number, 
  includeChildren: boolean = false
): Promise<ApiResponse<{
  node_info: {
    id: number;
    name: string;
    level: number;
    path: string;
    coordi: any;
  };
  users: Array<{
    user_id: string;
    username: string;
    authority: string;
    authority_text: string;
    map_node_id: number;
    map_node_name: string;
    map_node_path: string;
    map_node_level: number;
  }>;
  stats: {
    total: number;
    admin: number;
    normal: number;
  };
}>> {
  const response = await apiClient.get(
    `/admin_device/get_users_by_node?map_node_id=${mapNodeId}&include_children=${includeChildren}`
  );
  return response.data;
},

// 获取用户权限详情
async getUserPermissionDetail(userId: string): Promise<ApiResponse<{
  user_id: string;
  username: string;
  authority: string;
  authority_text: string;
  map_node: {
    id: number;
    name: string;
    path: string;
    level: number;
    coordi: any;
  } | null;
  accessible_devices: {
    tn_count: number;
    fe_count: number;
    wt_count: number;
    yb_count: number;
    total: number;
  };
}>> {
  const response = await apiClient.get(
    `/admin_device/get_user_permission_detail?user_id=${userId}`
  );
  return response.data;
},

// 获取所有用户权限概览
async getAllUsersPermissions(): Promise<ApiResponse<{
  users: Array<{
    user_id: string;
    username: string;
    authority: string;
    map_node_id: number;
    map_node_name: string;
    accessible_device_count: number;
  }>;
  total: number;
  admin_count: number;
  normal_count: number;
}>> {
  const response = await apiClient.get('/admin_device/get_all_users_permissions');
  return response.data;
},


  async updateDeviceInstallationInfo(deviceCode: string, info: Partial<DeviceInstallationInfo>): Promise<ApiResponse> {
    const params = new URLSearchParams();
    params.append('device_code', deviceCode);
    if (info.install_time) params.append('install_time', info.install_time);
    if (info.installer) params.append('installer', info.installer);
    if (info.install_location) params.append('install_location', info.install_location);
    if (info.maintenance_date) params.append('maintenance_date', info.maintenance_date);
    
    const response = await apiClient.post(`/admin_device/update_device_installation_info?${params.toString()}`);
    return response.data;
  },
};

export default apiClient;