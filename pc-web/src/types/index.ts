/** 统一响应包络：code=0 成功，其余为业务错误 */
export interface ApiEnvelope<T> {
  code: number
  msg: string
  data: T
}

export type MembershipKind = 'free' | 'member' | 'vip'

export interface User {
  id: number
  phone: string
  name: string
  gender?: string | null
  birthday?: string | null
  occupation?: string | null
  income?: number | null
  isPublicSector?: boolean | null
  height?: number | null
  weight?: number | null
  membershipType: MembershipKind | string
  membershipExpire: string | null
  isVerified: boolean
  idCardNameMasked?: string
  idCardNoMasked?: string
  verifiedAt?: string | null
  createdAt?: string | null
  noticeCount?: number
}

export interface AuthResult {
  user: User
  token: string
  expiresIn: number
  isNewUser?: boolean
}

export interface Quota {
  membershipType?: MembershipKind | string
  periodType?: 'month' | 'day' | string
  remaining?: number
  total?: number
  limitReached?: boolean
  [key: string]: unknown
}

export interface ProfileData {
  user: User
  quota: Quota
}

export interface Notice {
  id: number
  _id?: string
  userId: string
  publisherRole: string
  isPublisherVerified: boolean
  /** 已脱敏，如 138****1234 */
  phone: string
  name: string
  nickname?: string | null
  gender: string
  age: number
  socialAccount?: string
  workCity: string
  housingLocation: string
  occupation?: string | null
  income?: number | null
  education?: string
  isPublicSector?: boolean | null
  height?: number | null
  weight?: number | null
  images: string[]
  viewCount: number
  source?: string
  remark: string
  cardStyle?: string
  createdAt?: string | null
  isWished?: boolean
}

export interface NoticeListData {
  notices: Notice[]
  remaining?: number
  membershipType?: MembershipKind | string
  periodType?: string
  limitReached?: boolean
}

export interface NoticeFilters {
  gender?: string
  housingLocation?: string
  minAge?: number
  maxAge?: number
  minHeight?: number
  maxHeight?: number
  minWeight?: number
  maxWeight?: number
  income?: string
  education?: string
  isPublicSector?: boolean
  occupation?: string
  isVerified?: boolean
}

export interface ContactInfo {
  noticeId: number
  name: string
  phone: string
  socialAccount?: string
  isPublisherVerified: boolean
  publisherRealNameMasked?: string
}

export interface UploadResult {
  url: string
  urls: string[]
}

export interface VerificationStatus {
  isVerified: boolean
  idCardNameMasked?: string
  idCardNoMasked?: string
  verifiedAt?: string | null
}

export interface MembershipTier {
  key: MembershipKind | string
  name: string
  price: number | string
  durationDays?: number
  days?: number
  quota?: string
  desc?: string
  features?: string[]
  recommended?: boolean
  [key: string]: unknown
}

export interface MembershipConfig {
  prices?: Record<string, number | string>
  limits?: Record<string, unknown>
  tiers: MembershipTier[]
}

export type OrderStatus = 'pending' | 'paid' | 'failed'

export interface Order {
  id?: number
  orderId?: number
  orderNo: string
  transactionId?: string | null
  userId?: number | null
  type: MembershipKind | string
  amount: number | string
  status: OrderStatus
  createdAt?: string | null
  paidAt?: string | null
  payType?: 'wechat_h5' | 'mock' | string
  h5Url?: string
  isMock?: boolean
}

export interface PurchaseResult {
  orderId?: number
  orderNo: string
  amount: number | string
  type: MembershipKind | string
  payType: 'wechat_h5' | 'mock' | string
  h5Url?: string
  isMock: boolean
}

export type ToastKind = 'success' | 'error' | 'info' | 'warning'
