<template>
  <div class="recommend-view">
    <!-- 数据积累状态 -->
    <el-card class="status-card" shadow="never">
      <template #header>
        <div class="card-header">
          <el-icon><DataAnalysis /></el-icon>
          <span>数据积累状态</span>
        </div>
      </template>
      
      <div class="status-grid" v-if="dataStatus">
        <div class="status-item">
          <div class="status-label">
            <el-icon :class="dataStatus.tags_ready ? 'success' : 'warning'">
              <component :is="dataStatus.tags_ready ? 'CircleCheck' : 'Warning'" />
            </el-icon>
            您的推荐商品
          </div>
          <el-progress 
            :percentage="Math.min(100, dataStatus.user_products / dataStatus.user_products_needed * 100)"
            :status="dataStatus.tags_ready ? 'success' : ''"
          />
          <span class="status-value">{{ dataStatus.user_products }} / {{ dataStatus.user_products_needed }}</span>
        </div>
        
        <div class="status-item">
          <div class="status-label">
            <el-icon :class="dataStatus.search_ready ? 'success' : 'warning'">
              <component :is="dataStatus.search_ready ? 'CircleCheck' : 'Warning'" />
            </el-icon>
            系统用户数
          </div>
          <el-progress 
            :percentage="Math.min(100, dataStatus.total_users / dataStatus.total_users_needed * 100)"
            :status="dataStatus.search_ready ? 'success' : ''"
          />
          <span class="status-value">{{ dataStatus.total_users }} / {{ dataStatus.total_users_needed }}</span>
        </div>
        
        <div class="status-item">
          <div class="status-label">
            <el-icon :class="dataStatus.hybrid_ready ? 'success' : 'warning'">
              <component :is="dataStatus.hybrid_ready ? 'CircleCheck' : 'Warning'" />
            </el-icon>
            数据库商品
          </div>
          <el-progress 
            :percentage="Math.min(100, dataStatus.total_products / dataStatus.total_products_needed * 100)"
            :status="dataStatus.hybrid_ready ? 'success' : ''"
          />
          <span class="status-value">{{ dataStatus.total_products }} / {{ dataStatus.total_products_needed }}</span>
        </div>
      </div>
      
      <!-- 标签状态提示 -->
      <div v-if="dataStatus && dataStatus.untagged_products > 0" class="tag-status">
        <el-alert
          :title="`有 ${dataStatus.untagged_products} 个商品缺少标签，推荐算法需要标签才能工作`"
          type="warning"
          :closable="false"
          show-icon
        >
          <template #default>
            <el-button 
              type="primary" 
              size="small" 
              :loading="retagging" 
              @click="handleRetag"
              style="margin-top: 8px"
            >
              {{ retagging ? '正在补打标签...' : '一键补打标签' }}
            </el-button>
          </template>
        </el-alert>
      </div>
      
      <el-skeleton v-else-if="!dataStatus" :rows="3" animated />
    </el-card>

    <!-- 推荐策略选择 -->
    <div class="strategy-cards">
      <div 
        v-for="strategy in strategies" 
        :key="strategy.key"
        class="strategy-card"
        :class="{ active: currentStrategy === strategy.key, disabled: !isStrategyReady(strategy.key) }"
        @click="selectStrategy(strategy.key)"
      >
        <el-icon class="strategy-icon"><component :is="strategy.icon" /></el-icon>
        <h3>{{ strategy.name }}</h3>
        <p>{{ strategy.description }}</p>
        <el-tag v-if="!isStrategyReady(strategy.key)" type="info" size="small">数据不足</el-tag>
      </div>
    </div>

    <!-- 推荐结果 -->
    <el-card v-if="recommendations.length > 0" class="results-card" shadow="never">
      <template #header>
        <div class="card-header">
          <el-icon><Star /></el-icon>
          <span>{{ currentStrategyName }}推荐结果</span>
          <el-tag type="success" size="small">{{ recommendations.length }} 个</el-tag>
        </div>
      </template>
      
      <div class="results-grid">
        <div 
          v-for="item in recommendations" 
          :key="item.product.product_id"
          class="product-card"
          @click="openProduct(item.product.url)"
        >
          <!-- 商品图片 -->
          <div class="card-image" v-if="item.product.image_path">
            <img :src="getImageUrl(item.product.image_path)" :alt="item.product.title" @error="handleImageError" />
          </div>
          <div class="card-image placeholder" v-else>
            <el-icon size="48"><Picture /></el-icon>
            <span>暂无图片</span>
          </div>

          <div class="card-body">
            <!-- 价格 -->
            <div class="card-price" v-if="item.product.price > 0">
              <span class="price-symbol">¥</span>
              <span class="price-value">{{ item.product.price }}</span>
            </div>

            <!-- 推荐理由 -->
            <div class="card-reason" v-if="item.explanation">
              <span>{{ item.explanation }}</span>
            </div>

            <!-- 标签 -->
            <div class="card-tags">
              <el-tag v-if="item.product.tags_grade" size="small" type="primary">
                {{ item.product.tags_grade }}
              </el-tag>
              <el-tag size="small" :type="item.product.platform === 'xianyu' ? 'warning' : 'danger'">
                {{ item.product.platform === 'xianyu' ? '闲鱼' : '淘宝' }}
              </el-tag>
            </div>
          </div>
        </div>
      </div>
    </el-card>
    
    <el-empty v-else-if="!loading" :description="emptyReason || '暂无推荐结果，请先搜索积累数据'" />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { DataAnalysis, Star, CircleCheck, Warning, Connection, Search, List, Grid, Picture, ChatLineRound, Right } from '@element-plus/icons-vue'
import { recommendationsApi } from '@/api/recommendations'
import type { DataStatus, RecommendationItem } from '@/types/recommendation'

const loading = ref(false)
const retagging = ref(false)
const dataStatus = ref<DataStatus | null>(null)
const currentStrategy = ref<string>('hybrid')
const recommendations = ref<RecommendationItem[]>([])
const emptyReason = ref<string>('')
const strategies = [
  { key: 'tags', name: '动漫渊源推荐', description: '同系列/同作品模型', icon: 'Connection' },
  { key: 'search', name: '搜索关联推荐', description: '别人也搜了这些', icon: 'Search' },
  { key: 'series', name: '系列推荐', description: '同机体其他版本', icon: 'List' },
  { key: 'hybrid', name: '综合推荐', description: '混合算法推荐', icon: 'Grid' },
]

const currentStrategyName = computed(() => {
  const s = strategies.find(s => s.key === currentStrategy.value)
  return s ? s.name : '推荐'
})

const isStrategyReady = (key: string) => {
  if (!dataStatus.value) return false
  switch (key) {
    case 'tags': return dataStatus.value.tags_ready
    case 'search': return dataStatus.value.search_ready
    case 'series': return dataStatus.value.series_ready
    case 'hybrid': return dataStatus.value.hybrid_ready
    default: return false
  }
}

const fetchDataStatus = async () => {
  try {
    const response = await recommendationsApi.getStatus()
    dataStatus.value = response.data
  } catch (error) {
    console.error('获取数据状态失败:', error)
  }
}

const selectStrategy = async (key: string) => {
  currentStrategy.value = key
  await fetchRecommendations()
}

const fetchRecommendations = async () => {
  loading.value = true
  try {
    const response = await recommendationsApi.getRecommendations(currentStrategy.value as any)
    recommendations.value = response.data.recommendations
    emptyReason.value = response.data.empty_reason || ''
    
    if (recommendations.value.length === 0 && emptyReason.value) {
      ElMessage.info(emptyReason.value)
    }
  } catch (error) {
    console.error('获取推荐失败:', error)
    ElMessage.error('获取推荐失败')
  } finally {
    loading.value = false
  }
}

const openProduct = (url: string) => {
  window.open(url, '_blank')
}

const getImageUrl = (imagePath: string) => {
  if (imagePath.startsWith('/')) {
    return `http://localhost:8000${imagePath}`
  }
  return imagePath
}

const handleImageError = (e: Event) => {
  const target = e.target as HTMLImageElement
  target.style.display = 'none'
}

const handleRetag = async () => {
  retagging.value = true
  try {
    const response = await recommendationsApi.retagProducts()
    ElMessage.success(`${response.data.message}，共 ${response.data.count} 个商品待处理`)
    // 等待一段时间后刷新状态（后台任务需要时间）
    setTimeout(async () => {
      await fetchDataStatus()
      await fetchRecommendations()
      retagging.value = false
      ElMessage.success('标签补全完成，推荐结果已刷新')
    }, response.data.count * 3000 + 2000)
  } catch (error) {
    console.error('补标签失败:', error)
    ElMessage.error('补标签请求失败')
    retagging.value = false
  }
}

onMounted(async () => {
  await fetchDataStatus()
  await fetchRecommendations()
})
</script>

<style scoped>
.recommend-view {
  max-width: 1200px;
  margin: 0 auto;
}

.status-card {
  margin-bottom: 24px;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
}

.status-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 24px;
}

.status-item {
  text-align: center;
}

.status-label {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  margin-bottom: 10px;
  color: #64748b;
  font-size: 14px;
}

.status-label .success { color: #10b981; }
.status-label .warning { color: #f59e0b; }

.tag-status {
  margin-top: 16px;
}

.status-value {
  display: block;
  margin-top: 8px;
  font-size: 14px;
  color: #475569;
}

/* 策略卡片 */
.strategy-cards {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}

.strategy-card {
  background: white;
  border: 2px solid #e2e8f0;
  border-radius: 12px;
  padding: 20px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s;
}

.strategy-card:hover:not(.disabled) {
  border-color: #667eea;
  transform: translateY(-2px);
}

.strategy-card.active {
  border-color: #667eea;
  background: linear-gradient(135deg, #667eea10 0%, #764ba210 100%);
}

.strategy-card.disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.strategy-icon {
  font-size: 32px;
  color: #667eea;
  margin-bottom: 12px;
}

.strategy-card h3 {
  font-size: 16px;
  color: #1e293b;
  margin-bottom: 6px;
}

.strategy-card p {
  font-size: 13px;
  color: #94a3b8;
  margin-bottom: 8px;
}

/* 结果卡片 */
.results-card {
  margin-bottom: 24px;
}

.results-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 20px;
}

.product-card {
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s;
  overflow: hidden;
}

.product-card:hover {
  border-color: #667eea;
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(102, 126, 234, 0.2);
}

/* 商品图片 */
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

/* 卡片内容区 */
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
}
</style>
