import request from './request'

// 发送短信验证码 (type: 'register' | 'login' | 'reset_password' | 'delete_account')
export function sendSms(phone, type = 'register') {
  return request({
    url: '/auth/send-sms',
    method: 'post',
    data: { phone, type }
  })
}

// 验证码注册（新用户）
export function verifyRegister(phone, code) {
  return request({
    url: '/auth/verify-register',
    method: 'post',
    data: { phone, code }
  })
}

// 手机号 + 密码登录（H5 端）
export function passwordLogin(phone, password) {
  return request({
    url: '/auth/password-login',
    method: 'post',
    data: { phone, password }
  })
}

// 忘记密码：短信验证后设置新密码
export function resetPassword(phone, code, password) {
  return request({
    url: '/auth/reset-password',
    method: 'post',
    data: { phone, code, password }
  })
}

// 退出登录（服务端吊销该账号全部 Token）
// 调用方通常会紧接着清空本地 token，所以这里在建请求时就带上凭证，
// 不能依赖请求拦截器稍后去读 localStorage
export function logout() {
  const token = localStorage.getItem('hg_user_token')
  return request({
    url: '/auth/logout',
    method: 'post',
    headers: token ? { Authorization: `Bearer ${token}` } : {}
  })
}
