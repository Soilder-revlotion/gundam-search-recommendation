import client from './client'
import type { RecommendationResponse, DataStatus } from '@/types/recommendation'

export const recommendationsApi = {
  // 获取推荐列表
  getRecommendations(strategy: 'tags' | 'search' | 'series' | 'hybrid' = 'hybrid') {
    return client.get<RecommendationResponse>('/recommendations', { params: { strategy } })
  },

  // 获取数据积累状态
  getStatus() {
    return client.get<DataStatus>('/recommendations/status')
  },

  // 补打标签
  retagProducts() {
    return client.post<{ message: string; count: number }>('/recommendations/retag')
  },
}
