// frontend/src/utils/request.js
// API请求工具，封装axios实例，统一处理请求和响应

import axios from 'axios'; // 导入axios库
import { ElMessage } from 'element-plus'; // 导入Element Plus的消息组件，用于错误提示

// 1. 创建全局axios实例
const service = axios.create({
  baseURL: '/api', // API基础URL，所有请求都会加上这个前缀
  timeout: 60000 // 请求超时时间，60秒后未响应则自动取消
});

// 导出CancelToken，用于取消请求
export const CancelToken = axios.CancelToken;

// 导出isCancel方法，用于检查请求是否被取消
export const isCancel = axios.isCancel;

// 2. 请求拦截器：在发送请求前做处理
// 主要用于添加认证token到请求头

service.interceptors.request.use(
  config => {
    // 从localStorage获取token
    const token = localStorage.getItem('token');
    if (token) {
      // 如果token存在，添加到请求头的Authorization字段
      config.headers['Authorization'] = 'Bearer ' + token;
    }
    return config; // 返回处理后的配置
  },
  error => {
    // 请求错误处理
    console.log(error); // 调试用
    return Promise.reject(error); // 抛出错误
  }
);

// 3. 响应拦截器：对响应进行统一处理
// 主要用于处理成功响应和错误响应

service.interceptors.response.use(
  response => {
    // 直接返回响应的数据部分，简化调用处的代码
    return response.data;
  },
  error => {
    // 响应错误处理
    console.log('err' + error); // 调试用
    // 显示错误消息
    ElMessage({
      message: error.message || '请求失败',
      type: 'error',
      duration: 5 * 1000 // 消息显示5秒
    });
    return Promise.reject(error); // 抛出错误，让调用处可以处理
  }
);

// 4. 导出配置好的axios实例
export default service;
