import { api } from '@/lib/api'

// 统一响应格式
export interface ApiResponse<T = unknown> {
  code: number
  message: string
  data: T
}

// 响应码定义
export const ResponseCode = {
  SUCCESS: 200,
  CREATED: 201,
  BAD_REQUEST: 400,
  UNAUTHORIZED: 401,
  FORBIDDEN: 403,
  NOT_FOUND: 404,
  INTERNAL_ERROR: 500,
} as const

// 用户类型定义
export interface User {
  id: number
  username: string
  email: string
  phone?: string
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface UserListData {
  items: User[]
  total: number
}

export interface CreateUserInput {
  username: string
  email: string
  password: string
  phone?: string
}

export interface UpdateUserInput {
  username?: string
  email?: string
  phone?: string
  is_active?: boolean
}

// API 函数
export const userApi = {
  // 获取用户列表
  getUsers: async (skip = 0, limit = 100): Promise<UserListData> => {
    const response = await api.get<ApiResponse<UserListData>>(`/users?skip=${skip}&limit=${limit}`)
    return response.data.data
  },

  // 获取单个用户
  getUser: async (id: number): Promise<User> => {
    const response = await api.get<ApiResponse<User>>(`/users/${id}`)
    return response.data.data
  },

  // 创建用户
  createUser: async (data: CreateUserInput): Promise<User> => {
    const response = await api.post<ApiResponse<User>>('/users', data)
    return response.data.data
  },

  // 更新用户
  updateUser: async (id: number, data: UpdateUserInput): Promise<User> => {
    const response = await api.patch<ApiResponse<User>>(`/users/${id}`, data)
    return response.data.data
  },

  // 删除用户
  deleteUser: async (id: number): Promise<void> => {
    await api.delete<ApiResponse<null>>(`/users/${id}`)
  },
}