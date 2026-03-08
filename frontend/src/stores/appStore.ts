import { create } from 'zustand'

interface AppState {
  // 主题
  theme: 'light' | 'dark'
  toggleTheme: () => void

  // 侧边栏
  sidebarOpen: boolean
  setSidebarOpen: (open: boolean) => void

  // 用户信息
  user: null | { id: number; username: string; email: string }
  setUser: (user: null | { id: number; username: string; email: string }) => void
}

export const useAppStore = create<AppState>((set) => ({
  theme: 'light',
  toggleTheme: () => set((state) => ({ theme: state.theme === 'light' ? 'dark' : 'light' })),

  sidebarOpen: true,
  setSidebarOpen: (open) => set({ sidebarOpen: open }),

  user: null,
  setUser: (user) => set({ user }),
}))