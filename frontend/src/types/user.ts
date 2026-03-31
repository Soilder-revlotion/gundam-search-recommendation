// 用户相关类型
export interface User {
  user_id: number
  username: string
  role: string
  created_at?: string
}

export interface LoginRequest {
  username: string
  password: string
}

export interface RegisterRequest {
  username: string
  password: string
}

export interface TokenResponse {
  user_id: number
  username: string
  role: string
  token: string
}
