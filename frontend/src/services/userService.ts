import { api } from '@/lib/api'

// 类型定义
export interface User {
  id: number
  username: string
  email: string
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface CreateUserInput {
  username: string
  email: string
  password: string
}

export interface UpdateUserInput {
  username?: string
  email?: string
  is_active?: boolean
}

// API 函数
export const userApi = {
  // 获取用户列表
  getUsers: async (skip = 0, limit = 100): Promise<User[]> => {
    const response = await api.get<User[]>(`/users?skip=${skip}&limit=${limit}`)
    return response.data
  },

  // 获取单个用户
  getUser: async (id: number): Promise<User> => {
    const response = await api.get<User>(`/users/${id}`)
    return response.data
  },

  // 创建用户
  createUser: async (data: CreateUserInput): Promise<User> => {
    const response = await api.post<User>('/users', data)
    return response.data
  },

  // 更新用户
  updateUser: async (id: number, data: UpdateUserInput): Promise<User> => {
    const response = await api.patch<User>(`/users/${id}`, data)
    return response.data
  },

  // 删除用户
  deleteUser: async (id: number): Promise<void> => {
    await api.delete(`/users/${id}`)
  },
}