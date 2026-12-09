import { apiGet, apiPost } from './request'
import type { MembershipConfig, Order, PurchaseResult } from '@/types'

export const membershipApi = {
  config: () => apiGet<MembershipConfig>('/membership/config'),

  /** H5 创建订单 + 微信支付下单；PC 端沿用同一入口 */
  purchase: (data: { type: 'member' | 'vip'; redirectUrl?: string }) =>
    apiPost<PurchaseResult>('/membership/h5-purchase', data),

  orderStatus: (orderNo: string) =>
    apiGet<Order>('/membership/order/status', { orderNo }),

  mockPaySuccess: (data: { orderNo?: string; orderId?: number }) =>
    apiPost<Order & { membershipType?: string; membershipExpire?: string }>(
      '/membership/mock-pay-success',
      data,
    ),
}
