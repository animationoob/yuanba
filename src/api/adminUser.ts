// 值导入
import { apiClient } from './adminDevice';
// 类型导入
import type { ApiResponse, CreateUserRequest, CreateUserResponse } from './types';

// 用户列表项（新增）
export interface GetUsersListResponse {
  id: string;
  name: string;           
  mapname: string;       
}

// 更新用户节点请求（新增）
export interface UpdateUserNodeRequest {
  user_id: string;
  map_node_id: number;
}

export const adminUserAPI = {
  /**
   * 超级管理员创建用户（你原来的）
   */
// 在 adminUser.ts 中
async createUser(data: CreateUserRequest): Promise<ApiResponse<CreateUserResponse>> {
  const response = await apiClient.post('/admin_user/users', data);
  
  // 如果后端直接返回数据（201状态码），手动包装成统一格式
  if (response.data && !response.data.code) {
    return {
      code: 0,  // 假设201就是成功
      msg: '用户创建成功',
      data: response.data
    };
  }
  
  return response.data;
},

  /**
   * 获取用户列表（新增 - 调用后端的 /users_list）
   */
  async getUsersList(): Promise<ApiResponse<GetUsersListResponse[]>> {
    const response = await apiClient.get('/admin_user/users_list');
    
    // 如果后端直接返回数组，手动包装成统一格式
    if (Array.isArray(response.data)) {
      return {
        code: 0,
        msg: 'ok',
        data: response.data
      };
    }
    
    return response.data;
  },
    /**
   * 更新用户的地图节点（新增 - 调用后端的 /users/update_node）
   */
    async updateUserNode(data: UpdateUserNodeRequest): Promise<ApiResponse> {
      const response = await apiClient.post('/admin_user/users/update_node', data);
      return response.data;
    },
      /**
   * 【新增】删除用户（超级管理员权限）
   * 注意：无法删除 authority="1" 的超级管理员
   */
    async deleteUser(userId: string): Promise<ApiResponse> {
      const response = await apiClient.delete(`/admin_user/users/${userId}`);
      return response.data;
    },
    async getAnnouncements(params?: { page?: number; page_size?: number; unread_only?: boolean }): Promise<ApiResponse<{
      items: any[];
      total: number;
      unread_count: number;
    }>> {
      const query = new URLSearchParams();
      if (params?.page) query.append('page', params.page.toString());
      if (params?.page_size) query.append('page_size', params.page_size.toString());
      if (params?.unread_only) query.append('unread_only', 'true');
      
      const response = await apiClient.get(`/admin_user/announcements?${query.toString()}`);
      return response.data;
    },
    
    async getAnnouncementDetail(id: string): Promise<ApiResponse<any>> {
      const response = await apiClient.get(`/admin_user/announcements/${id}`);
      return response.data;
    },
    
    async createAnnouncement(data: {
      title: string;
      content: string;
      target_node_id?: number | null;
      priority?: string;
      expires_at?: string | null;
    }): Promise<ApiResponse<any>> {
      const response = await apiClient.post('/admin_user/announcements', data);
      return response.data;
    },
    
    async getUnreadAnnouncementCount(): Promise<ApiResponse<{ count: number }>> {
      const response = await apiClient.get('/admin_user/announcements/unread/count');
      return response.data;
    },
    
    async markAnnouncementRead(id: string): Promise<ApiResponse<any>> {
      const response = await apiClient.post(`/admin_user/announcements/${id}/read`);
      return response.data;
    },
    async updateUserPassword(userId: string, newPassword: string): Promise<ApiResponse<any>> {
      const response = await apiClient.post('/admin_user/users/update_password', {
        user_id: userId,
        password: newPassword
      });
      return response.data;
    },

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
        `/admin_user/get_users_by_node?map_node_id=${mapNodeId}&include_children=${includeChildren}`
      );
      return response.data;
    },
  };

  export default adminUserAPI;