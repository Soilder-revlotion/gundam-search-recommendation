<template>
  <div class="results-view">
    <!-- 筛选工具栏 -->
    <div class="toolbar">
      <div class="toolbar-left">
        <el-radio-group v-model="filterPlatform" @change="fetchProducts">
          <el-radio-button label="">全部</el-radio-button>
          <el-radio-button label="xianyu">闲鱼</el-radio-button>
          <el-radio-button label="taobao">淘宝</el-radio-button>
        </el-radio-group>
        
        <el-checkbox v-model="onlyRecommended" @change="fetchProducts">
          仅显示推荐
        </el-checkbox>

        <el-divider direction="vertical" />

        <span class="sort-label">价格排序:</span>
        <el-radio-group v-model="priceSort" @change="sortProducts" size="small">
          <el-radio-button label="">默认</el-radio-button>
          <el-radio-button label="asc">
            <el-icon><SortUp /></el-icon> 低到高
          </el-radio-button>
          <el-radio-button label="desc">
            <el-icon><SortDown /></el-icon> 高到低
          </el-radio-button>
        </el-radio-group>
      </div>
      
      <div class="toolbar-right">
        <el-button type="primary" @click="fetchProducts" :loading="loading">
          <el-icon><Refresh /></el-icon>
          刷新
        </el-button>
      </div>
    </div>

    <!-- 商品卡片列表 -->
    <div v-if="products.length > 0" class="products-grid">
      <div 
        v-for="product in products" 
        :key="product.product_id"
        class="product-card"
        @click="openProduct(product.url)"
      >
        <!-- 商品图片 -->
        <div class="card-image" v-if="product.image_path">
          <img :src="getImageUrl(product.image_path)" :alt="product.title" @error="handleImageError" />
        </div>
        <div class="card-image placeholder" v-else>
          <el-icon size="48"><Picture /></el-icon>
          <span>暂无图片</span>
        </div>

        <div class="card-body">
          <!-- 价格 -->
          <div class="card-price" v-if="product.price > 0">
            <span class="price-symbol">¥</span>
            <span class="price-value">{{ product.price }}</span>
          </div>

          <!-- AI推荐理由 -->
          <div v-if="product.reason" class="card-reason">
            <span>{{ product.reason }}</span>
          </div>

          <!-- 标签 -->
          <div class="card-tags">
            <el-tag v-if="product.tags_grade" size="small" type="primary">
              {{ product.tags_grade }}
            </el-tag>
            <el-tag size="small" :type="product.platform === 'xianyu' ? 'warning' : 'danger'">
              {{ product.platform === 'xianyu' ? '闲鱼' : '淘宝' }}
            </el-tag>
            <el-tag 
              v-if="product.is_recommended !== undefined"
              :type="product.is_recommended ? 'success' : 'info'"
              size="small"
            >
              {{ product.is_recommended ? '推荐' : '不推荐' }}
            </el-tag>
          </div>
        </div>
      </div>
    </div>

    <!-- 空状态 -->
    <el-empty v-else-if="!loading" description="暂无商品数据，请先搜索">
      <el-button type="primary" @click="$router.push('/search')">
        去搜索
      </el-button>
    </el-empty>

    <!-- 加载状态 -->
    <div v-if="loading" class="loading-container">
      <el-skeleton :rows="5" animated />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Refresh, ChatLineRound, Right, Picture, SortUp, SortDown } from '@element-plus/icons-vue'
import { productsApi } from '@/api/products'
import type { Product } from '@/types/product'

const loading = ref(false)
const products = ref<Product[]>([])
const filterPlatform = ref('')
const onlyRecommended = ref(false)
const priceSort = ref('')

const getImageUrl = (imagePath: string) => {
  // 如果是相对路径，添加 API 基础 URL
  if (imagePath.startsWith('/')) {
    return `http://localhost:8000${imagePath}`
  }
  return imagePath
}

const handleImageError = (e: Event) => {
  // 图片加载失败时隐藏图片
  const target = e.target as HTMLImageElement
  target.style.display = 'none'
}

const sortProducts = () => {
  if (priceSort.value === 'asc') {
    products.value.sort((a, b) => (a.price || 0) - (b.price || 0))
  } else if (priceSort.value === 'desc') {
    products.value.sort((a, b) => (b.price || 0) - (a.price || 0))
  }
}

const fetchProducts = async () => {
  loading.value = true
  try {
    let response
    if (onlyRecommended.value) {
      response = await productsApi.getRecommended(50)
    } else {
      response = await productsApi.getProducts({ 
        limit: 50,
        platform: filterPlatform.value || undefined
      })
    }
    products.value = response.data.products
    
    // 平台过滤
    if (filterPlatform.value && !onlyRecommended.value) {
      products.value = products.value.filter(p => p.platform === filterPlatform.value)
    }
    
    // 应用价格排序
    sortProducts()
  } catch (error: any) {
    console.error('获取商品失败:', error)
    ElMessage.error(error.response?.data?.detail || '获取商品失败')
  } finally {
    loading.value = false
  }
}

const openProduct = (url: string) => {
  window.open(url, '_blank')
}

onMounted(() => {
  fetchProducts()
})
</script>

<style scoped>
.results-view {
  max-width: 1400px;
  margin: 0 auto;
}

.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  padding: 16px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.toolbar-left {
  display: flex;
  align-items: center;
  gap: 20px;
  flex-wrap: wrap;
}

.sort-label {
  font-size: 14px;
  color: #64748b;
}

.products-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 20px;
}

.product-card {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  cursor: pointer;
  transition: all 0.3s;
  border: 2px solid transparent;
  overflow: hidden;
}

.product-card:hover {
  border-color: #667eea;
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(102, 126, 234, 0.2);
}

.card-image {
  width: 100%;
  height: 200px;
  overflow: hidden;
  background: #f8fafc;
}

.card-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.card-image.placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #cbd5e1;
  gap: 8px;
}

.card-image.placeholder span {
  font-size: 12px;
}

.card-body {
  padding: 16px;
}

/* 价格 */
.card-price {
  margin-bottom: 12px;
}

.card-price .price-symbol {
  font-size: 16px;
  color: #ef4444;
  font-weight: bold;
}

.card-price .price-value {
  font-size: 24px;
  color: #ef4444;
  font-weight: bold;
}

/* 推荐理由 */
.card-reason {
  padding: 10px 12px;
  background: #f8fafc;
  border-radius: 8px;
  font-size: 13px;
  color: #64748b;
  line-height: 1.6;
  margin-bottom: 12px;
}

/* 标签 */
.card-tags {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.loading-container {
  padding: 40px;
  background: white;
  border-radius: 12px;
}
</style>
