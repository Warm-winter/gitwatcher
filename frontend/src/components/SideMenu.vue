<template>
  <el-menu
    :default-active="activeIndex"
    active-text-color="#ffd04b"
    background-color="#5A4E8E"
    class="side-menu"
    text-color="#fff"
    @select="handleSelect"
  >
    <el-menu-item index="/dashboard">
      <el-icon><Monitor /></el-icon>
      <span>{{ $t('menu.dashboard') }}</span>
    </el-menu-item>
    <el-menu-item index="/repositories">
      <el-icon><Files /></el-icon>
      <span>{{ $t('menu.repositories') }}</span>
    </el-menu-item>
    <el-menu-item index="/ai-providers">
      <el-icon><Operation /></el-icon>
      <span>{{ $t('menu.ai_providers') }}</span>
    </el-menu-item>
    <el-menu-item index="/logs">
      <el-icon><Document /></el-icon>
      <span>{{ $t('menu.logs') }}</span>
    </el-menu-item>
    <el-menu-item index="/email-config">
      <el-icon><Message /></el-icon>
      <span>{{ $t('menu.email_config') }}</span>
    </el-menu-item>
    <el-menu-item index="/settings">
      <el-icon><Setting /></el-icon>
      <span>{{ $t('menu.settings') }}</span>
    </el-menu-item>
  </el-menu>
</template>

<script setup>
import { ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {
  Monitor,
  Files,
  Operation,
  Document,
  Setting,
  Message
} from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()
const activeIndex = ref('/dashboard')

// 计算当前激活的菜单项
const getActiveIndex = (path) => {
  // 支持子路由匹配，如 /logs/123 应该匹配 /logs
  if (path.startsWith('/logs/')) {
    return '/logs'
  }
  return path
}

// 初始化时设置当前激活的菜单项
activeIndex.value = getActiveIndex(route.path)

// 监听路由变化，更新激活的菜单项
watch(
  () => route.path,
  (newPath) => {
    activeIndex.value = getActiveIndex(newPath)
  }
)

// 处理菜单项选择
const handleSelect = (index) => {
  router.push(index)
}
</script>

<style scoped>
.side-menu {
  height: 100%;
  border-right: none;
}
</style>
