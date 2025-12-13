<script setup>
// src/views/EmailConfigView.vue
import { ref, reactive, onMounted } from 'vue';
import { ElMessage } from 'element-plus';
import { getSettings, updateSettings } from '@/api/settings';
import { useI18n } from 'vue-i18n';
import request, { CancelToken, isCancel } from '@/utils/request';

const { t } = useI18n();

// SMTP配置表单数据
const smtpForm = reactive({
  SMTP_SERVER: '',
  SMTP_PORT: 587,
  SMTP_USERNAME: '',
  SMTP_PASSWORD: '',
  SMTP_USE_TLS: true,
  SMTP_USE_SSL: false
});

// 测试邮件表单数据
const testEmailForm = reactive({
  recipient: ''
});

// 表单引用
const smtpFormRef = ref();
const testEmailFormRef = ref();

// 对话框控制
const testEmailDialogVisible = ref(false);

// 发送邮件状态
const isSending = ref(false);
const countdown = ref(60);
const countdownInterval = ref(null);
const cancelToken = ref(null);

// 获取SMTP配置
const fetchSmtpSettings = async () => {
  try {
    const response = await getSettings();
    // 将返回的设置映射到表单中
    response.forEach(setting => {
      if (setting.key in smtpForm) {
        if (setting.key === 'SMTP_PORT') {
          smtpForm[setting.key] = parseInt(setting.value) || 587;
        } else if (setting.key === 'SMTP_USE_TLS' || setting.key === 'SMTP_USE_SSL') {
          smtpForm[setting.key] = setting.value.toLowerCase() === 'true';
        } else {
          smtpForm[setting.key] = setting.value;
        }
      }
    });
  } catch (error) {
    ElMessage.error(t('email_config.fetch_failed'));
    console.error('Failed to fetch SMTP settings:', error);
  }
};

// 保存SMTP配置
const saveSmtpSettings = async () => {
  try {
    await updateSettings(smtpForm);
    ElMessage.success(t('email_config.save_success'));
  } catch (error) {
    ElMessage.error(t('email_config.save_failed'));
    console.error('Failed to save SMTP settings:', error);
  }
};

// 打开测试邮件对话框
const openTestEmailDialog = () => {
  testEmailDialogVisible.value = true;
};

// 中止发送测试邮件
const abortSendTestEmail = () => {
  try {
    // 取消正在发送的邮件请求
    if (cancelToken.value) {
      cancelToken.value.cancel('发送已中止');
    }
    
    // 清除倒计时
    clearInterval(countdownInterval.value);
    isSending.value = false;
    ElMessage.info(t('email_config.test_aborted'));
  } catch (error) {
    console.error('Failed to abort email sending:', error);
  }
};

// 发送测试邮件
const sendTestEmail = async () => {
  try {
    // 检查表单验证
    if (!testEmailForm.recipient) {
      ElMessage.error(t('email_config.recipient_required'));
      return;
    }
    
    // 设置发送状态
    isSending.value = true;
    countdown.value = 60;
    
    // 启动倒计时
    countdownInterval.value = setInterval(() => {
      countdown.value--;
      if (countdown.value <= 0) {
        clearInterval(countdownInterval.value);
        isSending.value = false;
      }
    }, 1000);
    
    // 发送测试邮件，使用取消令牌
    await request({
      url: '/settings/test-email',
      method: 'post',
      data: testEmailForm,
      cancelToken: new CancelToken(function executor(cancel) {
        cancelToken.value = { cancel };
      })
    });
    
    // 清除倒计时
    clearInterval(countdownInterval.value);
    isSending.value = false;
    
    ElMessage.success(t('email_config.test_success'));
    testEmailDialogVisible.value = false;
    // 重置表单
    testEmailForm.recipient = '';
  } catch (error) {
    // 清除倒计时
    clearInterval(countdownInterval.value);
    isSending.value = false;
    
    // 处理取消请求的情况
    if (isCancel(error)) {
      console.log('Request canceled:', error.message);
    } else {
      ElMessage.error(t('email_config.test_failed') + ': ' + (error.response?.data?.message || error.message));
      console.error('Failed to send test email:', error);
    }
  }
};

// 组件挂载时获取SMTP配置
onMounted(() => {
  fetchSmtpSettings();
});
</script>

<template>
  <div class="email-config-view-container">
    <el-card shadow="never">
      <template #header>
        <div class="card-header">
          <span>{{ t('email_config.title') }}</span>
        </div>
      </template>

      <div class="form-container">
        <el-form 
          ref="smtpFormRef"
          :model="smtpForm" 
          label-width="120px" 
          style="max-width: 500px"
        >
          <el-form-item :label="t('email_config.smtp_server')">
            <el-input 
              v-model="smtpForm.SMTP_SERVER" 
              :placeholder="t('email_config.smtp_server_placeholder')"
            />
          </el-form-item>
          
          <el-form-item :label="t('email_config.smtp_port')">
            <el-input-number 
              v-model="smtpForm.SMTP_PORT" 
              :min="1" 
              :max="65535" 
              controls-position="right"
            />
          </el-form-item>
          
          <el-form-item :label="t('email_config.username')">
            <el-input 
              v-model="smtpForm.SMTP_USERNAME" 
              :placeholder="t('email_config.username_placeholder')"
            />
          </el-form-item>
          
          <el-form-item :label="t('email_config.password')">
            <el-input 
              v-model="smtpForm.SMTP_PASSWORD" 
              type="password"
              show-password
              :placeholder="t('email_config.password_placeholder')"
            />
          </el-form-item>
          
          <el-form-item :label="t('email_config.use_tls')">
            <el-switch v-model="smtpForm.SMTP_USE_TLS" />
          </el-form-item>
          
          <el-form-item :label="t('email_config.use_ssl')">
            <el-switch v-model="smtpForm.SMTP_USE_SSL" />
          </el-form-item>
          
          <el-form-item>
            <el-button type="primary" @click="openTestEmailDialog">{{ t('email_config.test') }}</el-button>
            <el-button type="primary" @click="saveSmtpSettings">{{ t('email_config.save') }}</el-button>
          </el-form-item>
        </el-form>
      </div>
    </el-card>
    
    <!-- 测试邮件对话框 -->
    <el-dialog
      :title="t('email_config.test_dialog_title')"
      v-model="testEmailDialogVisible"
      width="400px"
    >
      <el-form
        ref="testEmailFormRef"
        :model="testEmailForm"
        label-width="80px"
      >
        <el-form-item
          :label="t('email_config.recipient_email')"
          prop="recipient"
          :rules="[{ required: true, message: t('email_config.recipient_required'), trigger: 'blur' }, { type: 'email', message: t('email_config.email_format_error'), trigger: 'blur' }]"
        >
          <el-input
            v-model="testEmailForm.recipient"
            :placeholder="t('email_config.recipient_placeholder')"
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="testEmailDialogVisible = false">{{ t('email_config.cancel') }}</el-button>
          <el-button v-if="!isSending" type="primary" @click="sendTestEmail">{{ t('email_config.send') }}</el-button>
          <div v-else class="sending-status">
            <span class="countdown">{{ countdown }}s</span>
            <el-button type="danger" @click="abortSendTestEmail">{{ t('email_config.abort') }}</el-button>
          </div>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.email-config-view-container {
  padding: 20px;
}

.card-header {
  font-size: 18px;
  font-weight: 500;
}

.form-container {
  padding: 20px 0;
}

.dialog-footer {
  display: flex;
  align-items: center;
  gap: 10px;
}

.sending-status {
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
