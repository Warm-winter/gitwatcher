<template>
  <div class="login-container">
    <div class="login-card-wrapper">
      <el-card class="login-card">
        <template #header>
          <div class="card-header">
            <span>GitWatcher 监控平台</span>
          </div>
        </template>
        <el-form
          ref="loginFormRef"
          :model="loginForm"
          :rules="loginRules"
          label-position="top"
          @keyup.enter="handleLogin"
        >
          <el-form-item :label="t('auth.username')" prop="username">
            <el-input 
              v-model="loginForm.username" 
              placeholder="默认: admin"
              :prefix-icon="User"
              size="large"
            ></el-input>
          </el-form-item>
          <el-form-item :label="t('auth.password')" prop="password">
            <el-input
              v-model="loginForm.password"
              type="password"
              placeholder="默认: admin"
              show-password
              :prefix-icon="Lock"
              size="large"
            ></el-input>
          </el-form-item>
          <el-form-item>
            <el-button 
              type="primary" 
              @click="handleLogin" 
              :loading="loading"
              class="login-button"
              size="large"
            >
              {{ t('auth.login') }}
            </el-button>
          </el-form-item>
        </el-form>
      </el-card>
    </div>
  </div>
</template>

<script setup>
// 1. 导入所需模块
import { ref } from 'vue';
import { useAuthStore } from '@/stores/auth';
import { useI18n } from 'vue-i18n';

import { ElMessage } from 'element-plus';
import { User, Lock } from '@element-plus/icons-vue'; // -> 修复点 1

const { t } = useI18n();

// 2. 初始化常量和响应式状态
const authStore = useAuthStore();
const loginFormRef = ref(null); // -> 修复点 2
const loading = ref(false); // -> 修复点 3

const loginForm = ref({
  username: 'admin',
  password: 'admin',
});

// -> 修复点 4
const loginRules = ref({
  username: [
    { required: true, message: t('auth.required_username'), trigger: 'blur' }
  ],
  password: [
    { required: true, message: t('auth.required_password'), trigger: 'blur' }
  ],
});

// 3. 定义登录处理函数
const handleLogin = async () => {
  if (!loginFormRef.value) return;

  // -> 修复点 5: 增加表单验证
  await loginFormRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true; // 开始加载
      try {
        await authStore.login(loginForm.value);
        window.location.reload(); // 刷新页面
      } catch (error) {
        ElMessage.error(error.message || t('auth.login_failed'));
        console.error('Login failed in component:', error);
      } finally {
        loading.value = false; // 结束加载
      }
    } else {
      console.log('error submit!');
      return false;
    }
  });
};
</script>

<style scoped>
@keyframes gradient-animation {
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(-20px) scale(0.98);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100vh;
  background: linear-gradient(-45deg, #3b82f6, #8b5cf6, #4f46e5, #1d4ed8);
  background-size: 600% 600%;
  animation: gradient-animation 18s ease infinite;
  overflow: hidden;
}

.login-card-wrapper {
  animation: fadeIn 0.7s ease-out forwards;
}

.login-card {
  width: 400px;
  border-radius: 16px; 
  background-color: rgba(255, 255, 255, 0.15);
  backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.2);
  box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
  color: white;
}

:deep(.el-card__header) {
  border-bottom: 1px solid rgba(255, 255, 255, 0.2);
}

.card-header {
  text-align: center;
  font-size: 22px;
  font-weight: 500;
}

:deep(.el-form-item__label) {
  color: #f0f0f0;
  font-weight: 500;
}

:deep(.el-input__wrapper) {
  background-color: rgba(0, 0, 0, 0.2);
  border: none;
  box-shadow: none !important;
  border-radius: 8px;
}

:deep(.el-input__inner) {
  color: white;
}
:deep(.el-input__inner:-webkit-autofill) {
  -webkit-box-shadow: 0 0 0 1000px rgba(0,0,0,0.2) inset !important;
  -webkit-text-fill-color: white !important;
}

:deep(.el-input__inner::placeholder) {
  color: #a0a0a0;
}

.login-button {
  width: 100%;
  border-radius: 8px;
  font-weight: 500;
  transition: all 0.2s ease;
}
</style>
