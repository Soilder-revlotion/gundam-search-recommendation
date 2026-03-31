import client from './client'
import type { ProductListResponse, Product } from '@/types/product'

export const productsApi = {
  // 获取商品列表
  getProducts(params?: { limit?: number; offset?: number; platform?: string }) {
    return client.get<ProductListResponse>('/products', { params })
  },

  // 获取推荐商品
  getRecommended(limit?: number) {
    return client.get<ProductListResponse>('/products/recommended', { params: { limit } })
  },

  // 获取商品详情
  getProduct(productId: number) {
    return client.get<Product>(`/products/${productId}`)
  },
}
