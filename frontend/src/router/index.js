// src/router/index.js
// 路由配置文件，定义应用的所有路由和导航规则
import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth' // 导入身份验证状态管理

// 导入布局和视图组件
import MainLayout from '@/layouts/MainLayout.vue' // 主布局组件，包含侧边栏和顶部导航
import LoginView from '../views/LoginView.vue' // 登录页面
import DashboardView from '../views/DashboardView.vue' // 仪表盘页面
import NotFoundView from '../views/NotFoundView.vue' // 404页面

// 创建路由实例
const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL), // 使用HTML5历史模式
  routes: [
    {
      // 登录路由
      path: '/login',
      name: 'login',
      component: LoginView,
      meta: { requiresAuth: false } // 不需要身份验证
    },
    {
      // 主布局路由，所有需要身份验证的页面都作为其子路由
      path: '/',
      component: MainLayout,
      meta: { requiresAuth: true }, // 此路由下所有子路由都需要身份验证
      redirect: '/dashboard', // 访问根路径时默认重定向到仪表盘
      children: [
        {
          // 仪表盘路由
          path: 'dashboard',
          name: 'dashboard',
          component: DashboardView
        },
        {
          // 仓库管理路由
          path: 'repositories',
          name: 'repositories',
          // 懒加载组件，提高初始加载性能
          component: () => import('../views/RepositoriesView.vue')
        },
        {
          // AI提供商管理路由
          path: 'ai-providers',
          name: 'ai-providers',
          component: () => import('../views/AIProvidersView.vue')
        },
        {
          // 系统设置路由
          path: 'settings',
          name: 'settings',
          component: () => import('../views/SettingsView.vue')
        },
        {
          // 日志管理路由
          path: 'logs',
          name: 'logs',
          component: () => import('../views/LogsView.vue')
        },
        {
          // 日志详情路由
          path: 'logs/:id',
          name: 'log-detail',
          component: () => import('../views/LogDetailView.vue'),
          props: true // 将路由参数作为组件props传递
        },
        {
          // 邮件配置路由
          path: 'email-config',
          name: 'email-config',
          component: () => import('../views/EmailConfigView.vue')
        }
      ]
    },
    // 404路由，匹配所有未定义的路径
    {
      path: '/:pathMatch(.*)*',
      name: 'NotFound',
      component: NotFoundView
    }
  ]
})

// 全局导航守卫，用于处理身份验证和路由重定向
router.beforeEach((to, from, next) => {
  const authStore = useAuthStore(); // 获取身份验证状态
  const isAuthenticated = authStore.isAuthenticated; // 检查用户是否已登录

  if (to.meta.requiresAuth && !isAuthenticated) {
    // 如果路由需要身份验证但用户未登录，重定向到登录页
    next({ name: 'login' });
  } else if (to.name === 'login' && isAuthenticated) {
    // 如果用户已登录且尝试访问登录页，重定向到仪表盘
    next({ name: 'dashboard' });
  } else {
    // 其他情况，允许正常导航
    next();
  }
});

export default router
