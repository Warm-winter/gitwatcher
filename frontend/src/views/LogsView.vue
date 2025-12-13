<template>
  <div class="logs-view-container">
    <el-card shadow="never" class="header-card">
      <div class="header-content">
        <h1 class="page-title">{{ t('logs.title') }}</h1>
        <el-button :icon="Setting" @click="handleSettings">
          {{ t('general.settings') }}
        </el-button>
      </div>
    </el-card>

    <el-card class="filter-card" shadow="never">
      <div class="filter-content">
        <el-button 
          v-if="showAllFilter"
          :type="filterType === 'all' ? 'primary' : ''" 
          @click="filterLogs('all')"
        >
          {{ t('logs.all') }}
        </el-button>
        <el-button 
          v-if="showSuccessFilter"
          :type="filterType === 'success' ? 'success' : ''" 
          @click="filterLogs('success')"
        >
          {{ t('logs.success') }}
        </el-button>
        <el-button 
          v-if="showErrorFilter"
          :type="filterType === 'error' ? 'danger' : ''" 
          @click="filterLogs('error')"
        >
          {{ t('logs.error') }}
        </el-button>
      </div>
    </el-card>

    <div class="logs-list-container" v-loading="loading">
      <el-empty
        v-if="logs.length === 0 && !loading"
        :description="t('logs.no_logs')"
      />

      <!-- 日志列表 -->
      <div v-for="log in filteredLogs" :key="log.id" class="log-item">
        <el-card class="log-card" :class="log.status" @click="goToLogDetail(log.id)">
          <div class="log-header">
            <div class="log-title">
            <span class="log-time">{{ formatLogTime(log.timestamp) }}</span>
            <el-tag :type="log.status === 'success' ? 'success' : 'danger'" class="status-tag">
              {{ log.status === 'success' ? t('logs.success') : t('logs.error') }}
            </el-tag>
          </div>
          <div class="log-project">{{ getProjectName(log.project_id) }}</div>
        </div>
        
        <div class="log-details" v-if="log.status === 'error'">
          <div class="log-error">{{ t('logs.error_info') }}{{ log.details }}</div>
        </div>
        
        <div class="log-details" v-else>
          <div class="log-commit">{{ t('logs.commit_hash') }}{{ log.commit_hash }}</div>
          <div class="log-commit-time">{{ t('logs.commit_time') }}{{ formatLogTime(log.commit_time) }}</div>
          <div class="log-email-time">{{ t('logs.email_sent_time') }}{{ formatLogTime(log.email_sent_time) }}</div>
        </div>
        </el-card>
      </div>
    </div>

    <!-- 日志设置对话框 -->
    <el-dialog 
      :title="t('logs.settings')" 
      v-model="settingsDialogVisible" 
      width="500px"
    >
      <el-form label-width="120px">
        <el-form-item :label="t('logs.save_log_count')">
          <el-input-number 
            v-model="logSettings.maxLogs" 
            :min="10" 
            :max="1000" 
            controls-position="right"
          />
        </el-form-item>
        
        <el-form-item :label="t('logs.save_type')">
          <el-select v-model="logSettings.saveType" style="width: 100%">
            <el-option :label="t('logs.all')" value="all" />
            <el-option :label="t('logs.success')" value="success" />
            <el-option :label="t('logs.error')" value="error" />
          </el-select>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="settingsDialogVisible = false">{{ t('general.cancel') }}</el-button>
          <el-button type="primary" @click="saveSettings">{{ t('logs.save') }}</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Setting } from '@element-plus/icons-vue'
import { useI18n } from 'vue-i18n'
import { 
  getLogs, 
  getLogSettings, 
  updateLogSettings 
} from '@/api/logs'
import { getProjects } from '@/api/projects'

// 路由
const router = useRouter()
const { t } = useI18n()

// 数据响应式变量
const logs = ref([])
const projects = ref([])
const loading = ref(false)
const settingsDialogVisible = ref(false)
const filterType = ref('all')

// 日志设置
const logSettings = ref({
  maxLogs: 30,
  saveType: 'all'
})

// 计算属性
const filteredLogs = computed(() => {
  if (filterType.value === 'all') {
    return logs.value
  }
  return logs.value.filter(log => log.status === filterType.value)
})

// 动态筛选按钮显示控制
const showAllFilter = computed(() => {
  return logSettings.value.saveType === 'all'
})

const showSuccessFilter = computed(() => {
  return logSettings.value.saveType === 'all' || logSettings.value.saveType === 'success'
})

const showErrorFilter = computed(() => {
  return logSettings.value.saveType === 'all' || logSettings.value.saveType === 'error'
})

// 方法
const fetchLogs = async () => {
  loading.value = true
  try {
    const response = await getLogs()
    logs.value = response
  } catch (error) {
    ElMessage.error(t('logs.fetch_failed'))
    console.error('Failed to fetch logs:', error)
  } finally {
    loading.value = false
  }
}

const fetchProjects = async () => {
  try {
    const response = await getProjects()
    projects.value = response
  } catch (error) {
    ElMessage.error(t('repositories.fetch_projects_failed'))
    console.error('Failed to fetch projects:', error)
  }
}

const fetchLogSettings = async () => {
  try {
    const response = await getLogSettings()
    logSettings.value = response
  } catch (error) {
    ElMessage.error(t('logs.fetch_settings_failed'))
    console.error('Failed to fetch log settings:', error)
  }
}

const handleSettings = () => {
  settingsDialogVisible.value = true
}

const saveSettings = async () => {
  try {
    await updateLogSettings(logSettings.value)
    ElMessage.success(t('logs.save_success'))
    settingsDialogVisible.value = false
  } catch (error) {
    ElMessage.error(t('logs.save_failed'))
    console.error('Failed to save settings:', error)
  }
}

const filterLogs = (type) => {
  filterType.value = type
}

const formatLogTime = (time) => {
  if (!time) return ''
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
  
  // 使用浏览器默认语言格式化时间
  return dateObj.toLocaleString({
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

const getProjectName = (projectId) => {
  const project = projects.value.find(p => p.id === projectId)
  return project ? project.name : t('logs.unknown_project')
}

// 跳转到日志详情页面
const goToLogDetail = (logId) => {
  console.log('点击日志条目，ID:', logId);  // 添加调试日志
  router.push({ name: 'log-detail', params: { id: logId } })
}

// 生命周期钩子
onMounted(() => {
  fetchLogs()
  fetchProjects()
  fetchLogSettings()
})
</script>

<style scoped>
.logs-view-container {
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

.filter-card {
  margin-bottom: 20px;
  border: none;
}

.filter-content {
  display: flex;
  gap: 10px;
}

.logs-list-container {
  padding: 20px;
  background-color: #fff;
  border-radius: 4px;
}

.log-item {
  margin-bottom: 15px;
}

.log-card {
  border: 1px solid #ebeef5;
  transition: all 0.3s;
}

.log-card:hover {
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.log-card.success {
  border-left: 4px solid #67c23a;
}

.log-card.error {
  border-left: 4px solid #f56c6c;
}

.log-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.log-title {
  display: flex;
  align-items: center;
  gap: 10px;
}

.log-time {
  font-size: 16px;
  font-weight: 500;
}

.status-tag {
  border-radius: 10px;
}

.log-project {
  font-size: 14px;
  color: #909399;
}

.log-details {
  font-size: 14px;
  color: #606266;
}

.log-error {
  color: #f56c6c;
}
</style>
