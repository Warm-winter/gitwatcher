<script setup>
import { ref, reactive, onMounted } from 'vue';
import { ElMessage } from 'element-plus';
import { Edit } from '@element-plus/icons-vue';
import { useI18n } from 'vue-i18n';
import { updateUser, getProfile } from '@/api/auth';

// 账户设置表单数据
const accountForm = reactive({
  username: '',
  newPassword: '',
  confirmPassword: ''
});

// 表单引用
const { t } = useI18n();
const accountFormRef = ref();
const fileInputRef = ref();
const avatarUrl = ref('https://cube.elemecdn.com/3/7c/3ea6beec64369c2642b92c6726f1epng.png');

// 组件挂载时获取当前用户信息
onMounted(async () => {
  try {
    const response = await getProfile();
    if (response.code === 200) {
      accountForm.username = response.data.username;
      if (response.data.avatarUrl) {
        avatarUrl.value = response.data.avatarUrl;
      }
    }
  } catch (error) {
    ElMessage.error(t('auth.fetch_profile_failed'));
    console.error('Failed to fetch user profile:', error);
  }
});

// 保存账户设置（包括昵称和密码）
const saveAccountSettings = async () => {
  if (accountForm.newPassword && accountForm.newPassword !== accountForm.confirmPassword) {
    ElMessage.error(t('account.password_mismatch'));
    return;
  }
  
  try {
    const response = await updateUser(accountForm);
    
    if (response.code === 200) {
      ElMessage.success(t('account.save_success'));
      accountForm.newPassword = '';
      accountForm.confirmPassword = '';
    } else {
      ElMessage.error(response.message || t('account.save_failed'));
    }
  } catch (error) {
    ElMessage.error(t('account.save_failed'));
    console.error('Failed to save account settings:', error);
  }
};

// 头像上传功能
const handleAvatarUpload = async (event) => {
  const file = event.target.files[0];
  if (!file) return;

  const allowedTypes = ['image/jpeg', 'image/png', 'image/gif'];
  if (!allowedTypes.includes(file.type)) {
    ElMessage.error(t('account.only_jpg_png_gif'));
    return;
  }

  if (file.size > 2 * 1024 * 1024) {
    ElMessage.error(t('account.max_size_2mb'));
    return;
  }

  const formData = new FormData();
  formData.append('avatar', file);

  try {
    const response = await fetch('/api/user/avatar', {
      method: 'POST',
      body: formData,
      headers: {
        'Authorization': `Bearer ${localStorage.getItem('token')}`
      }
    });

    const result = await response.json();
    
    if (result.code === 200) {
      avatarUrl.value = result.data.avatarUrl;
      // Optional: emit an event to update the main layout's avatar
      ElMessage.success(t('account.avatar_upload_success'));
    } else {
      ElMessage.error(result.message || t('account.avatar_upload_failed'));
    }
  } catch (error) {
    ElMessage.error(t('account.avatar_upload_failed'));
    console.error('Failed to upload avatar:', error);
  }
};

const triggerFileInput = () => {
  fileInputRef.value?.click();
};
</script>

<template>
  <div class="tab-content">
    <!-- 头像上传区域 -->
    <div class="avatar-upload-section">
      <div class="avatar-preview-container">
        <img 
          :src="avatarUrl" 
          alt="用户头像" 
          class="avatar-preview"
          @click="triggerFileInput"
        />
        <div class="avatar-overlay" @click="triggerFileInput">
          <el-icon><Edit /></el-icon>
          <span>{{ t('account.click_to_change') }}</span>
        </div>
      </div>
      <input 
        ref="fileInputRef"
        type="file" 
        accept="image/*" 
        @change="handleAvatarUpload"
        style="display: none;"
      />
    </div>
    
    <el-form 
      ref="accountFormRef" 
      :model="accountForm" 
      label-width="120px" 
      style="max-width: 500px; margin: 0 auto;"
    >
      <el-form-item :label="t('account.nickname')">
        <el-input v-model="accountForm.username" :placeholder="t('account.nickname_placeholder')" />
      </el-form-item>
      <el-form-item :label="t('account.new_password')">
        <el-input 
          v-model="accountForm.newPassword" 
          type="password"
          show-password
          :placeholder="t('account.new_password_placeholder')"
        />
      </el-form-item>
      <el-form-item :label="t('account.confirm_password')">
        <el-input 
          v-model="accountForm.confirmPassword" 
          type="password"
          show-password
          :placeholder="t('account.confirm_password_placeholder')"
        />
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="saveAccountSettings">{{ t('account.save') }}</el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<style scoped>
.tab-content {
  padding: 20px;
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
