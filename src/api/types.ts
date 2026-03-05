// ==================== 基础响应格式 ====================
export interface ApiResponse<T = any> {
  code: number;
  msg: string;
  data: T;
}

// ==================== 设备管理接口类型 ====================

// 添加地点节点（增加坐标）
export interface AddMapNodeRequest {
  name: string;
  par_node_id: number;
  coordi?: string;  // 新增：JSON格式坐标，如 '{"lng":116.4,"lat":39.9}'
}

export interface AddMapNodeResponse {
  id: number;
  name: string;
  level: number;
  path: string;
  coordi?: any;     // 新增
}

// 删除地点节点
export interface RemoveMapNodeRequest {
  map_node_id: number;
}

// 添加天牛设备节点（增加坐标）
export interface AddLeafNodeWithTnRequest {
  device_code: string;
  device_name: string;
  par_node_id: number;
  coordi?: string;  // 新增：JSON格式坐标
}

export interface AddLeafNodeWithTnResponse {
  leaf_id: number;
  device_id: string;
  path: string;
  from_device_table: string;
  coordi?: any;     // 新增
}

// 添加飞鹅设备节点（增加坐标）
export interface AddLeafNodeWithFeRequest {
  device_code: string;
  device_name: string;
  par_node_id: number;
  coordi?: string;  // 新增：JSON格式坐标
}

export interface AddLeafNodeWithFeResponse {
  leaf_id: number;
  device_id: string;
  path: string;
  from_device_table: string;
  coordi?: any;     // 新增
}

// 添加气象设备节点（新增）
export interface AddLeafNodeWithWtRequest {
  device_code: string;
  device_name: string;
  par_node_id: number;
  coordi?: string;  // JSON格式坐标
}

export interface AddLeafNodeWithWtResponse {
  leaf_id: number;
  device_id: string;
  path: string;
  from_device_table: string;
  coordi?: any;
}

// 图片描述设置（新增）
export interface SetImageDescRequest {
  image_id: string;
  quantity: number;
  box_coords: string; // 格式: "x1,y1,x2,y2,label;x1,y1,x2,y2,label"
}

export interface SetImageDescResponse {
  image_id: string;
  updated_at: string;
}

// ==================== 用户管理接口类型 ====================

// 创建用户
export interface CreateUserRequest {
  username: string;
  password: string;
  map_node_id: number;
}

export interface CreateUserResponse {
  success: boolean;
  id?: string;
  msg?: string;
}

// 用户列表项
export interface GetUsersListResponse {
  id: string;
  name: string;           
  mapname: string;       
}

// 更新用户节点
export interface UpdateUserNodeRequest {
  user_id: string;
  map_node_id: number;
}

// ==================== 通用设备接口类型 ====================

// 设备树节点结构
export interface DeviceTreeNode {
  id: number;
  name: string;
  level: number;
  path: string;
  coordi?: any;     // 新增
  children?: DeviceTreeNode[];
  devices?: DeviceItem[];
}

export interface DeviceItem {
  device_id: string;
  device_code: string;
  device_name: string;
  device_type: 'tn' | 'fe' | 'wt';  // 新增 wt
  coordi?: any;     // 新增
  status?: 'online' | 'offline' | 'warning';
}

// 设备树响应
export type DevicesListTreeResponse = DeviceTreeNode[];

// 地图树接口类型（增加坐标）
export interface MapTreeNode {
  id: number;
  name: string;
  level: number;
  path: string;
  coordi?: any;     // 新增
  children?: MapTreeNode[];
}

// ==================== 天牛设备详情接口类型 ====================

// 传感器数据请求
export interface TnDataRequest {
  xx_id: string;
  start_time: string;  // ISO format: "2025-01-10T00:00:00"
  end_time: string;    // ISO format: "2026-01-20T23:59:59"
}

// 传感器数据响应项
export interface TnDataItem {
  ID: string;
  code: string;
  name: string;
  time: string;
  maxt: number;    // 最高温度
  mint: number;    // 最低温度
  avgt: number;    // 平均温度
  maxh: number;    // 最高湿度
  minh: number;    // 最低湿度
  avg: number;     // 平均湿度
  quantity: number; // 数量
}

// 批量查询请求
export interface TnDataListRequest {
  leaf_node_id_list: string[];
}

// 图片查询请求
export interface TnImagesQuery {
  xx_id: string;
  page_size: number;
  page_no: number;
}

// 图片响应项（包含标签）
export interface TnImageItem {
  imageid: string;
  time: string;
  imgpath: string;
  quantity: number;
  box_coords: string; // "x1,y1,x2,y2,label;x1,y1,x2,y2,label"
}

// ==================== 白蛾设备详情接口类型 ====================

// 白蛾设备数据响应项（与天牛结构相同）
export interface FeDataItem {
  ID: string;
  code: string;
  name: string;
  time: string;
  maxt: number;
  mint: number;
  avgt: number;
  maxh: number;
  minh: number;
  avgh: number;  // 注意：白蛾用 avgh
  quantity: number;
}

// 白蛾设备图片响应项（包含标签）
export interface FeImageItem {
  imageid: string;
  time: string;
  imgpath: string;
  quantity: number;
  box_coords: string; // "x1,y1,x2,y2,label;x1,y1,x2,y2,label"
}

// 飞蛾设备小时数据（新增）
export interface FeHourDataItem {
  time: string;
  temperature: number;
  humidity: number;
  quantity: number;  // 该小时分配到的虫子数量
}

// ==================== 气象设备接口类型（新增）====================

// 气象数据请求（与白蛾/天牛相同格式）
export interface WtDataRequest {
  xx_id: string;
  start_time: string;
  end_time: string;
}

// 气象数据响应项
export interface WtDataItem {
  ID: string;
  code: string;
  name: string;
  time: string;
  wind_speed: number | null;
  wind_direction: number | null;
  temperature: number | null;
  humidity: number | null;
  pressure: number | null;
  light_intensity: number | null;
  rainfall: number | null;
}

// ==================== 标注组件类型 ====================
export interface AnnotationBox {
  id: string;
  x1: number;
  y1: number;
  x2: number;
  y2: number;
  label: string;
}

// 可标注的图片项
export interface AnnotatableImage {
  imageid: string;
  imgpath: string;
  quantity: number;
  box_coords: string; // 后端格式: "x1,y1,x2,y2,label;..."
}

// 设备下拉选项
export interface DeviceOption {
  id: string;
  code: string;
  name: string;
  type: 'tn' | 'fe' | 'wt';  // 新增 wt
  coordi?: any;
}

// 源霸设备列表项
export interface YuanbaDeviceItem {
  device_code: string;
  device_name: string;
  status: string;        // 'on' | 'off' 等
  is_configured: boolean; // 是否已接入平台
}

// 获取源霸设备列表响应
export interface GetYuanbaDevicesResponse {
  devices: YuanbaDeviceItem[];
  total: number;
}

// 添加测报灯设备节点请求
export interface AddLeafNodeWithYbRequest {
  device_code: string;    // 源霸设备编码
  custom_name: string;    // 自定义名称
  position: string;       // 设备位置描述
  par_node_id: number;    // 父节点ID
  coordi: string;         // JSON格式坐标
}

// 添加测报灯设备节点响应
export interface AddLeafNodeWithYbResponse {
  leaf_id: string;
  device_id: string;
  device_code: string;
  custom_name: string;
  position: string;
  coordi: any;
}

// 类型定义（types.ts）
export interface YbDeviceDetail {
  device_id: string;
  device_code: string;
  device_name: string;
  custom_name: string;
  position: string;
  coordi: any;
  status: string;
  created_at: string;
  updated_at: string;
}

// 测报灯图片查询请求
export interface YbImagesQuery {
  xx_id: string;
  page_size: number;
  page_no: number;
}

// 测报灯图片响应项（与后端 /get_ybimages_by_id 对应）
export interface YbImageItem {
  imageid: string;           // UUID
  imgname: string;           // 文件名
  imgpath: string;           // 本地路径
  time: string;              // 拍摄时间
  photo_status: string;      // pending/completed/failed
  box_coords: string | any[] | null;  // JSON字符串或数组，识别框数据
  detection_status: string;  // pending/success/failed
}

// ==================== 标签统计接口类型（新增）====================

// 标签统计基础请求
export interface LabelStatsRequest {
  device_code: string;           // 设备编号
  start_time?: string;           // 开始时间 ISO格式，可选，默认7天前
  end_time?: string;             // 结束时间 ISO格式，可选，默认当前时间
}

// 标签统计响应项（折线图数据）
export interface LabelStatsItem {
  date: string;                  // 日期，如 "2025-01-19"
  class_name: string;            // 标签/类别名称，如 "moth", "larva"
  total: number;                 // 该日期该标签的总数
}

// 标签汇总请求
export interface LabelSummaryRequest {
  device_code: string;           // 设备编号
  days?: number;                 // 查询天数，默认7天，范围1-365
}

// 标签汇总响应（卡片统计）
export interface LabelSummaryResponse {
  [class_name: string]: number;  // 如 { "moth": 25, "larva": 10, "beetle": 5 }
  total: number;                 // 所有标签总和
  days: number;                  // 查询的天数
}

// 单标签趋势请求
export interface LabelTrendRequest {
  device_code: string;           // 设备编号
  class_name: string;            // 标签名称，如 "moth"
  days?: number;                 // 查询天数，默认30天
}

// 单标签趋势响应项
export interface LabelTrendItem {
  date: string;                  // 日期，如 "2025-01-19"
  count: number;                 // 该日期该标签的数量
}

// 多设备对比请求
export interface DeviceCompareRequest {
  device_codes: string[];        // 设备编号列表
  label: string;                 // 要比对的标签名称
  days?: number;                 // 查询天数，默认7天
}

// 设备对比响应项
export interface DeviceCompareItem {
  device_code: string;           // 设备编号
  device_type: string;           // 设备类型，如 "fe", "yb"
  device_name: string;           // 设备名称
  total: number;                 // 该设备该标签的总数
}

// 设备标签列表响应
export interface DeviceLabelsResponse {
  device_code: string;           // 设备编号
  labels: string[];              // 该设备的所有标签类型，如 ["moth", "larva"]
}


// 添加天牛设备节点（增加安装信息）
export interface AddLeafNodeWithTnRequest {
  device_code: string;
  device_name: string;
  par_node_id: number;
  coordi?: string;
  // 【新增】安装信息
  install_time?: string;        // ISO格式，如 "2025-01-19T10:00:00"
  installer?: string;           // 安装人员，如 "张三"
  install_location?: string;    // 安装地点，如 "江苏省南京市江宁区xx路"
  maintenance_date?: string;    // ISO格式，如 "2025-07-19T00:00:00"
}

// 添加飞鹅设备节点（增加安装信息）
export interface AddLeafNodeWithFeRequest {
  device_code: string;
  device_name: string;
  par_node_id: number;
  coordi?: string;
  // 【新增】安装信息
  install_time?: string;
  installer?: string;
  install_location?: string;
  maintenance_date?: string;
}

// 添加气象设备节点（增加安装信息）
export interface AddLeafNodeWithWtRequest {
  device_code: string;
  device_name: string;
  par_node_id: number;
  coordi?: string;
  // 【新增】安装信息
  install_time?: string;
  installer?: string;
  install_location?: string;
  maintenance_date?: string;
}

// 添加测报灯设备节点请求（增加安装信息）
export interface AddLeafNodeWithYbRequest {
  device_code: string;
  custom_name: string;
  position: string;
  par_node_id: number;
  coordi: string;
  // 【新增】安装信息（可选，因为 position 已经包含位置信息）
  install_time?: string;
  installer?: string;
  install_location?: string;    // 如果不传，后端默认使用 position
  maintenance_date?: string;
}

// 【新增】设备安装信息查询响应（可选，如果你需要查询接口）
export interface DeviceInstallationInfo {
  install_time?: string;
  installer?: string;
  install_location?: string;
  maintenance_date?: string;
  created_at?: string;
  updated_at?: string;
}

// 【可选】扩展设备详情响应，包含安装信息
export interface YbDeviceDetail {
  device_id: string;
  device_code: string;
  device_name: string;
  custom_name: string;
  position: string;
  coordi: any;
  status: string;
  created_at: string;
  updated_at: string;
  installation_info?: DeviceInstallationInfo;  // 【新增】
}