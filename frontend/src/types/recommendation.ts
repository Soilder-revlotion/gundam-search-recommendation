// 推荐相关类型
import type { Product } from './product'

export interface RecommendationItem {
  product: Product
  score: number
  strategy: string
  explanation: string
}

export interface RecommendationResponse {
  recommendations: RecommendationItem[]
  total: number
  empty_reason?: string
}

export interface DataStatus {
  user_products: number
  user_products_needed: number
  total_products: number
  total_products_needed: number
  total_users: number
  total_users_needed: number
  tagged_products: number
  untagged_products: number
  tags_ready: boolean
  search_ready: boolean
  series_ready: boolean
  hybrid_ready: boolean
}
