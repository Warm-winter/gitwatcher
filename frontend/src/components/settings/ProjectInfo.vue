<template>
  <div class="tab-content project-info-container">
    <el-row justify="center">
      <el-col :span="24" class="text-center">
        <img src="/Gitwatcher.jpg" alt="项目Logo" class="project-logo" />
        <h1 class="project-title">Gitwatcher</h1>
        <p class="version-number">v1.0.0</p>
      </el-col>
    </el-row>

    <el-divider />

    <el-row class="info-row">
      <el-col :xs="24" class="info-col">
        <span class="info-label">{{ t('project_info.changelog') }}</span>
        <el-button @click="showChangelog = true">{{ t('project_info.view') }}</el-button>
      </el-col>
    </el-row>
    
    <el-row class="info-row">
      <el-col :xs="24" class="info-col">
        <span class="info-label">{{ t('project_info.license') }}</span>
        <el-tag type="success">{{ t('project_info.mit_license') }}</el-tag>
      </el-col>
    </el-row>
    
    <el-row class="info-row">
      <el-col :xs="24" class="info-col">
        <span class="info-label">{{ t('project_info.repo_link') }}</span>
        <a href="https://github.com/Warm-winter/gitwatcher" target="_blank" class="repo-link info-button">
          <img src="/github-mark.png" alt="GitHub" class="github-icon" />
        </a>
      </el-col>
    </el-row>

    <el-dialog v-model="showChangelog" :title="t('project_info.changelog')" width="60%">
      <div class="changelog-content">
        <h3>v1.0.0 ({{ t('project_info.version_release_date') }})</h3>
        <div class="changelog-section">
          <h4>{{ t('project_info.features') }}</h4>
          <ul>
            <li>{{ t('project_info.feature_1') }}</li>
            <li>{{ t('project_info.feature_2') }}</li>
            <li>{{ t('project_info.feature_3') }}</li>
            <li>{{ t('project_info.feature_4') }}</li>
            <li>{{ t('project_info.feature_5') }}</li>
            <li>{{ t('project_info.feature_6') }}</li>
            <li>{{ t('project_info.feature_7') }}</li>
            <li>{{ t('project_info.feature_8') }}</li>
            <li>{{ t('project_info.feature_9') }}</li>
            <li>{{ t('project_info.feature_10') }}</li>
          </ul>
        </div>
        
        <div class="changelog-section">
          <h4>{{ t('project_info.technical_stack') }}</h4>
          <div class="tech-stack">
            <div class="tech-column">
              <strong>{{ t('project_info.frontend') }}:</strong>
              <ul>
                <li>Vue 3</li>
                <li>Element Plus</li>
                <li>Vite</li>
                <li>Vue Router</li>
                <li>Pinia</li>
                <li>Vue I18n</li>
              </ul>
            </div>
            <div class="tech-column">
              <strong>{{ t('project_info.backend') }}:</strong>
              <ul>
                <li>Flask</li>
                <li>SQLite</li>
                <li>Flask-Migrate</li>
                <li>JWT</li>
                <li>APScheduler</li>
                <li>GitPython</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showChangelog = false">{{ t('general.cancel') }}</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { useI18n } from 'vue-i18n';

const { t } = useI18n();
const showChangelog = ref(false);
</script>

<style scoped>
.tab-content {
  padding: 20px 40px;
}

.project-info-container {
  max-width: 800px;
  margin: 0 auto;
}

.text-center {
  text-align: center;
}

.project-logo {
  width: 150px;
  height: 150px;
  border-radius: 50%;
  margin-bottom: 20px;
  object-fit: cover;
}

.project-title {
  font-size: 2.5rem;
  font-weight: bold;
  margin: 0;
}

.version-number {
  font-size: 1rem;
  color: #888;
  margin-top: 5px;
}

.info-row {
  margin-top: 20px;
  align-items: center;
}

.info-col {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 15px;
  width: 100%;
}

.info-label {
  font-size: 1rem;
  color: #606266;
}

.info-button {
  margin-left: auto;
}

.repo-link {
  display: inline-flex;
  align-items: center;
}

.github-icon {
  width: 32px;
  height: 32px;
  transition: transform 0.3s ease;
}

.repo-link:hover .github-icon {
  transform: scale(1.1);
}

/* 更新日志样式 */
.changelog-content {
  max-height: 60vh;
  overflow-y: auto;
}

.changelog-section {
  margin-bottom: 20px;
}

.changelog-section h4 {
  margin-top: 15px;
  margin-bottom: 10px;
  color: #303133;
  font-weight: 500;
}

.tech-stack {
  display: flex;
  flex-wrap: wrap;
  gap: 30px;
}

.tech-column {
  flex: 1;
  min-width: 200px;
}

.tech-column ul {
  margin-top: 5px;
  padding-left: 20px;
}

.tech-column li {
  margin-bottom: 5px;
  color: #606266;
}
</style>
