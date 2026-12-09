import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import { membershipApi } from '@/api/membership'
import type { MembershipConfig, Order, PurchaseResult } from '@/types'
import { useAuthStore } from './auth'
import { useUiStore } from './ui'

export type PayStage = 'idle' | 'creating' | 'waiting' | 'paid' | 'failed'

export const useMembershipStore = defineStore('membership', () => {
  const config = ref<MembershipConfig | null>(null)
  const order = ref<Order | null>(null)
  const stage = ref<PayStage>('idle')
  const error = ref('')
  let timer: number | null = null
  let polls = 0

  const tiers = computed(() => config.value?.tiers ?? [])

  async function fetchConfig(): Promise<MembershipConfig> {
    const data = await membershipApi.config()
    config.value = data
    return data
  }

  function stopPolling(): void {
    if (timer !== null) {
      window.clearInterval(timer)
      timer = null
    }
  }

  function reset(): void {
    stopPolling()
    stage.value = 'idle'
    order.value = null
    error.value = ''
    polls = 0
  }

  async function syncOrderStatus(): Promise<void> {
    if (!order.value?.orderNo) return
    const latest = await membershipApi.orderStatus(order.value.orderNo)
    order.value = { ...order.value, ...latest }
    if (latest.status === 'paid') {
      stopPolling()
      stage.value = 'paid'
      const auth = useAuthStore()
      const ui = useUiStore()
      await auth.refreshUser().catch(() => undefined)
      ui.success('会员已开通，权益立即生效')
    } else if (latest.status === 'failed') {
      stopPolling()
      stage.value = 'failed'
      error.value = '支付未完成，请重试'
    }
  }

  function startPolling(): void {
    stopPolling()
    polls = 0
    timer = window.setInterval(() => {
      polls += 1
      if (polls > 60) {
        stopPolling()
        stage.value = 'failed'
        error.value = '支付确认超时，请稍后查询订单'
        return
      }
      void syncOrderStatus().catch(() => undefined)
    }, 2000)
  }

  async function purchase(type: 'member' | 'vip'): Promise<PurchaseResult> {
    const ui = useUiStore()
    reset()
    stage.value = 'creating'
    try {
      const result = await membershipApi.purchase({
        type,
        redirectUrl: `${window.location.origin}/membership?result=paid`,
      })
      order.value = result as unknown as Order
      if (result.payType === 'wechat_h5' && result.h5Url) {
        // 真实微信 H5 支付：跳转微信收银台，回跳后由订单号继续轮询
        window.location.href = result.h5Url
      } else {
        stage.value = 'waiting'
        startPolling()
        ui.info('请在微信中完成支付，页面将自动更新')
      }
      return result
    } catch (err) {
      stage.value = 'failed'
      error.value = err instanceof Error ? err.message : '下单失败，请重试'
      throw err
    }
  }

  /** 测试环境：模拟支付成功，便于完整走通状态流 */
  async function mockPay(): Promise<void> {
    if (!order.value?.orderNo) return
    stage.value = 'waiting'
    await membershipApi.mockPaySuccess({ orderNo: order.value.orderNo })
    await syncOrderStatus()
  }

  return {
    config,
    order,
    stage,
    error,
    tiers,
    fetchConfig,
    purchase,
    mockPay,
    syncOrderStatus,
    reset,
    stopPolling,
  }
})
