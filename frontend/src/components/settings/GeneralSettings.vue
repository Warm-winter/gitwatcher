<template>
  <div class="tab-content">
    <div class="setting-section">
      <h3 class="section-title">{{ t('general.language') }}</h3>
      <el-form label-position="top">
        <el-form-item :label="t('general.select_language')">
          <el-radio-group v-model="selectedLocale" @change="changeLocale">
          <el-radio-button label="zh-CN">{{ t('general.zh_cn') }}</el-radio-button>
          <el-radio-button label="zh-TW">{{ t('general.zh_tw') }}</el-radio-button>
          <el-radio-button label="en">{{ t('general.en') }}</el-radio-button>
        </el-radio-group>
        </el-form-item>
      </el-form>
    </div>

    <el-divider />

    <div class="setting-section">
      <h3 class="section-title">{{ t('general.backup_restore') }}</h3>
      <el-form label-position="top">
        <el-form-item :label="t('general.export_config')">
          <p class="description">{{ t('general.export_description') }}</p>
          <el-button type="primary" @click="openBackupDialog">{{ t('general.export') }}</el-button>
        </el-form-item>
        <el-form-item :label="t('general.import_config')">
          <p class="description">{{ t('general.import_description') }}</p>
          <el-button @click="triggerFileUpload">{{ t('general.import') }}</el-button>
          <input type="file" ref="fileInput" @change="handleFileImport" style="display: none;" accept=".zip" />
        </el-form-item>
      </el-form>
    </div>

    <!-- 导出配置对话框 -->
    <el-dialog v-model="backupDialogVisible" :title="t('general.select_export_config')" width="30%">
      <el-checkbox-group v-model="selectedBackupModules">
        <el-checkbox label="account">{{ t('general.account_info') }}</el-checkbox>
        <el-checkbox label="repositories">{{ t('general.repositories') }}</el-checkbox>
        <el-checkbox label="logs">{{ t('general.monitoring_logs') }}</el-checkbox>
        <el-checkbox label="ai_providers">{{ t('general.ai_models') }}</el-checkbox>
        <el-checkbox label="email_config">{{ t('general.email_settings') }}</el-checkbox>
      </el-checkbox-group>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="backupDialogVisible = false">{{ t('general.cancel') }}</el-button>
          <el-button type="primary" @click="handleBackup">{{ t('general.export') }}</el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 重置项目部分 -->
    <el-divider />

    <div class="setting-section">
      <h3 class="section-title">{{ t('general.reset_project') }}</h3>
      <el-form label-position="top">
        <el-form-item :label="t('general.reset_project')">
          <p class="description">{{ t('general.reset_project_description') }}</p>
          <el-button type="danger" @click="openResetDialog">{{ t('general.reset_now') }}</el-button>
        </el-form-item>
      </el-form>
    </div>

    <!-- 重置项目确认对话框 -->
    <el-dialog v-model="resetDialogVisible" :title="t('general.reset_project_confirm')" width="30%">
      <p>{{ t('general.reset_project_warning') }}</p>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="resetDialogVisible = false">{{ t('general.cancel') }}</el-button>
          <el-button type="danger" @click="handleReset">{{ t('general.confirm') }}</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { useI18n } from 'vue-i18n';
import { ElMessage, ElMessageBox } from 'element-plus';
import { backupSettings, restoreSettings, resetProject } from '@/api/settings';
import { useAuthStore } from '@/stores/auth';

const { locale, t } = useI18n();
const authStore = useAuthStore();
const selectedLocale = ref(locale.value);

const backupDialogVisible = ref(false);
const selectedBackupModules = ref(['account', 'repositories', 'logs', 'ai_providers', 'email_config']);
const fileInput = ref(null);

// 重置项目相关变量
const resetDialogVisible = ref(false);

const changeLocale = (newLocale) => {
  locale.value = newLocale;
  localStorage.setItem('locale', newLocale);
  ElMessage.success('语言已切换');
};

const openBackupDialog = () => {
  backupDialogVisible.value = true;
};

const handleBackup = async () => {
  if (selectedBackupModules.value.length === 0) {
    ElMessage.warning('请至少选择一个要导出的模块');
    return;
  }
  try {
    await backupSettings(selectedBackupModules.value);
    // 浏览器会自动处理文件下载
    ElMessage.success('配置导出成功！');
  } catch (error) {
    ElMessage.error('导出失败，请查看控制台日志');
    console.error('Backup failed:', error);
  } finally {
    backupDialogVisible.value = false;
  }
};

const triggerFileUpload = () => {
  fileInput.value.click();
};

const handleFileImport = (event) => {
  const files = event.target.files;
  if (!files || files.length === 0) {
    return;
  }
  const file = files[0];
  console.log('导入文件:', file.name);
  ElMessageBox.confirm(
        t('general.import_warning'),
        t('general.warning'),
        {
          confirmButtonText: t('general.confirm'),
          cancelButtonText: t('general.cancel'),
          type: 'warning',
        }
      ).then(async () => {
    const formData = new FormData();
    formData.append('file', file);
    try {
      const response = await restoreSettings(formData);
      if (response.code === 200) {
        ElMessage.success('配置恢复成功！应用即将刷新...');
        // 刷新页面或重新登录以应用所有更改
        setTimeout(() => {
          authStore.logout(); // 强制登出
          window.location.reload();
        }, 2000);
      } else {
        ElMessage.error(response.message || '恢复失败');
      }
    } catch (error) {
      ElMessage.error('恢复失败，请查看控制台日志');
      console.error('Restore failed:', error);
    }
  }).catch(() => {
    ElMessage.info(t('general.import_canceled'));
  });
  // 重置input，以便可以再次上传同名文件
  event.target.value = '';
};

// 打开重置项目确认对话框
const openResetDialog = () => {
  resetDialogVisible.value = true;
};

// 处理重置项目操作
const handleReset = async () => {
  try {
    const response = await resetProject();
    if (response.code === 200) {
      ElMessage.success(t('general.reset_success'));
      resetDialogVisible.value = false;
      // 重置成功后，强制登出并刷新页面
      setTimeout(() => {
        authStore.logout();
        window.location.reload();
      }, 1500);
    } else {
      ElMessage.error(response.message || t('general.reset_failure'));
    }
  } catch (error) {
    ElMessage.error(t('general.reset_failure'));
    console.error('Reset failed:', error);
  }
};
</script>

<style scoped>
.tab-content {
  padding: 20px;
  max-width: 800px;
  margin: 0 auto;
}
.setting-section {
  margin-bottom: 30px;
}
.section-title {
  font-size: 1.2rem;
  font-weight: 500;
  margin-bottom: 15px;
  border-left: 3px solid #409eff;
  padding-left: 10px;
}
.description {
  font-size: 0.9rem;
  color: #888;
  margin-top: 0;
  margin-bottom: 10px;
}
</style>
