<template>
  <el-container class="main-layout">
    <!-- 侧边栏导航 -->
    <el-aside width="200px">
      <el-menu
        :default-active="activeMenu"
        class="el-menu-vertical-demo"
        router
      >
        <!-- Logo区域 -->
        <div class="logo-container">
          <h3>GitWatcher</h3>
        </div>
        <!-- 仪表盘菜单 -->
        <el-menu-item index="/">
          <el-icon><DataAnalysis /></el-icon>
          <span>{{ t('menu.dashboard') }}</span>
        </el-menu-item>
        <!-- 系统设置菜单 -->
        <el-menu-item index="/settings">
          <el-icon><Setting /></el-icon>
          <span>{{ t('menu.settings') }}</span>
        </el-menu-item>
      </el-menu>
    </el-aside>
    <!-- 主内容区域 -->
    <el-container>
      <!-- 顶部导航栏 -->
      <el-header class="header">
        <div></div>
        <div class="user-info">
          <!-- 欢迎信息 -->
          <span>你好, {{ authStore.user?.username }}</span>
          <!-- 用户下拉菜单 -->
          <el-dropdown @command="handleCommand">
            <span class="el-dropdown-link">
              <el-avatar icon="UserFilled" size="small" />
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>
      <!-- 路由视图，显示当前页面内容 -->
      <el-main>
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
// 导入Vue相关API
import { computed } from 'vue' // 计算属性
import { useRoute } from 'vue-router' // 路由信息
import { useAuthStore } from '@/stores/auth' // 身份验证状态管理
import { ElMessageBox } from 'element-plus' // 确认对话框
import { useI18n } from 'vue-i18n' // 国际化

const { t } = useI18n();

// 初始化路由和状态管理
const route = useRoute()
const authStore = useAuthStore()

// 计算当前激活的菜单，基于当前路由路径
const activeMenu = computed(() => route.path)

/**
 * 处理下拉菜单命令
 * @param {string} command - 命令字符串
 */
const handleCommand = (command) => {
  if (command === 'logout') {
    // 显示退出登录确认对话框
    ElMessageBox.confirm(t('auth.logout_confirm'), t('auth.warning'), {
      confirmButtonText: t('auth.confirm'),
      cancelButtonText: t('auth.cancel'),
      type: 'warning',
    })
      .then(() => {
        authStore.logout() // 调用退出登录方法
      })
      .catch(() => {
        // 用户取消了操作
      })
  }
}
</script>

<style scoped>
/* 主布局样式 */
.main-layout {
  height: 100vh; /* 全屏高度 */
}

/* 垂直菜单样式 */
.el-menu-vertical-demo {
  height: 100%; /* 菜单高度占满侧边栏 */
}

/* Logo容器样式 */
.logo-container {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 60px;
  background-color: #ffffff;
}

/* 顶部导航栏样式 */
.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid #dcdfe6; /* 底部边框 */
}

/* 用户信息样式 */
.user-info {
  display: flex;
  align-items: center;
}

/* 欢迎文本样式 */
.user-info > span {
  margin-right: 15px;
}

/* 下拉菜单链接样式 */
.el-dropdown-link {
  cursor: pointer;
  display: flex;
  align-items: center;
}
</style>
