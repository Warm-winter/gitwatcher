<template>
  <div class="log-detail-view-container">
    <el-card shadow="never" class="header-card">
      <div class="header-content">
        <h1 class="page-title">{{ t('log_detail.title') }}</h1>
        <el-button @click="goBack">{{ t('log_detail.back') }}</el-button>
      </div>
    </el-card>

    <div class="log-detail-container" v-loading="loading">
      <el-empty
        v-if="!log && !loading"
        :description="t('log_detail.log_not_found')"
      />

      <div v-if="log" class="log-detail-content">
        <!-- 基本信息 -->
        <el-card class="detail-card" shadow="never">
          <template #header>
            <div class="card-header">
              <span>{{ t('log_detail.basic_info') }}</span>
            </div>
          </template>
          
          <el-descriptions :column="1" border>
            <el-descriptions-item :label="t('log_detail.log_id')">{{ log.id }}</el-descriptions-item>
            <el-descriptions-item :label="t('log_detail.project_name')">{{ log.project_name }}</el-descriptions-item>
            <el-descriptions-item :label="t('log_detail.status')">
              <el-tag :type="log.status === 'success' ? 'success' : 'danger'">
                {{ log.status === 'success' ? t('log_detail.success') : t('log_detail.error') }}
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item :label="t('log_detail.timestamp')">{{ formatTime(log.timestamp) }}</el-descriptions-item>
            <el-descriptions-item :label="t('log_detail.commit_hash')">{{ log.commit_hash }}</el-descriptions-item>
            <el-descriptions-item :label="t('log_detail.commit_time')">{{ formatTime(log.commit_time) }}</el-descriptions-item>
            <el-descriptions-item :label="t('log_detail.email_sent_time')">{{ formatTime(log.email_sent_time) }}</el-descriptions-item>
          </el-descriptions>
        </el-card>

        <!-- 成功日志详情 -->
        <div v-if="log.status === 'success'">
          <!-- AI调用记录 -->
          <el-card class="detail-card" shadow="never" v-if="log.ai_call_records">
            <template #header>
            <div class="card-header">
              <span>{{ t('log_detail.ai_call_records') }}</span>
            </div>
          </template>
            <div class="detail-content">
              {{ log.ai_call_records }}
            </div>
          </el-card>

          <!-- SMTP调用时间 -->
          <el-card class="detail-card" shadow="never" v-if="log.smtp_call_time">
            <template #header>
            <div class="card-header">
              <span>{{ t('log_detail.smtp_call_time') }}</span>
            </div>
          </template>
            <div class="detail-content">
              {{ formatTime(log.smtp_call_time) }}
            </div>
          </el-card>

          <!-- 邮件内容摘要 -->
          <el-card class="detail-card" shadow="never" v-if="log.email_content">
            <template #header>
            <div class="card-header">
              <span>{{ t('log_detail.email_content') }}</span>
            </div>
          </template>
            <div class="detail-content email-content">
              <pre>{{ log.email_content }}</pre>
            </div>
          </el-card>
        </div>

        <!-- 失败日志详情 -->
        <div v-else>
          <!-- 错误详情 -->
          <el-card class="detail-card" shadow="never" v-if="log.error_details">
            <template #header>
            <div class="card-header">
              <span>{{ t('log_detail.error_details') }}</span>
            </div>
          </template>
            <div class="detail-content error-content">
              <pre>{{ log.error_details }}</pre>
            </div>
          </el-card>

          <!-- 错误信息 -->
          <el-card class="detail-card" shadow="never" v-if="log.details">
            <template #header>
            <div class="card-header">
              <span>{{ t('log_detail.error_message') }}</span>
            </div>
          </template>
            <div class="detail-content error-content">
              <pre>{{ log.details }}</pre>
            </div>
          </el-card>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useI18n } from 'vue-i18n'
import { getLogDetail } from '@/api/logs'

// 数据响应式变量
const log = ref(null)
  const loading = ref(false)

// 路由相关
const route = useRoute()
const router = useRouter()
const { t } = useI18n()

// 方法
const fetchLogDetail = async () => {
  loading.value = true
  try {
    const response = await getLogDetail(route.params.id)
    log.value = response
  } catch (error) {
    ElMessage.error(t('log_detail.fetch_failed'))
    console.error('Failed to fetch log detail:', error)
  } finally {
    loading.value = false
  }
}

const goBack = () => {
  router.go(-1)
}

const formatTime = (time) => {
  if (!time) return 'N/A'
  // 处理不同的时间格式
  let dateObj
  if (typeof time === 'string') {
    // 如果是ISO字符串，直接使用
    if (time.endsWith('Z') || time.includes('+') || time.includes('T')) {
      dateObj = new Date(time)
    } else {
      // 如果是其他格式，尝试解析
      dateObj = new Date(time)
    }
  } else if (time instanceof Date) {
    dateObj = time
  } else {
    // 如果是时间戳
    dateObj = new Date(time)
  }
  
  // 检查日期是否有效
  if (isNaN(dateObj.getTime())) {
    return t('log_detail.invalid_time')
  }
  
  // 使用中文时区格式化时间
  return dateObj.toLocaleString('zh-CN', {
    timeZone: 'Asia/Shanghai',
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hour12: false
  })
}

// 生命周期钩子
onMounted(() => {
  fetchLogDetail()
})
</script>

<style scoped>
.log-detail-view-container {
  padding: 20px;
  background-color: #f7f8fa;
  min-height: calc(100vh - 100px);
}

.header-card {
  border: none;
  margin-bottom: 20px;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.page-title {
  margin: 0;
  font-size: 24px;
  font-weight: 500;
  color: #303133;
}

.log-detail-container {
  padding: 20px;
  background-color: #fff;
  border-radius: 4px;
}

.detail-card {
  margin-bottom: 20px;
}

.card-header {
  font-weight: 500;
  color: #303133;
}

.detail-content {
  font-size: 14px;
  color: #606266;
  line-height: 1.5;
}

.email-content pre {
  white-space: pre-wrap;
  word-wrap: break-word;
  margin: 0;
  font-family: inherit;
}

.error-content pre {
  white-space: pre-wrap;
  word-wrap: break-word;
  margin: 0;
  font-family: inherit;
  color: #f56c6c;
}
</style>
