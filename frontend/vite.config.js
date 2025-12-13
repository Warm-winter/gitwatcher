import { fileURLToPath, URL } from 'node:url'

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [
    vue(),
  ],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    }
  },
  server: {
    host: '0.0.0.0',
    port: 5174, // 前端开发服务器端口
    proxy: {
      // 代理API请求
      '/api': {
        target: 'http://127.0.0.1:9528',
        changeOrigin: true,
      },
      // 代理上传文件的访问请求
      '/uploads': {
        target: 'http://127.0.0.1:9528',
        changeOrigin: true,
      }
    }
  }
})
