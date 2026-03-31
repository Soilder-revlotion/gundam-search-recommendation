// 商品相关类型
export interface Product {
  product_id: number
  url: string
  platform: string
  title: string
  price: number
  tags_series: string
  tags_model: string
  tags_type: string
  tags_grade: string
  appearance_score: number
  quality_score: number
  image_path?: string
  created_at?: string
  is_recommended?: boolean
  reason?: string
}

export interface ProductListResponse {
  products: Product[]
  total: number
}
