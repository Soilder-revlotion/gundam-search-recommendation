import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi } from '@/api/auth'
import type { User } from '@/types/user'
import router from '@/router'

export const useAuthStore = defineStore('auth', () => {
  // 状态
  const user = ref<User | null>(null)
  const token = ref<string>(localStorage.getItem('token') || '')

  // 计算属性
  const isAuthenticated = computed(() => !!token.value)
  const isAdmin = computed(() => user.value?.role === 'admin')

  // 方法
  async function login(username: string, password: string) {
    const response = await authApi.login({ username, password })
    const data = response.data
    
    user.value = {
      user_id: data.user_id,
      username: data.username,
      role: data.role,
    }
    token.value = data.token
    localStorage.setItem('token', data.token)
    
    return data
  }

  async function register(username: string, password: string) {
    const response = await authApi.register({ username, password })
    const data = response.data
    
    user.value = {
      user_id: data.user_id,
      username: data.username,
      role: data.role,
    }
    token.value = data.token
    localStorage.setItem('token', data.token)
    
    return data
  }

  async function fetchUser() {
    if (!token.value) return
    
    try {
      const response = await authApi.me()
      user.value = response.data
    } catch (error) {
      logout()
    }
  }

  function logout() {
    user.value = null
    token.value = ''
    localStorage.removeItem('token')
    router.push('/login')
  }

  return {
    user,
    token,
    isAuthenticated,
    isAdmin,
    login,
    register,
    fetchUser,
    logout,
  }
})
