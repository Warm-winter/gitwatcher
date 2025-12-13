<template>
  <div class="dashboard-container">
    <!-- 统计卡片区域：显示项目数量、活跃项目、今日日志和AI模型数量 -->
    <div class="stats-grid">
      <el-card class="stat-card" shadow="hover">
        <div class="stat-content">
          <div class="stat-icon" :style="{ backgroundColor: '#5A4E8E' }">
            <el-icon><Files /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-number">{{ stats.totalProjects }}</div>
            <div class="stat-label">{{ t('dashboard.monitoring_projects') }}</div>
          </div>
        </div>
      </el-card>
      
      <el-card class="stat-card" shadow="hover">
        <div class="stat-content">
          <div class="stat-icon" :style="{ backgroundColor: '#67C23A' }">
            <el-icon><Check /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-number">{{ stats.activeProjects }}</div>
            <div class="stat-label">{{ t('dashboard.active_projects') }}</div>
          </div>
        </div>
      </el-card>
      
      <el-card class="stat-card" shadow="hover">
        <div class="stat-content">
          <div class="stat-icon" :style="{ backgroundColor: '#409EFF' }">
            <el-icon><Document /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-number">{{ stats.todayLogs }}</div>
            <div class="stat-label">{{ t('dashboard.today_logs') }}</div>
          </div>
        </div>
      </el-card>
      
      <el-card class="stat-card" shadow="hover">
        <div class="stat-content">
          <div class="stat-icon" :style="{ backgroundColor: '#E6A23C' }">
            <el-icon><Operation /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-number">{{ stats.aiProviders }}</div>
            <div class="stat-label">{{ t('dashboard.ai_models') }}</div>
          </div>
        </div>
      </el-card>
    </div>
    
    <!-- 用户信息和快速操作区域 -->
    <div class="content-grid">
      <!-- 用户信息卡片 -->
      <el-card class="user-card" shadow="never">
        <template #header>
          <div class="card-header">
            <span>{{ t('dashboard.personal_info') }}</span>
          </div>
        </template>
        <div v-if="userProfile" class="user-profile">
          <div class="avatar-section">
            <el-avatar :size="80" :src="userProfile.avatarUrl || 'https://cube.elemecdn.com/3/7c/3ea6beec64369c2642b92c6726f1epng.png'" />
          </div>
          <div class="user-details">
            <h3>{{ userProfile.username }}</h3>
            <p class="greeting-text">{{ getGreeting() }}</p>
          </div>
          <div class="quick-actions">
            <el-button type="primary" @click="goToSettings">{{ t('dashboard.account_settings') }}</el-button>
            <el-button @click="goToRepositories">{{ t('dashboard.manage_projects') }}</el-button>
          </div>
        </div>
        <div v-else class="loading-section">
          <p>{{ t('account.loading') }}</p>
        </div>
      </el-card>
      
      <!-- 项目状态概览卡片 -->
      <el-card class="projects-card" shadow="never">
        <template #header>
          <div class="card-header">
            <span>{{ t('dashboard.project_status_overview') }}</span>
            <el-button link type="primary" @click="goToRepositories">{{ t('dashboard.view_all') }}</el-button>
          </div>
        </template>
        <div class="projects-content">
          <el-table 
            :data="recentProjects" 
            style="width: 100%"
            :show-header="false"
            class="projects-table"
          >
            <el-table-column prop="name" :label="t('repositories.name')">
              <template #default="scope">
                <div class="project-name-cell">
                  <span>{{ scope.row.name }}</span>
                  <el-tag 
                    :type="scope.row.is_enabled ? 'success' : 'danger'" 
                    size="small"
                  >
                    {{ scope.row.is_enabled ? t('dashboard.monitoring') : t('dashboard.disabled_text') }}
                  </el-tag>
                </div>
              </template>
            </el-table-column>
            <el-table-column prop="last_check_status" label="状态" width="100">
              <template #default="scope">
                <el-tag 
                  :type="getStatusType(scope.row.last_check_status)"
                  size="small"
                >
                  {{ formatStatus(scope.row.last_check_status) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="last_check_time" label="最后检查" width="160">
              <template #default="scope">
                <span class="time-text">{{ formatTime(scope.row.last_check_time) }}</span>
              </template>
            </el-table-column>
          </el-table>
          <div v-if="recentProjects.length === 0" class="empty-projects">
            <el-empty description="暂无监控项目" :image-size="80" />
          </div>
        </div>
      </el-card>
      
      <!-- 最新日志摘要卡片 -->
      <el-card class="logs-card" shadow="never">
        <template #header>
          <div class="card-header">
            <span>{{ t('dashboard.recent_logs_summary') }}</span>
            <el-button link type="primary" @click="goToLogs">{{ t('dashboard.view_all') }}</el-button>
          </div>
        </template>
        <div class="logs-content">
          <el-table 
            :data="recentLogs" 
            style="width: 100%"
            :show-header="false"
            class="logs-table"
            empty-text=""
          >
            <el-table-column prop="project_name" label="项目">
              <template #default="scope">
                <div class="log-project-cell">
                  <span class="project-name">{{ scope.row.project_name }}</span>
                  <el-tag 
                    :type="scope.row.status === 'success' ? 'success' : 'danger'" 
                    size="small"
                  >
                    {{ scope.row.status === 'success' ? t('dashboard.success') : t('dashboard.error') }}
                  </el-tag>
                </div>
              </template>
            </el-table-column>
            <el-table-column prop="timestamp" label="时间" width="160">
              <template #default="scope">
                <span class="time-text">{{ formatTime(scope.row.timestamp) }}</span>
              </template>
            </el-table-column>
          </el-table>
          <div v-if="recentLogs.length === 0" class="empty-logs">
            <el-empty description="暂无日志记录" :image-size="80" />
          </div>
        </div>
      </el-card>
      
      <!-- AI模型状态卡片 -->
      <el-card class="ai-card" shadow="never">
        <template #header>
          <div class="card-header">
            <span>{{ t('dashboard.ai_model_status') }}</span>
            <el-button link type="primary" @click="goToAIProviders">{{ t('dashboard.manage_models') }}</el-button>
          </div>
        </template>
        <div class="ai-content">
          <div v-if="aiProviders.length > 0" class="ai-providers-list">
            <div 
              v-for="provider in aiProviders" 
              :key="provider.id" 
              class="ai-provider-item"
            >
              <div class="provider-info">
                <div class="provider-name">{{ provider.name }}</div>
                <div class="provider-model">{{ provider.model_name }}</div>
              </div>
              <el-tag type="success" size="small">{{ t('dashboard.configured') }}</el-tag>
            </div>
          </div>
          <div v-else class="empty-ai">
            <el-empty :description="t('ai_providers.no_providers')" :image-size="80">
              <el-button type="primary" @click="goToAIProviders">{{ t('dashboard.add_ai_model') }}</el-button>
            </el-empty>
          </div>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup>
// 导入Vue相关API
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router' // 路由跳转
import { ElMessage } from 'element-plus' // 消息提示
import { useI18n } from 'vue-i18n' // 国际化
import { 
  Files, 
  Check, 
  Document, 
  Operation 
} from '@element-plus/icons-vue' // Element Plus图标

// 导入API请求
import { getProfile } from '@/api/auth' // 获取用户信息
import { getProjects } from '@/api/projects' // 获取项目列表
import { getLogs } from '@/api/logs' // 获取日志列表
import { getAIProviders } from '@/api/aiProviders' // 获取AI提供商列表

// 初始化路由和国际化
const router = useRouter()
const { t } = useI18n()

// 数据响应式变量
const userProfile = ref(null) // 用户信息
const stats = ref({ // 统计数据
  totalProjects: 0, // 总项目数
  activeProjects: 0, // 活跃项目数
  todayLogs: 0, // 今日日志数
  aiProviders: 0 // AI模型数
})
const recentProjects = ref([]) // 最近项目列表
const recentLogs = ref([]) // 最近日志列表
const aiProviders = ref([]) // AI提供商列表

/**
 * 获取用户信息
 */
const fetchUserProfile = async () => {
  try {
    const response = await getProfile()
    userProfile.value = response.data
  } catch (error) {
    ElMessage.error(t('auth.fetch_profile_failed'))
    console.error('获取用户信息失败:', error)
  }
}

/**
 * 获取仪表盘数据
 */
const fetchDashboardData = async () => {
  try {
    // 并行获取所有数据，提高性能
    const [projectsResponse, logsResponse, aiProvidersResponse] = await Promise.all([
      getProjects(),
      getLogs(),
      getAIProviders()
    ])
    
    // 处理项目数据
    const projects = projectsResponse
    recentProjects.value = projects.slice(0, 5) // 只显示前5个项目
    
    // 计算项目统计
    stats.value.totalProjects = projects.length
    stats.value.activeProjects = projects.filter(p => p.is_enabled).length
    
    // 处理日志数据
    const logs = logsResponse
    recentLogs.value = logs.slice(0, 5) // 只显示前5条日志
    
    // 计算今日日志统计
    const today = new Date()
    today.setHours(0, 0, 0, 0)
    stats.value.todayLogs = logs.filter(log => {
      const logDate = new Date(log.timestamp)
      return logDate >= today
    }).length
    
    // 处理AI提供商数据
    aiProviders.value = aiProvidersResponse
    stats.value.aiProviders = aiProvidersResponse.length
    
  } catch (error) {
    ElMessage.error(t('dashboard.fetch_data_failed'))
    console.error('获取仪表盘数据失败:', error)
  }
}

/**
 * 格式化时间
 * @param {string} time - 时间字符串
 * @returns {string} 格式化后的时间
 */
const formatTime = (time) => {
  if (!time) return '未知'
  const date = new Date(time)
  return date.toLocaleString('zh-CN', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

/**
 * 格式化状态文本
 * @param {string} status - 状态字符串
 * @returns {string} 格式化后的状态文本
 */
const formatStatus = (status) => {
  const statusMap = {
    'Initialized': t('dashboard.initialized'),
    'Updated': t('dashboard.updated'),
    'No new commits': t('dashboard.no_new_commits'),
    'success': t('dashboard.success'),
    'error': t('dashboard.error'),
    'Timeout': t('dashboard.timeout')
  }
  return statusMap[status] || status
}

/**
 * 根据状态获取标签类型
 * @param {string} status - 状态字符串
 * @returns {string} 标签类型
 */
const getStatusType = (status) => {
  if (status === 'Updated') return 'warning'
  if (status === 'No new commits') return 'info'
  if (status === 'Initialized') return 'primary'
  if (status === 'success') return 'success'
  if (status === 'error') return 'danger'
  return 'info'
}

/**
 * 跳转到设置页面
 */
const goToSettings = () => {
  router.push('/settings')
}

/**
 * 跳转到项目管理页面
 */
const goToRepositories = () => {
  router.push('/repositories')
}

/**
 * 跳转到日志页面
 */
const goToLogs = () => {
  router.push('/logs')
}

/**
 * 跳转到AI提供商页面
 */
const goToAIProviders = () => {
  router.push('/ai-providers')
}

/**
 * 获取问候语
 * @returns {string} 问候语
 */
const getGreeting = () => {
  const hour = new Date().getHours()
  if (hour >= 5 && hour < 9) {
    return t('dashboard.greeting.morning')
  } else if (hour >= 9 && hour < 12) {
    return t('dashboard.greeting.noon')
  } else if (hour >= 12 && hour < 14) {
    return t('dashboard.greeting.afternoon')
  } else if (hour >= 14 && hour < 18) {
    return t('dashboard.greeting.evening')
  } else if (hour >= 18 && hour < 22) {
    return t('dashboard.greeting.night')
  } else {
    return t('dashboard.greeting.late_night')
  }
}

// 生命周期钩子：组件挂载时执行
onMounted(() => {
  fetchUserProfile() // 获取用户信息
  fetchDashboardData() // 获取仪表盘数据
})
</script>

<style scoped>
/* 仪表盘容器样式 */
.dashboard-container {
  padding: 20px;
  background-color: #f5f6fa;
  min-height: calc(100vh - 100px);
}

/* 统计卡片区域样式 */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 20px;
  margin-bottom: 20px;
}

/* 统计卡片样式 */
.stat-card {
  border: none;
  border-radius: 12px;
  background: linear-gradient(135deg, #ffffff 0%, #f8f9ff 100%);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
}

/* 统计卡片内容样式 */
.stat-content {
  display: flex;
  align-items: center;
  padding: 20px;
}

/* 统计图标样式 */
.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 15px;
}

/* 统计图标内部样式 */
.stat-icon .el-icon {
  font-size: 28px;
  color: white;
}

/* 统计信息样式 */
.stat-info {
  flex: 1;
}

/* 统计数字样式 */
.stat-number {
  font-size: 28px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 4px;
}

/* 统计标签样式 */
.stat-label {
  font-size: 14px;
  color: #909399;
}

/* 内容区域网格样式 */
.content-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
  gap: 20px;
}

/* 各种卡片的公共样式 */
.user-card, .projects-card, .logs-card, .ai-card {
  border-radius: 12px;
  border: none;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

/* 卡片头部样式 */
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 18px;
  font-weight: 500;
  color: #303133;
}

/* 用户卡片样式 */
.avatar-section {
  text-align: center;
  margin-bottom: 20px;
}

/* 用户详情样式 */
.user-details {
  text-align: center;
  margin-bottom: 20px;
}

/* 用户名样式 */
.user-details h3 {
  margin: 0 0 8px 0;
  font-size: 20px;
  font-weight: 500;
  color: #303133;
}

/* 问候语样式 */
.greeting-text {
  margin: 0 0 4px 0;
  font-size: 16px;
  color: #606266;
}

/* 快速操作按钮样式 */
.quick-actions {
  display: flex;
  justify-content: center;
  gap: 12px;
}

/* 项目卡片内容样式 */
.projects-content {
  min-height: 200px;
}

/* 项目名称单元格样式 */
.project-name-cell {
  display: flex;
  align-items: center;
  gap: 8px;
}

/* 项目名称样式 */
.project-name-cell span {
  flex: 1;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* 时间文本样式 */
.time-text {
  color: #909399;
  font-size: 13px;
}

/* 空项目状态样式 */
.empty-projects {
  padding: 20px 0;
}

/* 日志卡片内容样式 */
.logs-content {
  min-height: 200px;
}

/* 日志项目单元格样式 */
.log-project-cell {
  display: flex;
  align-items: center;
  gap: 8px;
}

/* 日志项目名称样式 */
.project-name {
  flex: 1;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* 空日志状态样式 */
.empty-logs {
  padding: 20px 0;
}

/* 移除表格的默认边框和分割线 */
.logs-table :deep(.el-table__inner-wrapper::before) {
  display: none;
}

.logs-table :deep(.el-table__row) {
  border: none;
}

/* AI卡片内容样式 */
.ai-content {
  min-height: 200px;
}

/* AI提供商列表样式 */
.ai-providers-list {
  max-height: 200px;
  overflow-y: auto;
}

/* AI提供商项样式 */
.ai-provider-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 0;
  border-bottom: 1px solid #f0f0f0;
}

/* 最后一个AI提供商项样式 */
.ai-provider-item:last-child {
  border-bottom: none;
}

/* AI提供商信息样式 */
.provider-info {
  flex: 1;
}

/* AI提供商名称样式 */
.provider-name {
  font-size: 15px;
  font-weight: 500;
  color: #303133;
  margin-bottom: 2px;
}

/* AI提供商模型样式 */
.provider-model {
  font-size: 13px;
  color: #909399;
}

/* 空AI提供商状态样式 */
.empty-ai {
  padding: 20px 0;
}

/* 响应式设计：平板设备 */
@media (max-width: 768px) {
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .content-grid {
    grid-template-columns: 1fr;
  }
  
  .stat-number {
    font-size: 24px;
  }
  
  .stat-label {
    font-size: 12px;
  }
}

/* 响应式设计：手机设备 */
@media (max-width: 480px) {
  .stats-grid {
    grid-template-columns: 1fr;
  }
  
  .quick-actions {
    flex-direction: column;
  }
}
</style>
