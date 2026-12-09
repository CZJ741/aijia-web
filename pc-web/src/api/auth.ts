import { apiPost } from './request'
import type { AuthResult } from '@/types'

export type SmsType = 'register' | 'login' | 'reset_password' | 'delete_account'

export const authApi = {
  sendSms: (data: { phone: string; type: SmsType }) =>
    apiPost<null>('/auth/send-sms', data),

  verifyRegister: (data: { phone: string; code: string; wxCode?: string }) =>
    apiPost<AuthResult>('/auth/verify-register', data),

  passwordLogin: (data: { phone: string; password: string }) =>
    apiPost<AuthResult>('/auth/password-login', data),

  resetPassword: (data: { phone: string; code: string; password: string }) =>
    apiPost<null>('/auth/reset-password', data),

  logout: () => apiPost<null>('/auth/logout'),

  /** 小程序端预留：手机号 + 验证码登录 */
  smsLogin: (data: { phone: string; code: string }) =>
    apiPost<AuthResult>('/auth/sms-login', data),

  /** 小程序端预留：微信 code 换 openid */
  wxLogin: (data: { code: string }) => apiPost<AuthResult>('/auth/wx-login', data),
}
