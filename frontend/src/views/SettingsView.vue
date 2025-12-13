<script setup>
// src/views/SettingsView.vue
import { ref } from 'vue';
import { Edit, InfoFilled, Tools } from '@element-plus/icons-vue';
import GeneralSettings from '@/components/settings/GeneralSettings.vue';
import AccountSettings from '@/components/settings/AccountSettings.vue';
import ProjectInfo from '@/components/settings/ProjectInfo.vue';

const activeTab = ref('general');
</script>

<template>
  <div class="settings-view-container">
    <el-card shadow="never">
      <template #header>
        <div class="card-header">
          <span>{{ $t('settings.title') }}</span>
        </div>
      </template>

      <el-tabs v-model="activeTab" class="settings-tabs">
        <el-tab-pane name="general">
          <template #label>
            <span class="tab-label">
              <el-icon><Tools /></el-icon> {{ $t('settings.tabs.general') }}
            </span>
          </template>
          <GeneralSettings />
        </el-tab-pane>

        <el-tab-pane name="account">
          <template #label>
            <span class="tab-label">
              <el-icon><Edit /></el-icon> {{ $t('settings.tabs.account') }}
            </span>
          </template>
          <AccountSettings />
        </el-tab-pane>

        <el-tab-pane name="info">
          <template #label>
            <span class="tab-label">
              <el-icon><InfoFilled /></el-icon> {{ $t('settings.tabs.info') }}
            </span>
          </template>
          <ProjectInfo />
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<style scoped>
.settings-view-container {
  padding: 20px;
}

.card-header {
  font-size: 18px;
  font-weight: 500;
}

.tab-label {
  display: flex;
  align-items: center;
}

.tab-label .el-icon {
  margin-right: 8px;
}

.tab-content {
  padding: 10px;
}

.avatar-upload-section {
  text-align: center;
  margin-bottom: 30px;
}

.avatar-preview-container {
  position: relative;
  display: inline-block;
  cursor: pointer;
}

.avatar-preview {
  width: 120px;
  height: 120px;
  border-radius: 50%;
  object-fit: cover;
  border: 3px solid #409eff;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
}

.avatar-preview-container:hover .avatar-preview {
  transform: scale(1.05);
}

.avatar-overlay {
  position: absolute;
  top: 0;
  left: 0;
  width: 120px;
  height: 120px;
  border-radius: 50%;
  background-color: rgba(0, 0, 0, 0.5);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: white;
  opacity: 0;
  transition: opacity 0.3s ease;
}

.avatar-preview-container:hover .avatar-overlay {
  opacity: 1;
}

.avatar-overlay .el-icon {
  font-size: 24px;
  margin-bottom: 4px;
}

.avatar-overlay span {
  font-size: 14px;
}
</style>
