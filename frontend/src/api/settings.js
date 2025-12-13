// frontend/src/api/settings.js
// 系统设置相关API调用
import request from '@/utils/request' // 导入封装好的axios实例

/**
 * 获取系统设置
 * @returns {Promise} 返回系统设置数据
 */
export function getSettings() {
  return request({
    url: '/settings',
    method: 'get'
  })
}

/**
 * 更新系统设置
 * @param {Object} data - 设置数据
 * @returns {Promise} 返回更新结果
 */
export function updateSettings(data) {
  return request({
    url: '/settings',
    method: 'post',
    data
  });
}

/**
 * 测试邮件发送配置
 * @param {Object} data - 邮件配置
 * @returns {Promise} 返回测试结果
 */
export function testEmail(data) {
  return request({
    url: '/settings/test-email',
    method: 'post',
    data
  });
}

/**
 * 备份系统配置
 * @param {Array} modules - 要备份的模块列表
 * @returns {Promise} 触发文件下载
 */
export function backupSettings(modules) {
  return request({
    url: '/settings/backup',
    method: 'get',
    params: { modules },
    responseType: 'blob', // 重要：设置响应类型为blob，用于文件下载
  }).then(response => {
    // 创建临时URL和a标签来触发文件下载
    const url = window.URL.createObjectURL(new Blob([response]));
    const link = document.createElement('a');
    // 生成文件名，格式为 Gitwatcher-YYYYMMDD.zip
    const filename = `Gitwatcher-${new Date().toISOString().slice(0, 10).replace(/-/g, '')}.zip`;
    link.href = url;
    link.setAttribute('download', filename); // 设置下载属性
    document.body.appendChild(link);
    link.click(); // 触发点击下载
    document.body.removeChild(link); // 移除临时元素
    window.URL.revokeObjectURL(url); // 释放URL对象
  });
}

/**
 * 恢复系统配置
 * @param {FormData} formData - 包含备份文件的表单数据
 * @returns {Promise} 返回恢复结果
 */
export function restoreSettings(formData) {
  return request({
    url: '/settings/restore',
    method: 'post',
    data: formData,
    headers: {
      'Content-Type': 'multipart/form-data' // 重要：设置为multipart/form-data，用于文件上传
    }
  });
}

/**
 * 重置项目到初始状态
 * @returns {Promise} 返回重置结果
 */
export function resetProject() {
  return request({
    url: '/settings/reset-project',
    method: 'post'
  });
}
