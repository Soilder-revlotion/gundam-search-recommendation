import { defineStore } from 'pinia'
import { ref } from 'vue'
import { searchApi } from '@/api/search'
import type { SearchTask, SearchHistoryItem } from '@/types/search'

export const useSearchStore = defineStore('search', () => {
  // 状态
  const currentTaskId = ref<string>('')
  const taskStatus = ref<SearchTask | null>(null)
  const searchHistory = ref<SearchHistoryItem[]>([])
  const keywords = ref<string[]>([])
  const isSearching = ref(false)
  const logs = ref<string[]>([])

  // 轮询定时器
  let pollTimer: number | null = null

  // 启动搜索
  async function startSearch(keyword: string, platform: 'xianyu' | 'taobao') {
    const response = await searchApi.start({ keyword, platform })
    currentTaskId.value = response.data.task_id
    taskStatus.value = response.data
    isSearching.value = true
    logs.value = []
    
    // 开始轮询状态
    startPolling()
    
    return response.data
  }

  // 开始轮询
  function startPolling() {
    if (pollTimer) {
      clearInterval(pollTimer)
    }
    
    pollTimer = window.setInterval(async () => {
      if (!currentTaskId.value) {
        stopPolling()
        return
      }
      
      try {
        const response = await searchApi.getStatus(currentTaskId.value)
        taskStatus.value = response.data
        
        // 获取日志
        const logsResponse = await searchApi.getLogs(currentTaskId.value)
        logs.value = logsResponse.data.logs
        
        // 如果任务完成或失败，停止轮询
        if (['completed', 'failed', 'need_login'].includes(response.data.status)) {
          stopPolling()
          isSearching.value = false
        }
      } catch (error) {
        console.error('轮询任务状态失败:', error)
      }
    }, 2000)
  }

  // 停止轮询
  function stopPolling() {
    if (pollTimer) {
      clearInterval(pollTimer)
      pollTimer = null
    }
  }

  // 获取搜索历史
  async function fetchSearchHistory() {
    const response = await searchApi.getHistory()
    searchHistory.value = response.data.history
  }

  // 获取历史关键词
  async function fetchKeywords() {
    const response = await searchApi.getKeywords()
    keywords.value = response.data.keywords
  }

  // 重置状态
  function reset() {
    stopPolling()
    currentTaskId.value = ''
    taskStatus.value = null
    isSearching.value = false
    logs.value = []
  }

  return {
    currentTaskId,
    taskStatus,
    searchHistory,
    keywords,
    isSearching,
    logs,
    startSearch,
    startPolling,
    stopPolling,
    fetchSearchHistory,
    fetchKeywords,
    reset,
  }
})
