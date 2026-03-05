// src/stores/user.ts
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { adminDeviceAPI } from '@/api/adminDevice'

export interface UserInfo {
  id: string
  name: string
  authority: string  // "1"=超级管理员, 其他=普通用户对应的map_node_id
  map_node_id?: number
}

export const useUserStore = defineStore('user', () => {
  // State
  const userInfo = ref<UserInfo | null>(null)
  const token = ref<string>(localStorage.getItem('token') || '')
  const isLoggedIn = ref<boolean>(!!token.value)

  // Getters
  const isAdmin = computed(() => userInfo.value?.authority === '1')
  
  // 获取用户所在节点ID（如果是普通用户）
  const userNodeId = computed(() => {
    if (!userInfo.value || userInfo.value.authority === '1') return null
    return parseInt(userInfo.value.authority)
  })

  // Actions
  const setToken = (newToken: string) => {
    token.value = newToken
    localStorage.setItem('token', newToken)
    isLoggedIn.value = true
  }

  const setUserInfo = (info: UserInfo) => {
    userInfo.value = info
  }

  // 验证token并获取用户信息
  const fetchUserInfo = async () => {
    if (!token.value) return false
    try {
      // 使用已有的验证接口，或者你可以专门写一个 /me 接口
      const res = await adminDeviceAPI.verifyToken()
      if (res.code === 0) {
        // 假设 verifyToken 返回用户信息，或者你需要从响应头/其他接口获取
        // 这里根据你的实际接口调整
        return true
      }
      return false
    } catch (error) {
      clearUser()
      return false
    }
  }

  const clearUser = () => {
    userInfo.value = null
    token.value = ''
    localStorage.removeItem('token')
    isLoggedIn.value = false
  }

  // 检查是否有权限管理某个节点（用于发布公告时的权限控制）
  const canManageNode = (targetNodeId: number | null): boolean => {
    if (!userInfo.value) return false
    // 超级管理员可以管理所有
    if (userInfo.value.authority === '1') return true
    // 普通用户只能管理自己的节点（或实现更复杂的父子节点检查）
    if (targetNodeId === null) return false // 普通用户不能发全局公告
    return userInfo.value.authority === targetNodeId.toString()
  }

  return {
    userInfo,
    token,
    isLoggedIn,
    isAdmin,
    userNodeId,
    setToken,
    setUserInfo,
    fetchUserInfo,
    clearUser,
    canManageNode
  }
})