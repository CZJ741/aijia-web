import request from './request'

// 发送短信验证码 (type: 'register' | 'delete_account' | 'login')
export function sendSms(phone, type = 'register') {
  return request({
    url: '/auth/send-sms',
    method: 'post',
    data: { phone, type }
  })
}

// 验证码注册/登录
export function verifyRegister(phone, code) {
  return request({
    url: '/auth/verify-register',
    method: 'post',
    data: { phone, code }
  })
}

// 手机号快捷登录（老用户或已有启事）
export function loginByPhone(phone) {
  return request({
    url: '/auth/login',
    method: 'post',
    data: { phone }
  })
}
