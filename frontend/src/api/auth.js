import request from '@/utils/request';

/**
 * 登录API调用
 * @param {object} credentials 包含 username 和 password 的对象
 * @returns Promise
 */
export function login(credentials) {
  return request({
    url: '/login',
    method: 'post',
    // 关键改动：明确指定请求头，确保发送的是JSON格式
    headers: {
      'Content-Type': 'application/json'
    },
    // `data` 属性会将 credentials 对象自动序列化为 JSON 字符串
    data: credentials
  });
}

// 获取用户信息的接口
export function getProfile() {
  return request({
    url: '/user/profile',
    method: 'get'
  });
}

// 更新用户信息的接口
export function updateUser(data) {
  return request({
    url: '/user/profile',
    method: 'put',
    data
  });
}
