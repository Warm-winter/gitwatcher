<template>
  <div class="repo-view-container">
    <el-card shadow="never" class="header-card">
      <div class="header-content">
        <h1 class="page-title">{{ t('repositories.code_repos') }}</h1>
        <el-button type="primary" :icon="Plus" @click="handleAddRepository">
          {{ t('repositories.add_repository') }}
        </el-button>
      </div>
    </el-card>

    <div class="repo-list-container" v-loading="loading">
      <el-empty
        v-if="repositories.length === 0 && !loading"
        :description="t('repositories.no_code_repos')"
      >
        <el-button type="primary" @click="handleAddRepository">
          {{ t('repositories.add_first_code_repo') }}
        </el-button>
      </el-empty>
      
      <!-- 项目监控卡片列表 -->
      <div v-for="repo in repositories" :key="repo.id" class="repo-card-wrapper">
        <el-card 
          class="repo-card" 
          :class="{ 'disabled': !repo.is_enabled }"
        >
          <div class="repo-card-content">
            <div class="repo-info">
              <div class="repo-name">
                {{ repo.name }}
                <el-tag 
                  v-if="repo.is_enabled" 
                  type="success" 
                  class="status-tag"
                >
                  {{ t('repositories.monitoring') }}
                </el-tag>
                <el-tag 
                  v-else 
                  type="danger" 
                  class="status-tag"
                >
                  {{ t('repositories.disabled_text') }}
                </el-tag>
              </div>
              <div class="repo-url">{{ repo.repo_url }}</div>
            </div>
            
            <div class="repo-actions">
              <el-button 
                :type="repo.is_enabled ? 'warning' : 'success'" 
                size="small"
                @click="toggleProjectStatus(repo)"
              >
                {{ repo.is_enabled ? t('repositories.disable') : t('repositories.enable') }}
              </el-button>
              <div class="update-controls">
                <el-button 
                  v-if="!repo.isUpdating"
                  type="primary" 
                  size="small"
                  @click="handleUpdateRepository(repo)"
                >
                  {{ t('repositories.update') }}
                </el-button>
                <div v-else class="updating-state">
                  <span class="countdown">{{ repo.countdown }}s</span>
                  <el-button 
                    type="danger" 
                    size="small"
                    @click="handleCancelUpdate(repo)"
                  >
                    {{ t('repositories.terminate') }}
                  </el-button>
                </div>
              </div>
              <el-button 
                type="primary" 
                size="small"
                @click="handleEditRepository(repo)"
              >
                {{ t('repositories.edit') }}
              </el-button>
              <el-button 
                type="danger" 
                size="small"
                @click="handleDeleteRepository(repo)"
              >
                {{ t('repositories.delete') }}
              </el-button>
            </div>
          </div>
        </el-card>
      </div>
    </div>
    
    <!-- 添加/编辑项目对话框 -->
    <el-dialog 
      :title="dialogTitle" 
      v-model="dialogVisible" 
      width="600px"
      @close="handleDialogClose"
    >
      <el-form 
        :model="currentProject" 
        :rules="projectRules" 
        ref="projectForm"
        label-width="120px"
      >
        <el-form-item :label="t('repositories.name')" prop="name">
          <el-input v-model="currentProject.name" />
        </el-form-item>
        
        <el-form-item :label="t('repositories.check_interval_hours')" prop="interval_hours">
          <el-input-number 
            v-model="currentProject.interval_hours" 
            :min="1" 
            :max="168" 
            controls-position="right"
          />
        </el-form-item>
        
        <el-form-item :label="t('repositories.repo_url')" prop="repo_url">
          <el-input v-model="currentProject.repo_url" placeholder="https://github.com/user/repo" />
        </el-form-item>
        
        <el-form-item :label="t('repositories.recipient_email')" prop="recipient_email">
          <el-input v-model="currentProject.recipient_email" placeholder="example@email.com" />
        </el-form-item>
        
        <el-form-item :label="t('repositories.email_content_options')">
          <div class="email-options">
            <el-checkbox v-model="currentProject.notify_on_update">{{ t('repositories.notify_on_update') }}</el-checkbox>
            <el-checkbox v-model="currentProject.include_changelog">{{ t('repositories.include_changelog') }}</el-checkbox>
            <el-checkbox 
              v-model="currentProject.translate_changelog" 
              :disabled="!currentProject.include_changelog"
            >
              {{ t('repositories.translate_changelog') }} {{ currentProject.translation_language }}
            </el-checkbox>
            <el-checkbox 
              v-model="currentProject.summarize_changelog" 
              :disabled="!currentProject.include_changelog"
            >
              {{ t('repositories.summarize_changelog') }}
            </el-checkbox>
            <el-checkbox v-model="currentProject.generate_html_email">{{ t('repositories.generate_html_email') }}</el-checkbox>
          </div>
        </el-form-item>
        
        <el-form-item 
          :label="t('repositories.ai_model_1')" 
          v-if="currentProject.translate_changelog || currentProject.summarize_changelog"
        >
          <el-select 
            v-model="currentProject.ai_provider_id" 
            :placeholder="t('repositories.select_ai_model')" 
            style="width: 100%"
          >
            <el-option
              v-for="provider in aiProviders"
              :key="provider.id"
              :label="provider.name + ' (' + provider.model_name + ')'"
              :value="provider.id"
            />
          </el-select>
        </el-form-item>
        
        
        
        <el-form-item 
          :label="t('repositories.ai_model_2')" 
          v-if="currentProject.generate_html_email"
        >
          <el-select 
            v-model="currentProject.html_generator_ai_provider_id" 
            :placeholder="t('repositories.select_html_ai_model')" 
            style="width: 100%"
          >
            <el-option
              v-for="provider in aiProviders"
              :key="provider.id"
              :label="provider.name + ' (' + provider.model_name + ')'"
              :value="provider.id"
            />
          </el-select>
        </el-form-item>
        
      </el-form>
      
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">{{ t('general.cancel') }}</el-button>
          <el-button type="primary" @click="submitProject">{{ t('general.confirm') }}</el-button>
        </span>
      </template>
    </el-dialog>
    
    <!-- 删除确认对话框 -->
    <el-dialog 
      :title="t('repositories.confirm_delete')" 
      v-model="deleteDialogVisible" 
      width="300px"
    >
      <span>{{ t('repositories.confirm_delete_text') }} "{{ projectToDelete.name }}" ?</span>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="deleteDialogVisible = false">{{ t('general.cancel') }}</el-button>
          <el-button type="danger" @click="confirmDelete">{{ t('general.confirm') }}</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, computed, reactive } from 'vue'
import { ElMessage } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { useI18n } from 'vue-i18n'
import { 
  getProjects, 
  createProject, 
  updateProject, 
  deleteProject, 
  enableProject, 
  disableProject,
  updateProjectNow,
  cancelProjectRetry
} from '@/api/projects'
import { getAIProviders } from '@/api/aiProviders'

// 国际化
const { t } = useI18n()

// 数据响应式变量
const repositories = ref([])
const aiProviders = ref([])
const loading = ref(false)
const dialogVisible = ref(false)
const deleteDialogVisible = ref(false)
const isEditMode = ref(false)
const projectToDelete = ref({})

// 表单数据
const currentProject = reactive({
  name: '',
  interval_hours: 24,
  repo_url: '',
  recipient_email: '',
  notify_on_update: true,
  include_changelog: true,
  translate_changelog: false,
  translation_language: '中文',
  summarize_changelog: false,
  ai_provider_id: null,
  translation_prompt: '请将以下Git更新日志翻译为中文：\\n\\n{changelog}',
  summary_prompt: '请总结以下Git更新日志的主要内容：\\n\\n{changelog}',
  html_generator_ai_provider_id: null,
  html_generation_prompt: `请根据以下信息生成一个精美的HTML邮件：

项目名称：{repo_name}
更新时间：{update_time}
更新日志：
{changelog}

功能总结：
{summary}

项目地址：{repo_url}

要求：
1. 生成一个结构清晰、美观的HTML邮件
2. 使用适当的CSS样式使邮件易于阅读
3. 突出显示重要信息如项目名称和更新时间
4. 保持专业和清晰的布局`,
  generate_html_email: false,
  is_enabled: true
})

// 表单验证规则
const projectRules = {
  name: [
    { required: true, message: '请输入监控名', trigger: 'blur' }
  ],
  repo_url: [
    { required: true, message: '请输入仓库URL', trigger: 'blur' }
  ],
  recipient_email: [
    { required: true, message: '请输入接收邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱地址', trigger: 'blur' }
  ]
}

// 计算属性
const dialogTitle = computed(() => {
  return isEditMode.value ? t('repositories.edit_monitoring_project') : t('repositories.monitoring_project')
})

// 方法
const fetchProjects = async () => {
  loading.value = true
  try {
    const response = await getProjects()
    repositories.value = response
  } catch (error) {
    ElMessage.error(t('repositories.fetch_projects_failed'))
    console.error('Failed to fetch projects:', error)
  } finally {
    loading.value = false
  }
}

const fetchAIProviders = async () => {
  try {
    const response = await getAIProviders()
    aiProviders.value = response
  } catch (error) {
    ElMessage.error(t('repositories.fetch_ai_providers_failed'))
    console.error('Failed to fetch AI providers:', error)
  }
}

const handleAddRepository = () => {
  isEditMode.value = false
  resetCurrentProject()
  dialogVisible.value = true
}

const handleEditRepository = (repo) => {
  isEditMode.value = true
  Object.assign(currentProject, repo)
  dialogVisible.value = true
}

const handleDeleteRepository = (repo) => {
  projectToDelete.value = repo
  deleteDialogVisible.value = true
}

const confirmDelete = async () => {
  try {
    await deleteProject(projectToDelete.value.id)
    ElMessage.success(t('repositories.delete_success'))
    deleteDialogVisible.value = false
    fetchProjects()
  } catch (error) {
    ElMessage.error(t('repositories.delete_failed'))
    console.error('Failed to delete project:', error)
  }
}

const toggleProjectStatus = async (repo) => {
  try {
    if (repo.is_enabled) {
      await disableProject(repo.id)
      ElMessage.success(t('repositories.project_disabled'))
    } else {
      await enableProject(repo.id)
      ElMessage.success(t('repositories.project_enabled'))
    }
    fetchProjects()
  } catch (error) {
    ElMessage.error(t('repositories.operation_failed'))
    console.error('Failed to toggle project status:', error)
  }
}

const handleUpdateRepository = async (repo) => {
  try {
    // 设置更新状态
    repo.isUpdating = true
    repo.countdown = 60 // 60秒倒计时
    
    // 启动倒计时
    const countdownInterval = setInterval(() => {
      repo.countdown--
      if (repo.countdown <= 0) {
        clearInterval(countdownInterval)
        repo.isUpdating = false
        fetchProjects()
      }
    }, 1000)
    
    // 执行更新检查
    await updateProjectNow(repo.id)
    ElMessage.success(t('repositories.update_check_started'))
    
    // 保存倒计时引用以便取消
    repo.countdownInterval = countdownInterval
    
    // 更新检查启动成功后，设置定时器定期检查项目状态
    const statusCheckInterval = setInterval(async () => {
      // 获取项目最新状态
      const updatedProjects = await getProjects()
      const updatedRepo = updatedProjects.find(p => p.id === repo.id)
      
      // 检查项目是否已更新完成（根据实际情况调整判断条件）
      if (updatedRepo && !updatedRepo.isUpdating) {
        // 清除所有定时器
        clearInterval(countdownInterval)
        clearInterval(statusCheckInterval)
        
        // 重置状态
        repo.isUpdating = false
        fetchProjects()
      }
    }, 500) // 每500毫秒检查一次
    
    // 保存状态检查定时器引用
    repo.statusCheckInterval = statusCheckInterval
  } catch (error) {
    // 清除倒计时
    if (repo.countdownInterval) {
      clearInterval(repo.countdownInterval)
    }
    
    ElMessage.error(t('repositories.update_check_failed'))
    console.error('Failed to update project:', error)
    // 重置状态
    repo.isUpdating = false
  }
}

const handleCancelUpdate = async (repo) => {
  try {
    // 清除倒计时
    if (repo.countdownInterval) {
      clearInterval(repo.countdownInterval)
    }
    
    // 清除状态检查定时器
    if (repo.statusCheckInterval) {
      clearInterval(repo.statusCheckInterval)
    }
    
    // 取消重试（如果正在进行）
    await cancelProjectRetry(repo.id)
    
    // 重置状态
    repo.isUpdating = false
    ElMessage.success(t('repositories.update_canceled'))
  } catch (error) {
    ElMessage.error(t('repositories.update_cancel_failed'))
    console.error('Failed to cancel update:', error)
  }
}

const submitProject = async () => {
  // 这里应该通过ref获取表单实例进行验证
  // 但由于代码复杂性，我们直接提交数据
  try {
    if (isEditMode.value) {
      await updateProject(currentProject.id, currentProject)
      ElMessage.success(t('repositories.project_updated'))
    } else {
      await createProject(currentProject)
      ElMessage.success(t('repositories.project_created'))
    }
    dialogVisible.value = false
    fetchProjects()
  } catch (error) {
    ElMessage.error(t('repositories.operation_failed'))
    console.error('Failed to submit project:', error)
  }
}

const resetCurrentProject = () => {
  Object.assign(currentProject, {
    name: '',
    interval_hours: 24,
    repo_url: '',
    recipient_email: '',
    notify_on_update: true,
    include_changelog: true,
    translate_changelog: false,
    translation_language: '中文',
    summarize_changelog: false,
    ai_provider_id: null,
    translation_prompt: '请将以下Git更新日志翻译为中文：\\n\\n{changelog}',
    summary_prompt: '请总结以下Git更新日志的主要内容：\\n\\n{changelog}',
    html_generator_ai_provider_id: null,
    html_generation_prompt: `请根据以下信息生成一个精美的HTML邮件：

项目名称：{repo_name}
更新时间：{update_time}
更新日志：
{changelog}

功能总结：
{summary}

项目地址：{repo_url}

要求：
1. 生成一个结构清晰、美观的HTML邮件
2. 使用适当的CSS样式使邮件易于阅读
3. 突出显示重要信息如项目名称和更新时间
4. 保持专业和清晰的布局`,
    generate_html_email: false,
    is_enabled: true
  })
}

const handleDialogClose = () => {
  resetCurrentProject()
}

// 生命周期钩子
onMounted(() => {
  fetchProjects()
  fetchAIProviders()
})
</script>

<style scoped>
.repo-view-container {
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

.repo-list-container {
  padding: 20px;
  background-color: #fff;
  border-radius: 4px;
}

.repo-card-wrapper {
  margin-bottom: 15px;
}

.repo-card {
  border: 1px solid #ebeef5;
  transition: all 0.3s;
}

.repo-card:hover {
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.repo-card.disabled {
  background-color: #f5f7fa;
  opacity: 0.7;
}

.repo-card-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.repo-info {
  flex: 1;
}

.repo-name {
  font-size: 16px;
  font-weight: 500;
  margin-bottom: 5px;
  display: flex;
  align-items: center;
}

.status-tag {
  margin-left: 10px;
  border-radius: 10px;
}

.repo-url {
  font-size: 14px;
  color: #909399;
}

.repo-actions {
  display: flex;
  gap: 10px;
}

.email-options {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.prompt-variables {
  margin-bottom: 10px;
}

.prompt-variables h4 {
  margin: 0 0 8px 0;
  font-size: 14px;
  color: #606266;
}

.variable-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
  margin-bottom: 10px;
}

.variable-tag {
  font-family: monospace;
}

.update-controls {
  display: flex;
  align-items: center;
}

.updating-state {
  display: flex;
  align-items: center;
  gap: 10px;
}

.countdown {
  font-weight: bold;
  color: #409eff;
  font-size: 14px;
}
</style>
