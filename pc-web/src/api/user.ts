import { apiGet, apiPost } from './request'
import type {
  Notice,
  ProfileData,
  User,
  VerificationStatus,
} from '@/types'
import type { SmsType } from './auth'

export const userApi = {
  profile: () => apiGet<ProfileData>('/user/profile'),

  updateProfile: (name: string) => apiPost<{ user: User }>('/user/profile', { name }),

  myNotices: () => apiGet<{ notices: Notice[] }>('/user/notices'),

  wishes: () =>
    apiGet<{ notices: Notice[]; wishIds: number[] }>('/user/wishes'),

  toggleWish: (noticeId: number | string) =>
    apiPost<{ isWished: boolean; noticeId: number }>('/user/wish/toggle', { noticeId }),

  wishIds: () => apiGet<{ wishIds: number[] }>('/user/wish/ids'),

  block: (payload: { targetUserId?: number | string; noticeId?: number | string }) =>
    apiPost<null>('/user/block', payload),

  deleteAccount: (code: string) => apiPost<{ deletedUserId: number }>('/user/deleteAccount', { code }),

  verify: (data: { realName: string; idCardNo: string }) =>
    apiPost<{ user: User }>('/user/verify', data),

  verifyStatus: () => apiGet<VerificationStatus>('/user/verify/status'),

  /** 注销前发送验证码，复用认证模块 */
  sendDeleteCode: (phone: string) =>
    apiPost<null>('/auth/send-sms', { phone, type: 'delete_account' as SmsType }),
}
