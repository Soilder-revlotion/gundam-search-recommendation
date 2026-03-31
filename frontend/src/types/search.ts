// 搜索相关类型
export interface SearchRequest {
  keyword: string
  platform: 'xianyu' | 'taobao'
}

export interface SearchTask {
  task_id: string
  status: 'pending' | 'running' | 'completed' | 'failed' | 'need_login'
  progress: number
  total_products: number
  analyzed_count: number
  recommended_count: number
  keyword: string
  platform: string
  created_at?: string
}

export interface SearchHistoryItem {
  keyword: string
  platform: string
  searched_at: string
}
