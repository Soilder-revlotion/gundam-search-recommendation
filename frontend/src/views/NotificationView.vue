<template>
  <div class="notification-view">
    <!-- 邮箱设置卡片 -->
    <el-card class="settings-card">
      <template #header>
        <div class="card-header">
          <el-icon><Message /></el-icon>
          <span>邮箱设置</span>
        </div>
      </template>
      
      <el-form :model="emailSettings" label-width="100px" class="settings-form">
        <el-form-item label="接收邮箱">
          <el-input
            v-model="emailSettings.email"
            placeholder="请输入接收推送的邮箱地址"
            clearable
          >
            <template #prefix>
              <el-icon><Message /></el-icon>
            </template>
          </el-input>
        </el-form-item>
        
        <el-form-item label="启用推送">
          <el-switch
            v-model="emailSettings.email_enabled"
            active-text="开启"
            inactive-text="关闭"
          />
          <span class="switch-tip">开启后，搜索完成时会自动发送推荐商品邮件</span>
        </el-form-item>
        
        <el-form-item>
          <el-button type="primary" @click="saveSettings" :loading="saving">
            <el-icon><Check /></el-icon>
            保存设置
          </el-button>
          <el-button @click="sendTestEmail" :loading="testing" :disabled="!emailSettings.email">
            <el-icon><Promotion /></el-icon>
            发送测试邮件
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- SMTP配置卡片（仅管理员可见） -->
    <el-card class="smtp-card" v-if="isAdmin">
      <template #header>
        <div class="card-header">
          <el-icon><Setting /></el-icon>
          <span>SMTP配置（管理员）</span>
        </div>
      </template>
      
      <el-form :model="smtpConfig" label-width="120px" class="smtp-form">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="SMTP服务器">
              <el-input v-model="smtpConfig.smtp_host" placeholder="smtp.qq.com" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="端口">
              <el-input-number v-model="smtpConfig.smtp_port" :min="1" :max="65535" />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="发件人邮箱">
              <el-input v-model="smtpConfig.sender_email" placeholder="your@qq.com" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="授权码">
              <el-input 
                v-model="smtpConfig.sender_password" 
                type="password" 
                placeholder="QQ邮箱授权码"
                show-password
              />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-form-item label="发件人名称">
          <el-input v-model="smtpConfig.sender_name" placeholder="高达模型搜索系统" />
        </el-form-item>
        
        <el-form-item>
          <el-button type="primary" @click="saveSmtpConfig" :loading="savingSmtp">
            保存SMTP配置
          </el-button>
        </el-form-item>
      </el-form>
      
      <el-alert type="info" :closable="false" class="smtp-tip">
        <template #title>
          <strong>QQ邮箱配置说明：</strong>
        </template>
        <ol style="margin: 8px 0 0; padding-left: 20px;">
          <li>登录QQ邮箱 → 设置 → 账户</li>
          <li>找到"POP3/IMAP/SMTP/Exchange/CardDAV/CalDAV服务"</li>
          <li>开启SMTP服务，获取授权码</li>
          <li>授权码不是QQ密码，是16位独立密码</li>
        </ol>
      </el-alert>
    </el-card>

    <!-- 推送历史卡片 -->
    <el-card class="history-card">
      <template #header>
        <div class="card-header">
          <el-icon><Clock /></el-icon>
          <span>推送历史</span>
          <el-button 
            type="primary" 
            link 
            @click="fetchHistory" 
            :loading="loadingHistory"
            style="margin-left: auto;"
          >
            <el-icon><Refresh /></el-icon>
            刷新
          </el-button>
        </div>
      </template>
      
      <el-table 
        :data="historyItems" 
        style="width: 100%"
        v-loading="loadingHistory"
        empty-text="暂无推送记录"
      >
        <el-table-column prop="created_at" label="时间" width="180">
          <template #default="{ row }">
            {{ formatTime(row.created_at) }}
          </template>
        </el-table-column>
        
        <el-table-column prop="keyword" label="关键词" width="150" />
        
        <el-table-column prop="platform" label="平台" width="100">
          <template #default="{ row }">
            <el-tag :type="row.platform === 'xianyu' ? 'warning' : 'danger'" size="small">
              {{ row.platform === 'xianyu' ? '闲鱼' : '淘宝' }}
            </el-tag>
          </template>
        </el-table-column>
        
        <el-table-column prop="recommended_count" label="推荐数" width="80" align="center">
          <template #default="{ row }">
            <el-tag type="success" size="small">{{ row.recommended_count }}</el-tag>
          </template>
        </el-table-column>
        
        <el-table-column prop="email_to" label="收件邮箱" width="200" />
        
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag 
              :type="row.status === 'sent' ? 'success' : row.status === 'failed' ? 'danger' : 'info'"
              size="small"
            >
              {{ row.status === 'sent' ? '已发送' : row.status === 'failed' ? '发送失败' : '待发送' }}
            </el-tag>
          </template>
        </el-table-column>
        
        <el-table-column label="操作" width="100">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="showDetail(row)">
              查看详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <div class="pagination" v-if="total > pageSize">
        <el-pagination
          v-model:current-page="currentPage"
          :page-size="pageSize"
          :total="total"
          layout="prev, pager, next"
          @current-change="fetchHistory"
        />
      </div>
    </el-card>

    <!-- 详情弹窗 -->
    <el-dialog v-model="detailVisible" title="推送详情" width="600px">
      <div v-if="currentDetail" class="detail-content">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="关键词">{{ currentDetail.keyword }}</el-descriptions-item>
          <el-descriptions-item label="平台">
            {{ currentDetail.platform === 'xianyu' ? '闲鱼' : '淘宝' }}
          </el-descriptions-item>
          <el-descriptions-item label="推荐数量">{{ currentDetail.recommended_count }}</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="currentDetail.status === 'sent' ? 'success' : 'danger'">
              {{ currentDetail.status === 'sent' ? '已发送' : '发送失败' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="收件邮箱" :span="2">{{ currentDetail.email_to }}</el-descriptions-item>
          <el-descriptions-item label="发送时间" :span="2">
            {{ currentDetail.sent_at || '未发送' }}
          </el-descriptions-item>
          <el-descriptions-item label="错误信息" :span="2" v-if="currentDetail.error_message">
            <el-text type="danger">{{ currentDetail.error_message }}</el-text>
          </el-descriptions-item>
        </el-descriptions>
        
        <div class="product-links" v-if="currentDetail.product_urls?.length">
          <h4>推荐商品链接：</h4>
          <ol>
            <li v-for="(url, index) in currentDetail.product_urls" :key="index">
              <a :href="url" target="_blank" class="product-link">{{ url }}</a>
            </li>
          </ol>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { 
  Message, Check, Promotion, Setting, Clock, Refresh 
} from '@element-plus/icons-vue'
import { emailApi, type EmailSettings, type EmailHistoryItem, type EmailConfigRequest } from '@/api/email'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()

// 是否是管理员
const isAdmin = computed(() => authStore.user?.role === 'admin')

// 邮箱设置
const emailSettings = reactive<EmailSettings>({
  email: '',
  email_enabled: false,
})
const saving = ref(false)
const testing = ref(false)

// SMTP配置
const smtpConfig = reactive<EmailConfigRequest>({
  smtp_host: 'smtp.qq.com',
  smtp_port: 465,
  sender_email: '',
  sender_password: '',
  sender_name: '高达模型搜索系统',
})
const savingSmtp = ref(false)

// 推送历史
const historyItems = ref<EmailHistoryItem[]>([])
const loadingHistory = ref(false)
const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)

// 详情弹窗
const detailVisible = ref(false)
const currentDetail = ref<EmailHistoryItem | null>(null)

// 获取用户邮箱设置
const fetchSettings = async () => {
  try {
    const response = await emailApi.getSettings()
    emailSettings.email = response.data.email || ''
    emailSettings.email_enabled = response.data.email_enabled
  } catch (error) {
    console.error('获取邮箱设置失败:', error)
  }
}

// 保存邮箱设置
const saveSettings = async () => {
  if (emailSettings.email && !emailSettings.email.includes('@')) {
    ElMessage.warning('请输入有效的邮箱地址')
    return
  }
  
  saving.value = true
  try {
    const response = await emailApi.updateSettings(emailSettings)
    if (response.data.success) {
      ElMessage.success('设置已保存')
    } else {
      ElMessage.error(response.data.message)
    }
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '保存失败')
  } finally {
    saving.value = false
  }
}

// 发送测试邮件
const sendTestEmail = async () => {
  if (!emailSettings.email) {
    ElMessage.warning('请先输入邮箱地址')
    return
  }
  
  testing.value = true
  try {
    const response = await emailApi.sendTestEmail(emailSettings.email)
    if (response.data.success) {
      ElMessage.success(response.data.message)
    } else {
      ElMessage.error(response.data.message)
    }
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '发送失败')
  } finally {
    testing.value = false
  }
}

// 获取SMTP配置
const fetchSmtpConfig = async () => {
  if (!isAdmin.value) return
  
  try {
    const response = await emailApi.getConfig()
    if (response.data) {
      smtpConfig.smtp_host = response.data.smtp_host
      smtpConfig.smtp_port = response.data.smtp_port
      smtpConfig.sender_email = response.data.sender_email
      smtpConfig.sender_name = response.data.sender_name
    }
  } catch (error) {
    console.error('获取SMTP配置失败:', error)
  }
}

// 保存SMTP配置
const saveSmtpConfig = async () => {
  if (!smtpConfig.sender_email || !smtpConfig.sender_password) {
    ElMessage.warning('请填写发件人邮箱和授权码')
    return
  }
  
  savingSmtp.value = true
  try {
    const response = await emailApi.updateConfig(smtpConfig)
    if (response.data.success) {
      ElMessage.success('SMTP配置已保存')
    } else {
      ElMessage.error(response.data.message)
    }
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '保存失败')
  } finally {
    savingSmtp.value = false
  }
}

// 获取推送历史
const fetchHistory = async () => {
  loadingHistory.value = true
  try {
    const response = await emailApi.getHistory(currentPage.value, pageSize.value)
    historyItems.value = response.data.items
    total.value = response.data.total
  } catch (error) {
    console.error('获取推送历史失败:', error)
  } finally {
    loadingHistory.value = false
  }
}

// 格式化时间
const formatTime = (time: string) => {
  if (!time) return '-'
  return time.replace('T', ' ').split('.')[0]
}

// 显示详情
const showDetail = (item: EmailHistoryItem) => {
  currentDetail.value = item
  detailVisible.value = true
}

onMounted(() => {
  fetchSettings()
  fetchSmtpConfig()
  fetchHistory()
})
</script>

<style scoped>
.notification-view {
  max-width: 1200px;
  margin: 0 auto;
}

.settings-card,
.smtp-card,
.history-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 16px;
  font-weight: 600;
}

.settings-form {
  max-width: 600px;
}

.switch-tip {
  margin-left: 12px;
  font-size: 13px;
  color: #94a3b8;
}

.smtp-form {
  max-width: 800px;
}

.smtp-tip {
  margin-top: 20px;
}

.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: center;
}

.detail-content {
  padding: 10px 0;
}

.product-links {
  margin-top: 20px;
}

.product-links h4 {
  margin-bottom: 12px;
  color: #1e293b;
}

.product-links ol {
  padding-left: 20px;
}

.product-links li {
  margin-bottom: 8px;
}

.product-link {
  color: #667eea;
  text-decoration: none;
  word-break: break-all;
}

.product-link:hover {
  text-decoration: underline;
}
</style>
