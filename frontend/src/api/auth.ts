import client from './client'
import type { LoginRequest, RegisterRequest, TokenResponse, User } from '@/types/user'

export const authApi = {
  // 登录
  login(data: LoginRequest) {
    return client.post<TokenResponse>('/auth/login', data)
  },

  // 注册
  register(data: RegisterRequest) {
    return client.post<TokenResponse>('/auth/register', data)
  },

  // 获取当前用户信息
  me() {
    return client.get<User>('/auth/me')
  },
}
