<template>
  <div class="search-view">
    <!-- 搜索状态：显示加载动画 -->
    <div v-if="searchStore.isSearching" class="loading-container">
      <div class="loading-animation">
        <div class="spinner"></div>
        <div class="loading-icon">G</div>
      </div>
      
      <h2 class="loading-title">正在分析商品...</h2>
      
      <div class="progress-info" v-if="searchStore.taskStatus">
        <el-progress 
          :percentage="searchStore.taskStatus.progress" 
          :stroke-width="10"
          :format="formatProgress"
          style="width: 300px"
        />
        <p class="progress-text">
          已分析 {{ searchStore.taskStatus.analyzed_count }} / {{ searchStore.taskStatus.total_products }} 个商品
        </p>
        <p class="progress-text">
          推荐 {{ searchStore.taskStatus.recommended_count }} 个
        </p>
      </div>
      
      <p class="loading-hint">
        运行需要时间，您可以查看
        <router-link to="/recommend">推荐系统</router-link>
        和
        <router-link to="/logs">运行日志</router-link>
      </p>
    </div>

    <!-- 默认状态：谷歌风格搜索界面 -->
    <div v-else class="search-container">
      <div class="search-logo">
        <div class="logo-icon">G</div>
        <h1>高达模型搜索</h1>
        <p class="subtitle">闲鱼 & 淘宝 智能分析推荐</p>
      </div>

      <div class="search-box-wrapper">
        <el-popover
          :visible="showKeywords && keywords.length > 0"
          placement="bottom"
          :width="500"
          :show-arrow="false"
        >
          <template #reference>
            <div class="search-box">
              <el-icon class="search-icon"><Search /></el-icon>
              <input
                v-model="keyword"
                type="text"
                class="search-input"
                placeholder="输入关键词，如：自由高达、命运高达、RG 牛高达"
                @focus="handleFocus"
                @blur="handleBlur"
                @keyup.enter="handleSearch('xianyu')"
              />
              <el-icon v-if="keyword" class="clear-icon" @click="keyword = ''"><Close /></el-icon>
            </div>
          </template>
          
          <div class="keywords-dropdown">
            <div class="keywords-header">
              <el-icon><Clock /></el-icon>
              <span>搜索历史</span>
            </div>
            <div 
              v-for="kw in keywords" 
              :key="kw" 
              class="keyword-item"
              @mousedown.prevent="selectKeyword(kw)"
            >
              <el-icon><Search /></el-icon>
              <span>{{ kw }}</span>
            </div>
          </div>
        </el-popover>
      </div>

      <div class="search-buttons">
        <el-button 
          type="primary" 
          size="large" 
          :loading="loading"
          @click="handleSearch('xianyu')"
        >
          <el-icon><Shop /></el-icon>
          搜索闲鱼
        </el-button>
        <el-button 
          type="warning" 
          size="large"
          :loading="loading"
          @click="handleSearch('taobao')"
        >
          <el-icon><ShoppingCart /></el-icon>
          搜索淘宝
        </el-button>
      </div>

      <div class="search-tips">
        <p>提示：每次搜索将分析商品并使用AI判断是否值得购买</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Search, Close, Clock, Shop, ShoppingCart } from '@element-plus/icons-vue'
import { useSearchStore } from '@/stores/search'

const searchStore = useSearchStore()

const keyword = ref('')
const loading = ref(false)
const showKeywords = ref(false)
const keywords = ref<string[]>([])

const formatProgress = (percentage: number) => {
  return `${percentage}%`
}

const handleFocus = async () => {
  showKeywords.value = true
  await searchStore.fetchKeywords()
  keywords.value = searchStore.keywords
}

const handleBlur = () => {
  setTimeout(() => {
    showKeywords.value = false
  }, 200)
}

const selectKeyword = (kw: string) => {
  keyword.value = kw
  showKeywords.value = false
}

const handleSearch = async (platform: 'xianyu' | 'taobao') => {
  if (!keyword.value.trim()) {
    ElMessage.warning('请输入搜索关键词')
    return
  }
  
  loading.value = true
  try {
    await searchStore.startSearch(keyword.value.trim(), platform)
    ElMessage.success(`已启动${platform === 'xianyu' ? '闲鱼' : '淘宝'}搜索任务`)
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '启动搜索失败')
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  // 如果有正在进行的任务，恢复状态
  if (searchStore.currentTaskId && searchStore.isSearching) {
    searchStore.startPolling()
  }
})
</script>

<style scoped>
.search-view {
  width: 100%;
  height: 100%;
  display: flex;
  justify-content: center;
  align-items: center;
}

/* 搜索界面 */
.search-container {
  text-align: center;
  max-width: 600px;
  width: 100%;
}

.search-logo {
  margin-bottom: 40px;
}

.search-logo .logo-icon {
  width: 80px;
  height: 80px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 16px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 40px;
  font-weight: bold;
  color: white;
  margin-bottom: 20px;
}

.search-logo h1 {
  font-size: 32px;
  color: #1e293b;
  margin-bottom: 8px;
}

.search-logo .subtitle {
  font-size: 14px;
  color: #64748b;
}

.search-box-wrapper {
  margin-bottom: 30px;
}

.search-box {
  display: flex;
  align-items: center;
  width: 100%;
  height: 50px;
  padding: 0 20px;
  background: white;
  border: 2px solid #e2e8f0;
  border-radius: 25px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  transition: all 0.3s;
}

.search-box:hover,
.search-box:focus-within {
  border-color: #667eea;
  box-shadow: 0 4px 16px rgba(102, 126, 234, 0.2);
}

.search-icon {
  font-size: 20px;
  color: #94a3b8;
  margin-right: 12px;
}

.search-input {
  flex: 1;
  height: 100%;
  border: none;
  outline: none;
  font-size: 16px;
  color: #1e293b;
}

.search-input::placeholder {
  color: #94a3b8;
}

.clear-icon {
  font-size: 18px;
  color: #94a3b8;
  cursor: pointer;
  padding: 4px;
  border-radius: 50%;
  transition: all 0.2s;
}

.clear-icon:hover {
  background: #f1f5f9;
  color: #64748b;
}

.keywords-dropdown {
  max-height: 300px;
  overflow-y: auto;
}

.keywords-header {
  display: flex;
  align-items: center;
  padding: 8px 12px;
  font-size: 12px;
  color: #94a3b8;
  border-bottom: 1px solid #f1f5f9;
}

.keywords-header .el-icon {
  margin-right: 6px;
}

.keyword-item {
  display: flex;
  align-items: center;
  padding: 10px 12px;
  cursor: pointer;
  transition: background-color 0.2s;
}

.keyword-item:hover {
  background: #f8fafc;
}

.keyword-item .el-icon {
  font-size: 14px;
  color: #94a3b8;
  margin-right: 10px;
}

.keyword-item span {
  color: #475569;
}

.search-buttons {
  display: flex;
  justify-content: center;
  gap: 16px;
  margin-bottom: 30px;
}

.search-buttons .el-button {
  padding: 12px 28px;
  font-size: 15px;
}

.search-tips {
  color: #94a3b8;
  font-size: 13px;
}

/* 加载动画 */
.loading-container {
  text-align: center;
}

.loading-animation {
  position: relative;
  width: 120px;
  height: 120px;
  margin: 0 auto 30px;
}

.spinner {
  position: absolute;
  width: 100%;
  height: 100%;
  border: 4px solid #f1f5f9;
  border-top-color: #667eea;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.loading-icon {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 60px;
  height: 60px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28px;
  font-weight: bold;
  color: white;
}

.loading-title {
  font-size: 24px;
  color: #1e293b;
  margin-bottom: 20px;
}

.progress-info {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 20px;
}

.progress-text {
  color: #64748b;
  font-size: 14px;
  margin-top: 10px;
}

.loading-hint {
  color: #94a3b8;
  font-size: 14px;
}

.loading-hint a {
  color: #667eea;
  text-decoration: none;
}

.loading-hint a:hover {
  text-decoration: underline;
}
</style>
