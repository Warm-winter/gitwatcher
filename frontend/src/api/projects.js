// frontend/src/api/projects.js
// 项目管理相关API调用
import request from '@/utils/request'; // 导入封装好的axios实例

/**
 * 获取所有项目列表
 * @returns {Promise} 返回项目列表数据
 */
export function getProjects() {
  return request({
    url: '/projects',
    method: 'get'
  });
}

/**
 * 创建新项目
 * @param {Object} data - 项目信息
 * @returns {Promise} 返回创建的项目数据
 */
export function createProject(data) {
  return request({
    url: '/projects',
    method: 'post',
    data
  });
}

/**
 * 获取特定项目详情
 * @param {number} id - 项目ID
 * @returns {Promise} 返回项目详情数据
 */
export function getProject(id) {
  return request({
    url: `/projects/${id}`,
    method: 'get'
  });
}

/**
 * 更新项目信息
 * @param {number} id - 项目ID
 * @param {Object} data - 项目更新信息
 * @returns {Promise} 返回更新后的项目数据
 */
export function updateProject(id, data) {
  return request({
    url: `/projects/${id}`,
    method: 'put',
    data
  });
}

/**
 * 删除项目
 * @param {number} id - 项目ID
 * @returns {Promise} 返回删除结果
 */
export function deleteProject(id) {
  return request({
    url: `/projects/${id}`,
    method: 'delete'
  });
}

/**
 * 启用项目
 * @param {number} id - 项目ID
 * @returns {Promise} 返回启用结果
 */
export function enableProject(id) {
  return request({
    url: `/projects/${id}/enable`,
    method: 'put'
  });
}

/**
 * 禁用项目
 * @param {number} id - 项目ID
 * @returns {Promise} 返回禁用结果
 */
export function disableProject(id) {
  return request({
    url: `/projects/${id}/disable`,
    method: 'put'
  });
}

/**
 * 手动触发项目更新
 * @param {number} id - 项目ID
 * @returns {Promise} 返回更新结果
 */
export function updateProjectNow(id) {
  return request({
    url: `/projects/${id}/update`,
    method: 'post'
  });
}

/**
 * 获取项目重试状态
 * @param {number} id - 项目ID
 * @returns {Promise} 返回项目重试状态数据
 */
export function getProjectRetryStatus(id) {
  return request({
    url: `/projects/${id}/retry-status`,
    method: 'get'
  });
}

/**
 * 取消项目重试
 * @param {number} id - 项目ID
 * @returns {Promise} 返回取消结果
 */
export function cancelProjectRetry(id) {
  return request({
    url: `/projects/${id}/cancel-retry`,
    method: 'post'
  });
}
