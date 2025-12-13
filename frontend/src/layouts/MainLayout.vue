<template>
  <el-container class="main-layout">
    <!-- 1. 左侧边栏 -->
    <el-aside width="200px" class="main-aside">
      <div class="logo-area">
        <span class="logo-title">GitWatcher</span>
      </div>
      <SideMenu />
    </el-aside>

    <el-container>
      <!-- 2. 顶部 Header -->
      <el-header class="main-header">
        <div class="header-left-menu">
          <!-- 左侧可以放置其他内容 -->
        </div>
        <div class="header-right-menu">
          <!-- 下拉菜单 -->
          <el-dropdown @command="handleDropdownCommand" placement="bottom-end">
            <div class="avatar-container">
              <el-avatar 
                :size="40" 
                :src="userAvatar" 
                class="user-avatar"
              />
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="logout">
                  <el-icon><SwitchButton /></el-icon>
                  <span>退出登录</span>
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>

      <!-- 3. 主内容区 -->
      <el-main class="main-content">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import SideMenu from '@/components/SideMenu.vue'
import { getProfile } from '@/api/auth'
import { ElMessage } from 'element-plus'
import { SwitchButton } from '@element-plus/icons-vue'
import { useI18n } from 'vue-i18n'

const { t } = useI18n();

// const router = useRouter()
const username = ref('User')
const userAvatar = ref('https://cube.elemecdn.com/3/7c/3ea6beec64369c2642b92c6726f1epng.png')

onMounted(async () => {
  try {
    const response = await getProfile()
    username.value = response.data.username
    // 如果用户有自定义头像，使用自定义头像
    if (response.data.avatarUrl) {
      // 检查是否是相对路径（本地上传的头像）
      if (response.data.avatarUrl.startsWith('/')) {
        userAvatar.value = response.data.avatarUrl
      } else {
        userAvatar.value = response.data.avatarUrl
      }
    }
  } catch (error) {
    ElMessage.error(t('auth.fetch_profile_failed'))
    console.error('Failed to fetch user profile:', error)
  }
})

const handleLogout = () => {
  localStorage.removeItem('token')
  window.location.reload()
}

// 处理下拉菜单命令
const handleDropdownCommand = (command) => {
  if (command === 'logout') {
    // 退出登录
    handleLogout()
  }
}
</script>

<style scoped>
.main-layout {
  height: 100vh;
}
.main-aside {
  background-color: #304156; /* This color is now controlled by SideMenu.vue */
  display: flex;
  flex-direction: column;
}
.logo-area {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: rgba(0,0,0,0.2); /* A slightly darker shade for the logo area */
}
.logo-title {
  color: #fff;
  font-size: 20px;
  font-weight: 600;
}
.main-header {
  border-bottom: 1px solid #dcdfe6;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 20px;
}

.header-left-menu {
  display: flex;
  align-items: center;
}

.avatar-container {
  cursor: pointer;
  transition: transform 0.2s;
}

.avatar-container:hover {
  transform: scale(1.05);
}

.user-avatar {
  border: 2px solid #409eff;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.header-right-menu {
  display: flex;
  align-items: center;
}

.welcome-message {
  margin-right: 16px;
  color: #606266;
}
.main-content {
  background-color: #f0f2f5;
  padding: 20px;
}

.github-button {
  font-size: 12px;
  padding: 0 8px;
}

.github-icon {
  margin-right: 4px;
  display: inline-block;
  vertical-align: middle;
  width: 16px;
  height: 16px;
}
</style>
