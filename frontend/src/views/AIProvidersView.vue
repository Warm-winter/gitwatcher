<template>
  <div class="ai-providers-view-container">
    <el-card shadow="never" class="header-card">
      <div class="header-content">
        <h1 class="page-title">{{ t('ai_providers.title') }}</h1>
        <el-button type="primary" :icon="Plus" @click="handleAddProvider">
          {{ t('ai_providers.add_provider') }}
        </el-button>
      </div>
    </el-card>

    <div class="providers-list-container" v-loading="loading">
      <el-empty
        v-if="aiProviders.length === 0 && !loading"
        :description="t('ai_providers.no_providers')"
      >
        <el-button type="primary" @click="handleAddProvider">
          {{ t('ai_providers.add_first_provider') }}
        </el-button>
      </el-empty>
      
      <!-- AI提供商卡片列表 -->
      <div v-for="provider in aiProviders" :key="provider.id" class="provider-card-wrapper">
        <el-card class="provider-card">
          <div class="provider-card-content">
            <div class="provider-info">
              <div class="provider-name">{{ provider.name }}</div>
              <div class="provider-model">{{ provider.model_name }}</div>
              <div class="provider-url">{{ provider.api_base }}</div>
            </div>
            
            <div class="provider-actions">
              <el-button 
                type="primary" 
                size="small"
                @click="handleEditProvider(provider)"
              >
                {{ t('ai_providers.edit') }}
              </el-button>
              <el-button 
                type="danger" 
                size="small"
                @click="handleDeleteProvider(provider)"
              >
                {{ t('ai_providers.delete') }}
              </el-button>
            </div>
          </div>
        </el-card>
      </div>
    </div>
    
    <!-- 添加/编辑AI提供商对话框 -->
    <el-dialog 
      :title="dialogTitle" 
      v-model="dialogVisible" 
      width="600px"
      @close="handleDialogClose"
    >
      <el-form 
        :model="currentProvider" 
        :rules="providerRules" 
        ref="providerForm"
        label-width="120px"
      >
        <el-alert
        :title="t('ai_providers.only_openai_supported')"
        type="info"
        show-icon
        style="margin-bottom: 20px;"
      />
      
      <el-form-item :label="t('ai_providers.name')" prop="name">
        <el-input v-model="currentProvider.name" :placeholder="t('ai_providers.name_placeholder')" />
      </el-form-item>
      
      <el-form-item :label="t('ai_providers.api_base')" prop="api_base">
        <el-input v-model="currentProvider.api_base" :placeholder="t('ai_providers.api_base_placeholder')" />
        <div class="form-item-tip">{{ t('ai_providers.api_base_tip') }}</div>
      </el-form-item>
      
      <el-form-item :label="t('ai_providers.api_key')" prop="api_key">
        <el-input 
          v-model="currentProvider.api_key" 
          type="password"
          show-password
          :placeholder="t('ai_providers.api_key_placeholder')"
          @input="handleApiKeyChange"
        />
      </el-form-item>
      
      <el-form-item :label="t('ai_providers.model_name')" prop="model_name">
        <el-input v-model="currentProvider.model_name" :placeholder="t('ai_providers.model_name_placeholder')" />
      </el-form-item>
      </el-form>
      
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">{{ t('general.cancel') }}</el-button>
          <el-button 
            :type="testButton.type" 
            :loading="testButton.loading"
            :icon="testButton.icon"
            @click="testProviderConnection"
          >
            {{ testButton.text }}
          </el-button>
          <el-button type="primary" @click="submitProvider">{{ t('general.confirm') }}</el-button>
        </span>
      </template>
    </el-dialog>
    
    <!-- 删除确认对话框 -->
    <el-dialog 
      :title="t('ai_providers.confirm_delete')" 
      v-model="deleteDialogVisible" 
      width="300px"
    >
      <span>{{ t('ai_providers.confirm_delete_text', { name: providerToDelete.name }) }}</span>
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
import { Plus, Check, Close } from '@element-plus/icons-vue'
import { useI18n } from 'vue-i18n'

const { t } = useI18n()
import { 
  getAIProviders, 
  createAIProvider, 
  updateAIProvider, 
  deleteAIProvider,
  testAIProvider,
  revealAIProviderKey
} from '@/api/aiProviders'

// 数据响应式变量
const aiProviders = ref([])
const loading = ref(false)
const dialogVisible = ref(false)
const deleteDialogVisible = ref(false)
const isEditMode = ref(false)
const providerToDelete = ref({})

// 表单数据
const currentProvider = reactive({
  name: '',
  api_base: '',
  api_key: '',
  model_name: ''
})

// 跟踪API密钥是否被修改
const apiKeyModified = ref(false)

// 测试按钮状态
const testButton = reactive({
  type: 'primary',     // primary, success, danger
  text: t('ai_providers.test_connection'),        // 按钮文本
  icon: null,          // 图标
  loading: false       // 是否加载中
})

// 表单验证规则
const providerRules = {
  name: [
    { required: true, message: t('ai_providers.required_name'), trigger: 'blur' }
  ],
  api_base: [
    { required: true, message: t('ai_providers.required_api_base'), trigger: 'blur' }
  ],
  api_key: [
    { required: true, message: t('ai_providers.required_api_key'), trigger: 'blur' }
  ],
  model_name: [
    { required: true, message: t('ai_providers.required_model_name'), trigger: 'blur' }
  ]
}

// 计算属性
const dialogTitle = computed(() => {
  return isEditMode.value ? t('ai_providers.edit_provider') : t('ai_providers.add_provider')
})

// 方法
const fetchAIProviders = async () => {
  loading.value = true
  try {
    const response = await getAIProviders()
    aiProviders.value = response
  } catch (error) {
    ElMessage.error(t('ai_providers.fetch_failed'))
    console.error('Failed to fetch AI providers:', error)
  } finally {
    loading.value = false
  }
}

const handleAddProvider = () => {
  isEditMode.value = false
  resetCurrentProvider()
  dialogVisible.value = true
}

const handleEditProvider = async (provider) => {
  isEditMode.value = true
  Object.assign(currentProvider, provider)
  // 重置修改标记
  apiKeyModified.value = false
  
  // 如果API密钥是星号，但数据库中存在密钥，则获取实际的API密钥
  if (currentProvider.api_key === '********' && provider.has_api_key) {
    try {
      // 获取包含实际API密钥的提供商信息
      const response = await revealAIProviderKey(provider.id)
      currentProvider.api_key = response.api_key
    } catch (error) {
      console.error('Failed to reveal API key:', error)
      ElMessage.error('获取API密钥失败')
      currentProvider.api_key = ''
    }
  } else if (currentProvider.api_key === '********') {
    // 如果没有配置密钥，则清空字段
    currentProvider.api_key = ''
  }
  dialogVisible.value = true
}

const handleDeleteProvider = (provider) => {
  providerToDelete.value = provider
  deleteDialogVisible.value = true
}

const confirmDelete = async () => {
  try {
    await deleteAIProvider(providerToDelete.value.id)
    ElMessage.success(t('ai_providers.delete_success'))
    deleteDialogVisible.value = false
    fetchAIProviders()
  } catch (error) {
    ElMessage.error(t('ai_providers.delete_failed'))
    console.error('Failed to delete provider:', error)
  }
}

const submitProvider = async () => {
  try {
    if (isEditMode.value) {
      // 编辑模式：只有当API密钥被修改时才发送
      const updateData = {
        name: currentProvider.name,
        api_base: currentProvider.api_base,
        model_name: currentProvider.model_name
      }
      
      // 只有当API密钥不为空且被修改过时才更新
      if (currentProvider.api_key && apiKeyModified.value) {
        updateData.api_key = currentProvider.api_key
      }
      
      await updateAIProvider(currentProvider.id, updateData)
      ElMessage.success(t('ai_providers.update_success'))
    } else {
      // 新建模式：必须提供API密钥
      await createAIProvider(currentProvider)
      ElMessage.success(t('ai_providers.create_success'))
    }
    dialogVisible.value = false
    fetchAIProviders()
  } catch (error) {
    ElMessage.error(t('ai_providers.operation_failed'))
    console.error('Failed to submit provider:', error)
  }
}

const resetCurrentProvider = () => {
  Object.assign(currentProvider, {
    name: '',
    api_base: '',
    api_key: '',
    model_name: ''
  })
  apiKeyModified.value = false
}

const handleApiKeyChange = () => {
  apiKeyModified.value = true
}

const handleDialogClose = () => {
  resetCurrentProvider()
  // 重置测试按钮状态
  testButton.type = 'primary'
  testButton.text = '测试'
  testButton.icon = null
  testButton.loading = false
}

// 测试AI提供商连接
const testProviderConnection = async () => {
  // 验证表单数据
  if (!currentProvider.api_base || !currentProvider.api_key || !currentProvider.model_name) {
    ElMessage.warning('请填写完整的API信息')
    return
  }
  
  // 设置按钮为加载状态
  testButton.loading = true
  testButton.text = '测试中'
  
  try {
    const response = await testAIProvider({
      api_base: currentProvider.api_base,
      api_key: currentProvider.api_key,
      model_name: currentProvider.model_name
    })
    
    if (response.success) {
      // 测试成功
      testButton.type = 'success'
      testButton.text = '测试成功'
      testButton.icon = Check
      ElMessage.success(t('ai_providers.test_success'))
    } else {
      // 测试失败
      testButton.type = 'danger'
      testButton.text = '测试失败'
      testButton.icon = Close
      ElMessage.error(response.message || t('ai_providers.test_failed'))
    }
  } catch (error) {
    // 网络错误或其他异常
    testButton.type = 'danger'
    testButton.text = '测试失败'
    testButton.icon = Close
    ElMessage.error(t('ai_providers.error_occurred') + ': ' + (error.message || 'Unknown error'))
  } finally {
    // 恢复按钮状态（3秒后）
    setTimeout(() => {
      testButton.loading = false
      if (testButton.type !== 'success') {
        testButton.type = 'primary'
        testButton.text = '测试'
        testButton.icon = null
      }
    }, 3000)
  }
}

// 生命周期钩子
onMounted(() => {
  fetchAIProviders()
})
</script>

<style scoped>
.ai-providers-view-container {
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

.providers-list-container {
  padding: 20px;
  background-color: #fff;
  border-radius: 4px;
}

.provider-card-wrapper {
  margin-bottom: 15px;
}

.provider-card {
  border: 1px solid #ebeef5;
  transition: all 0.3s;
}

.provider-card:hover {
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.provider-card-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.provider-info {
  flex: 1;
}

.provider-name {
  font-size: 16px;
  font-weight: 500;
  margin-bottom: 5px;
}

.provider-model {
  font-size: 14px;
  color: #606266;
  margin-bottom: 5px;
}

.provider-url {
  font-size: 14px;
  color: #909399;
}

.provider-actions {
  display: flex;
  gap: 10px;
}

.provider-key {
  margin-bottom: 5px;
}

.key-display {
  font-size: 12px;
  color: #606266;
  font-weight: 500;
}

.key-configured {
  font-size: 12px;
  color: #67c23a;
  background-color: #f0f9ff;
  padding: 2px 6px;
  border-radius: 4px;
}

.key-missing {
  font-size: 12px;
  color: #f56c6c;
  background-color: #fef0f0;
  padding: 2px 6px;
  border-radius: 4px;
}

.form-item-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 5px;
}
</style>
