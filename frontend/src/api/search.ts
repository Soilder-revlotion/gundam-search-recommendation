import client from './client'
import type { SearchRequest, SearchTask, SearchHistoryItem } from '@/types/search'

export const searchApi = {
  // 启动搜索任务
  start(data: SearchRequest) {
    return client.post<SearchTask>('/search/start', data)
  },

  // 获取任务状态
  getStatus(taskId: string) {
    return client.get<SearchTask>(`/search/status/${taskId}`)
  },

  // 获取任务日志
  getLogs(taskId: string) {
    return client.get<{ logs: string[] }>(`/search/logs/${taskId}`)
  },

  // 获取搜索历史
  getHistory() {
    return client.get<{ history: SearchHistoryItem[] }>('/search/history')
  },

  // 获取历史关键词
  getKeywords() {
    return client.get<{ keywords: string[] }>('/search/keywords')
  },
}
