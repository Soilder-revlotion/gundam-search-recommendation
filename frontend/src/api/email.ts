// 邮件推送相关API
import client from './client'

export interface EmailSettings {
  email: string
  email_enabled: boolean
}

export interface EmailHistoryItem {
  notification_id: number
  task_id: string
  keyword: string
  platform: string
  recommended_count: number
  product_urls: string[]
  email_to: string
  status: string
  error_message: string
  sent_at: string | null
  created_at: string
}

export interface EmailHistoryResponse {
  items: EmailHistoryItem[]
  total: number
}

export interface EmailConfig {
  smtp_host: string
  smtp_port: number
  sender_email: string
  sender_name: string
  is_active: boolean
}

export interface EmailConfigRequest {
  smtp_host: string
  smtp_port: number
  sender_email: string
  sender_password: string
  sender_name: string
}

export interface MessageResponse {
  success: boolean
  message: string
}

export const emailApi = {
  // 获取用户邮箱设置
  getSettings: () => client.get<EmailSettings>('/email/settings'),

  // 更新用户邮箱设置
  updateSettings: (data: EmailSettings) =>
    client.put<MessageResponse>('/email/settings', data),

  // 发送测试邮件
  sendTestEmail: (email: string) =>
    client.post<MessageResponse>('/email/test', { email }),

  // 获取推送历史
  getHistory: (page = 1, size = 20) =>
    client.get<EmailHistoryResponse>('/email/history', { params: { page, size } }),

  // 获取SMTP配置（管理员）
  getConfig: () => client.get<EmailConfig | null>('/email/config'),

  // 更新SMTP配置（管理员）
  updateConfig: (data: EmailConfigRequest) =>
    client.post<MessageResponse>('/email/config', data),
}
