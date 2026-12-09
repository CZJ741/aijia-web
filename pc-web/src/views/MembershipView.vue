<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { useRoute } from 'vue-router'
import { Crown, Check, Sparkles, LoaderCircle, RotateCcw, ShieldCheck } from 'lucide-vue-next'
import { useMembershipStore } from '@/stores/membership'
import { useAuthStore } from '@/stores/auth'
import { useUiStore } from '@/stores/ui'
import { requireAuth } from '@/composables/useAuthGuard'
import type { MembershipTier } from '@/types'
import BaseButton from '@/components/base/BaseButton.vue'

const membership = useMembershipStore()
const auth = useAuthStore()
const ui = useUiStore()
const route = useRoute()

const tilts = reactive<Record<string, string>>({})
const confetti = ref(false)

const stageText = computed(() => {
  const map = {
    idle: '',
    creating: '正在创建订单…',
    waiting: '等待支付确认…',
    paid: '支付成功',
    failed: '支付未完成',
  }
  return map[membership.stage]
})

function tierPrice(tier: MembershipTier): string {
  const price = tier.price ?? 0
  return `¥${price}`
}

function tierFeatures(tier: MembershipTier): string[] {
  if (Array.isArray(tier.features)) return tier.features
  return [
    tier.quota || '更多启事配额',
    '高级筛选：身高质量 / 学历 / 收入',
    '优先展示与专属标识',
    '实名用户优先匹配',
  ]
}

function isRecommended(tier: MembershipTier, index: number): boolean {
  return Boolean(tier.recommended) || (tier.key === 'vip' && index === 1)
}

/** 卡片 3D tilt：跟随鼠标的轻微倾斜，仅作氛围，不干扰点击 */
function onTilt(event: MouseEvent, key: string): void {
  const el = event.currentTarget as HTMLElement
  const rect = el.getBoundingClientRect()
  const x = (event.clientX - rect.left) / rect.width - 0.5
  const y = (event.clientY - rect.top) / rect.height - 0.5
  tilts[key] = `perspective(900px) rotateY(${x * 7}deg) rotateX(${-y * 7}deg) translateY(-6px)`
}

function resetTilt(key: string): void {
  tilts[key] = ''
}

async function buy(tier: MembershipTier): Promise<void> {
  if (!requireAuth()) return
  const type = tier.key === 'vip' ? 'vip' : 'member'
  try {
    await membership.purchase(type)
    if (membership.stage === 'paid') onPaid()
  } catch {
    // 统一提示
  }
}

function onPaid(): void {
  confetti.value = true
  window.setTimeout(() => (confetti.value = false), 2200)
}

async function retry(): Promise<void> {
  if (!membership.order?.type) return
  await buy({ key: membership.order.type, name: '', price: membership.order.amount })

  // 回跳带订单号：直接进入轮询，避免重复下单
}

onMounted(async () => {
  await membership.fetchConfig().catch(() => undefined)
  const orderNo = String(route.query.orderNo || '')
  if (orderNo) {
    membership.stage = 'waiting'
    // 轮询由 store 内的订单状态驱动，此处仅占位提示
    ui.toast('正在确认支付结果…', 'info')
  }
})
</script>

<template>
  <div class="page-container pb-10">
    <header class="mb-10 text-center">
      <p class="flex items-center justify-center gap-2 text-xs uppercase tracking-widest2 text-gold-600">
        <Sparkles class="h-3.5 w-3.5" /> MEMBERSHIP
      </p>
      <h1 class="mt-4 font-serif text-4xl font-semibold tracking-wide">让相遇更从容</h1>
      <p class="mx-auto mt-4 max-w-xl text-base leading-relaxed text-content-muted">
        会员权益用于获得更多发现机会与高级筛选能力。我们相信，值得的关系不应被配额仓促决定。
      </p>
    </header>

    <!-- 价格卡 -->
    <div v-if="membership.stage === 'idle' || membership.stage === 'failed'" class="mx-auto grid max-w-5xl gap-6 md:grid-cols-3">
      <div
        v-for="(tier, index) in membership.tiers"
        :key="String(tier.key)"
        class="card-surface relative flex flex-col p-7 transition-transform duration-base ease-silk"
        :class="isRecommended(tier, index) ? 'md:-translate-y-3 border-gold-400 shadow-glow' : ''"
        :style="{ transform: tilts[String(tier.key)] }"
        @mousemove="onTilt($event, String(tier.key))"
        @mouseleave="resetTilt(String(tier.key))"
      >
        <span
          v-if="isRecommended(tier, index)"
          class="absolute -top-3 left-1/2 -translate-x-1/2 rounded-full bg-gold-500 px-4 py-1 text-xs font-semibold text-white shadow-near"
        >最受欢迎</span>

        <div class="flex items-center gap-2">
          <Crown class="h-5 w-5" :class="isRecommended(tier, index) ? 'text-accent' : 'text-content-subtle'" />
          <h2 class="font-serif text-xl font-semibold">{{ tier.name }}</h2>
        </div>

        <div class="mt-6 flex items-end gap-1">
          <span class="font-serif text-4xl font-semibold text-content">{{ tierPrice(tier) }}</span>
          <span class="pb-1.5 text-sm text-content-subtle">/ {{ tier.days || tier.durationDays || 365 }} 天</span>
        </div>

        <div class="my-6 h-px bg-line" />

        <ul class="flex-1 space-y-3">
          <li v-for="feature in tierFeatures(tier)" :key="feature" class="flex items-start gap-2.5 text-sm text-content-muted">
            <Check class="mt-0.5 h-4 w-4 shrink-0 text-success" />{{ feature }}
          </li>
        </ul>

        <BaseButton
          class="mt-8"
          :variant="isRecommended(tier, index) ? 'gold' : 'ghost'"
          size="lg"
          block
          @click="buy(tier)"
        >
          {{ auth.isMember ? '续费 ' + tier.name : '开通 ' + tier.name }}
        </BaseButton>
      </div>
    </div>

    <!-- 支付状态流程 -->
    <div v-else class="mx-auto max-w-lg">
      <div class="card-surface overflow-hidden p-8 text-center">
        <!-- 下单中 -->
        <template v-if="membership.stage === 'creating'">
          <LoaderCircle class="mx-auto h-12 w-12 animate-spin-slow text-brand" />
          <h2 class="mt-6 font-serif text-2xl font-semibold">正在创建订单</h2>
          <p class="mt-2 text-sm text-content-muted">正在与支付服务建立安全连接…</p>
        </template>

        <!-- 等待支付：呼吸灯 -->
        <template v-else-if="membership.stage === 'waiting'">
          <div class="relative mx-auto flex h-20 w-20 items-center justify-center">
            <span class="absolute inset-0 animate-pulse-ring rounded-full bg-accent/30" />
            <span class="absolute inset-2 rounded-full bg-accent/10" />
            <Crown class="h-8 w-8 text-accent" />
          </div>
          <h2 class="mt-6 font-serif text-2xl font-semibold">等待支付确认</h2>
          <p class="mt-2 text-sm text-content-muted">请在微信中完成支付，页面将自动更新结果。</p>
          <p v-if="membership.order?.orderNo" class="mt-4 rounded-sm bg-surface-2 px-4 py-2 font-mono text-xs text-content-subtle">
            订单号 {{ membership.order.orderNo }}
          </p>
          <button
            class="mt-5 text-xs text-content-subtle underline-offset-4 hover:text-accent hover:underline"
            @click="membership.syncOrderStatus()"
          >
            我已支付，手动刷新状态
          </button>
          <!-- 测试环境入口 -->
          <button
            v-if="membership.order?.isMock || membership.order?.payType === 'mock'"
            class="mt-2 block w-full text-xs text-content-subtle hover:text-accent"
            @click="membership.mockPay()"
          >
            测试环境：模拟支付成功
          </button>
        </template>

        <!-- 成功：对勾绘制 + 彩带粒子 -->
        <template v-else-if="membership.stage === 'paid'">
          <div class="relative mx-auto flex h-20 w-20 items-center justify-center">
            <svg viewBox="0 0 52 52" class="h-16 w-16">
              <circle cx="26" cy="26" r="24" fill="none" stroke="rgb(var(--success))" stroke-width="2" opacity="0.35" />
              <path
                d="M14 27 L23 36 L39 18"
                fill="none"
                stroke="rgb(var(--success))"
                stroke-width="3.5"
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-dasharray="48"
                class="animate-check-draw"
              />
            </svg>
            <template v-if="confetti">
              <span
                v-for="i in 14"
                :key="i"
                class="confetti"
                :style="{ '--angle': `${i * (360 / 14)}deg`, '--delay': `${(i % 5) * 60}ms` } as Record<string, string>"
              />
            </template>
          </div>
          <h2 class="mt-6 font-serif text-2xl font-semibold">会员已开通</h2>
          <p class="mt-2 text-sm text-content-muted">权益立即生效，现在就去发现更多同频的人吧。</p>
          <BaseButton class="mt-7" @click="membership.reset()">查看会员方案</BaseButton>
        </template>

        <!-- 失败 -->
        <template v-else-if="membership.stage === 'failed'">
          <div class="mx-auto flex h-16 w-16 items-center justify-center rounded-full bg-danger/10 text-danger">
            <RotateCcw class="h-7 w-7" />
          </div>
          <h2 class="mt-6 font-serif text-2xl font-semibold">支付未完成</h2>
          <p class="mt-2 text-sm text-content-muted">{{ membership.error || '请确认支付状态后重试。' }}</p>
          <div class="mt-7 flex justify-center gap-3">
            <BaseButton variant="ghost" @click="membership.reset()">返回方案</BaseButton>
            <BaseButton @click="retry">重新支付</BaseButton>
          </div>
        </template>
      </div>
    </div>

    <div class="mx-auto mt-12 flex max-w-3xl items-start justify-center gap-3 text-center text-xs leading-relaxed text-content-subtle">
      <ShieldCheck class="mt-0.5 h-4 w-4 shrink-0" />
      支付由微信支付提供安全保障，爱家婚恋不会存储您的支付凭证。会员服务为虚拟商品，开通后不支持退款。
    </div>
  </div>
</template>

<style scoped>
.confetti {
  position: absolute;
  left: 50%;
  top: 50%;
  width: 6px;
  height: 10px;
  border-radius: 2px;
  background: rgb(var(--gold-400));
  animation: confetti-fly 900ms var(--ease-silk) var(--delay) forwards;
}

.confetti:nth-child(even) {
  background: rgb(var(--rouge-400));
}

@keyframes confetti-fly {
  from {
    transform: rotate(var(--angle)) translateY(0) rotate(0deg);
    opacity: 1;
  }
  to {
    transform: rotate(var(--angle)) translateY(-70px) rotate(220deg);
    opacity: 0;
  }
}
</style>
