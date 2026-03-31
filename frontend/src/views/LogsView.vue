<template>
  <div class="logs-view">
    <div class="logs-header">
      <div class="header-left">
        <el-icon><Monitor /></el-icon>
        <span>运行日志</span>
        <el-tag v-if="searchStore.isSearching" type="success" size="small" effect="dark">
          运行中
        </el-tag>
        <el-tag v-else type="info" size="small">
          {{ logs.length }} 条记录
        </el-tag>
      </div>
      <div class="header-right">
        <el-button size="small" @click="toggleAutoScroll">
          <el-icon><component :is="autoScroll ? 'VideoPause' : 'VideoPlay'" /></el-icon>
          {{ autoScroll ? '暂停滚动' : '自动滚动' }}
        </el-button>
        <el-button size="small" type="danger" @click="clearLogs">
          <el-icon><Delete /></el-icon>
          清空日志
        </el-button>
        <el-button size="small" type="primary" @click="refreshLogs">
          <el-icon><Refresh /></el-icon>
          刷新
        </el-button>
      </div>
    </div>

    <div class="logs-terminal" ref="terminalRef">
      <div v-if="logs.length === 0" class="logs-empty">
        <el-icon><DocumentCopy /></el-icon>
        <p>暂无日志记录</p>
        <p class="hint">开始搜索后，日志将在这里实时显示</p>
      </div>
      
      <div v-else class="logs-content">
        <div 
          v-for="(log, index) in logs" 
          :key="index"
          class="log-line"
          :class="getLogClass(log)"
        >
          <span class="log-index">[{{ String(index + 1).padStart(3, '0') }}]</span>
          <span class="log-text">{{ log }}</span>
        </div>
      </div>
    </div>

    <!-- 任务状态 -->
    <div v-if="searchStore.taskStatus" class="task-status">
      <el-descriptions :column="4" border size="small">
        <el-descriptions-item label="任务ID">
          {{ searchStore.taskStatus.task_id }}
        </el-descriptions-item>
        <el-descriptions-item label="关键词">
          {{ searchStore.taskStatus.keyword }}
        </el-descriptions-item>
        <el-descriptions-item label="平台">
          {{ searchStore.taskStatus.platform === 'xianyu' ? '闲鱼' : '淘宝' }}
        </el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getStatusType(searchStore.taskStatus.status)" size="small">
            {{ getStatusText(searchStore.taskStatus.status) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="进度">
          <el-progress 
            :percentage="searchStore.taskStatus.progress" 
            :stroke-width="12"
            style="width: 100px"
          />
        </el-descriptions-item>
        <el-descriptions-item label="已分析">
          {{ searchStore.taskStatus.analyzed_count }} / {{ searchStore.taskStatus.total_products }}
        </el-descriptions-item>
        <el-descriptions-item label="推荐数">
          {{ searchStore.taskStatus.recommended_count }}
        </el-descriptions-item>
        <el-descriptions-item label="开始时间">
          {{ searchStore.taskStatus.created_at || '-' }}
        </el-descriptions-item>
      </el-descriptions>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, nextTick, onMounted, onUnmounted } from 'vue'
import { Monitor, Delete, Refresh, DocumentCopy, VideoPause, VideoPlay } from '@element-plus/icons-vue'
import { useSearchStore } from '@/stores/search'

const searchStore = useSearchStore()
const terminalRef = ref<HTMLElement | null>(null)
const autoScroll = ref(true)

const logs = computed(() => searchStore.logs)

const getLogClass = (log: string) => {
  if (log.includes('[ERROR]')) return 'error'
  if (log.includes('[WARN]')) return 'warn'
  if (log.includes('[OK]')) return 'success'
  if (log.includes('[DONE]')) return 'success'
  if (log.includes('[SKIP]')) return 'skip'
  return ''
}

const getStatusType = (status: string) => {
  switch (status) {
    case 'running': return 'primary'
    case 'completed': return 'success'
    case 'failed': return 'danger'
    case 'need_login': return 'warning'
    default: return 'info'
  }
}

const getStatusText = (status: string) => {
  switch (status) {
    case 'pending': return '等待中'
    case 'running': return '运行中'
    case 'completed': return '已完成'
    case 'failed': return '失败'
    case 'need_login': return '需要登录'
    default: return status
  }
}

const scrollToBottom = () => {
  if (autoScroll.value && terminalRef.value) {
    terminalRef.value.scrollTop = terminalRef.value.scrollHeight
  }
}

const toggleAutoScroll = () => {
  autoScroll.value = !autoScroll.value
  if (autoScroll.value) {
    scrollToBottom()
  }
}

const clearLogs = () => {
  searchStore.logs.splice(0)
}

const refreshLogs = async () => {
  if (searchStore.currentTaskId) {
    const { searchApi } = await import('@/api/search')
    const response = await searchApi.getLogs(searchStore.currentTaskId)
    searchStore.logs.splice(0, searchStore.logs.length, ...response.data.logs)
  }
}

watch(logs, () => {
  nextTick(scrollToBottom)
}, { deep: true })

onMounted(() => {
  scrollToBottom()
})
</script>

<style scoped>
.logs-view {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.logs-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: #1e293b;
  border-radius: 8px 8px 0 0;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 10px;
  color: white;
  font-weight: 600;
}

.header-left .el-icon {
  font-size: 18px;
}

.header-right {
  display: flex;
  gap: 8px;
}

.logs-terminal {
  flex: 1;
  background: #0f172a;
  padding: 16px;
  overflow-y: auto;
  font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
  font-size: 13px;
  line-height: 1.6;
  border-radius: 0 0 8px 8px;
  min-height: 400px;
}

.logs-empty {
  height: 100%;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  color: #64748b;
}

.logs-empty .el-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.logs-empty p {
  margin: 4px 0;
}

.logs-empty .hint {
  font-size: 12px;
  color: #475569;
}

.logs-content {
  color: #22c55e;
}

.log-line {
  padding: 2px 0;
  white-space: pre-wrap;
  word-break: break-all;
}

.log-index {
  color: #64748b;
  margin-right: 8px;
}

.log-line.error { color: #ef4444; }
.log-line.warn { color: #f59e0b; }
.log-line.success { color: #10b981; }
.log-line.skip { color: #94a3b8; }

.task-status {
  margin-top: 16px;
  background: white;
  border-radius: 8px;
  padding: 16px;
}
</style>
