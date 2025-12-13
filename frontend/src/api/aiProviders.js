// frontend/src/api/aiProviders.js
// AI提供商管理相关API调用
import request from '@/utils/request'; // 导入封装好的axios实例

/**
 * 获取所有AI提供商列表
 * @returns {Promise} 返回AI提供商列表数据
 */
export function getAIProviders() {
  return request({
    url: '/ai-providers',
    method: 'get'
  });
}

/**
 * 创建新AI提供商
 * @param {Object} data - AI提供商信息
 * @returns {Promise} 返回创建的AI提供商数据
 */
export function createAIProvider(data) {
  return request({
    url: '/ai-providers',
    method: 'post',
    data
  });
}

/**
 * 更新AI提供商信息
 * @param {number} id - AI提供商ID
 * @param {Object} data - AI提供商更新信息
 * @returns {Promise} 返回更新后的AI提供商数据
 */
export const updateAIProvider = (id, data) => {
  return request({
    url: `/ai-providers/${id}`,
    method: 'put',
    data
  })
}

/**
 * 获取包含实际API密钥的AI提供商信息
 * @param {number} id - AI提供商ID
 * @returns {Promise} 返回包含完整API密钥的AI提供商数据
 */
export const revealAIProviderKey = (id) => {
  return request({
    url: `/ai-providers/${id}/reveal-key`,
    method: 'get'
  })
}

/**
 * 删除AI提供商
 * @param {number} id - AI提供商ID
 * @returns {Promise} 返回删除结果
 */
export function deleteAIProvider(id) {
  return request({
    url: `/ai-providers/${id}`,
    method: 'delete'
  });
}

/**
 * 测试AI提供商连接
 * @param {Object} data - AI提供商配置信息
 * @returns {Promise} 返回连接测试结果
 */
export function testAIProvider(data) {
  return request({
    url: '/ai-providers/test',
    method: 'post',
    data
  });
}
