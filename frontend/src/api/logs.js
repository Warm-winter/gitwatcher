import request from '@/utils/request';

// 获取所有日志
export function getLogs() {
  return request({
    url: '/logs',
    method: 'get'
  });
}

// 根据项目ID获取日志
export function getLogsByProjectId(projectId) {
  return request({
    url: `/logs/project/${projectId}`,
    method: 'get'
  });
}

// 获取日志详情
export function getLogDetail(id) {
  return request({
    url: `/logs/${id}`,
    method: 'get'
  });
}

// 更新日志设置
export function updateLogSettings(settings) {
  return request({
    url: '/logs/settings',
    method: 'put',
    data: settings
  });
}

// 获取日志设置
export function getLogSettings() {
  return request({
    url: '/logs/settings',
    method: 'get'
  });
}
