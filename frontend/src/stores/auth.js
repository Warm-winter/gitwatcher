// frontend/src/stores/auth.js
// 身份验证状态管理，使用Pinia进行状态管理

import { defineStore } from 'pinia';
import { login as apiLogin } from '@/api/auth'; // 导入登录API函数
import router from '@/router'; // 导入路由实例

// 定义身份验证store
export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('token') || null, // 从localStorage获取token，没有则为null
    error: null, // 存储登录错误信息
  }),
  getters: {
    // 判断用户是否已认证
    isAuthenticated: (state) => !!state.token, // 返回布尔值，表示用户是否已登录
  },
  actions: {
    /**
     * 用户登录操作
     * @param {Object} credentials - 登录凭证，包含email和password
     * @returns {Promise<void>}
     */
    async login(credentials) {
      this.error = null; // 清除之前的错误信息
      try {
        const data = await apiLogin(credentials); // 调用登录API
        
        const token = data.token; // 从响应中获取token
        this.token = token; // 更新状态中的token
        localStorage.setItem('token', token); // 将token存储到localStorage，实现持久化

      } catch (error) {
        // 处理登录错误
        this.error = error.response?.data?.message || '登录失败';
        this.token = null; // 清空token
        localStorage.removeItem('token'); // 从localStorage移除token
        throw new Error(this.error); // 抛出错误，供调用者处理
      }
    },
    /**
     * 用户登出操作
     */
    logout() {
      this.token = null; // 清空状态中的token
      localStorage.removeItem('token'); // 从localStorage移除token
      router.push('/login'); // 重定向到登录页面
    },
  },
});
