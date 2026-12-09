<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {
  ArrowLeft,
  Heart,
  ShieldCheck,
  MapPin,
  BriefcaseBusiness,
  GraduationCap,
  Ruler,
  Wallet,
  LockKeyhole,
  Flag,
  Ban,
  Check,
  Phone,
  MessageCircle,
} from 'lucide-vue-next'
import { noticeApi } from '@/api/notice'
import { userApi } from '@/api/user'
import { useNoticeStore } from '@/stores/notice'
import { useUserStore } from '@/stores/user'
import { useUiStore } from '@/stores/ui'
import type { ContactInfo, Notice } from '@/types'
import { formatIncome, maskPhone, relativeTime } from '@/utils/format'
import { requireAuth } from '@/composables/useAuthGuard'
import BaseButton from '@/components/base/BaseButton.vue'
import BaseTag from '@/components/base/BaseTag.vue'
import EmptyState from '@/components/base/EmptyState.vue'
import ImageGallery from '@/components/business/ImageGallery.vue'

const route = useRoute()
const router = useRouter()
const noticeStore = useNoticeStore()
const userStore = useUserStore()
const ui = useUiStore()

const contact = ref<ContactInfo | null>(null)
const unlocking = ref(false)
const blocking = ref(false)

const notice = computed<Notice | null>(
  () => noticeStore.notices.find((item) => item.id === Number(route.params.id)) ?? noticeStore.detail,
)
const wished = computed(() => (notice.value ? userStore.wishIds.includes(notice.value.id) : false))
const bodyText = computed(() => {
  if (!notice.value) return ''
  const h = notice.value.height ? `${notice.value.height} cm` : ''
  const w = notice.value.weight ? `${notice.value.weight} kg` : ''
  return h && w ? `${h} · ${w}` : h || w
})

async function unlockContact(): Promise<void> {
  if (!notice.value || !requireAuth()) return
  unlocking.value = true
  try {
    contact.value = await noticeApi.viewPhone(notice.value.id)
  } catch {
    // 统一由请求层提示
  } finally {
    unlocking.value = false
  }
}

async function onWish(): Promise<void> {
  if (!notice.value || !requireAuth()) return
  try {
    await noticeStore.toggleWish(notice.value.id)
  } catch {
    // 已回滚
  }
}

async function onBlock(): Promise<void> {
  if (!notice.value || !requireAuth()) return
  blocking.value = true
  try {
    await userApi.block({ noticeId: notice.value.id })
    ui.success('已屏蔽该用户，平台将不再为您推荐')
    await router.push('/')
  } catch {
    // 统一提示
  } finally {
    blocking.value = false
  }
}

onMounted(() => {
  if (!notice.value) void noticeStore.load(true)
})
</script>

<template>
  <div class="page-container pb-10">
    <button
      class="mb-6 flex items-center gap-2 text-sm text-content-muted transition-colors hover:text-accent"
      @click="router.back()"
    >
      <ArrowLeft class="h-4 w-4" /> 返回发现
    </button>

    <EmptyState
      v-if="!notice && !noticeStore.loading"
      title="这份启事暂时无法查看"
      description="它可能已被发布者删除，或不在当前推荐批次中。"
    >
      <BaseButton @click="router.push('/')">返回发现页</BaseButton>
    </EmptyState>

    <div v-else-if="notice" class="grid gap-8 lg:grid-cols-[minmax(0,1.15fr)_minmax(340px,0.85fr)]">
      <!-- 左：画廊 + 分块信息 -->
      <div>
        <ImageGallery :images="notice.images" :name="notice.name" />

        <section v-reveal class="card-surface mt-6 p-6 sm:p-7">
          <div class="mb-4 flex items-center gap-3">
            <span class="h-5 w-1 rounded-full bg-accent" />
            <h2 class="font-serif text-xl font-semibold tracking-wide">关于 TA</h2>
          </div>
          <p class="whitespace-pre-wrap text-base leading-[1.9] text-content-muted">
            {{ notice.remark || '这位朋友暂时没有写下自我介绍，也许下一次见面会慢慢聊起。' }}
          </p>
        </section>

        <section v-reveal class="card-surface mt-5 p-6 sm:p-7">
          <div class="mb-5 flex items-center gap-3">
            <span class="h-5 w-1 rounded-full bg-accent" />
            <h2 class="font-serif text-xl font-semibold tracking-wide">基本情况</h2>
          </div>
          <div class="grid grid-cols-2 gap-x-6 gap-y-5 sm:grid-cols-3">
            <div v-for="item in [
              { icon: MapPin, label: '工作城市', value: notice.workCity || '未填写' },
              { icon: MapPin, label: '房产城市', value: notice.housingLocation || '未填写' },
              { icon: BriefcaseBusiness, label: '职业', value: notice.occupation || '未填写' },
              { icon: GraduationCap, label: '学历', value: notice.education || '未填写' },
              { icon: Wallet, label: '年收入', value: formatIncome(notice.income) || '未填写' },
              { icon: Ruler, label: '身高体重', value: bodyText || '未填写' },
            ]" :key="item.label" class="flex items-start gap-3">
              <component :is="item.icon" class="mt-0.5 h-4 w-4 shrink-0 text-content-subtle" />
              <div>
                <p class="text-xs text-content-subtle">{{ item.label }}</p>
                <p class="mt-0.5 text-sm font-medium text-content">{{ item.value }}</p>
              </div>
            </div>
          </div>
        </section>
      </div>

      <!-- 右：身份卡 + 联系方式 + 操作 -->
      <aside class="lg:sticky lg:top-28 lg:self-start">
        <div class="card-surface overflow-hidden">
          <div class="relative bg-gradient-to-br from-rouge-700 to-rouge-800 px-6 py-7 text-white">
            <div class="flex items-start justify-between">
              <div>
                <h1 class="font-serif text-3xl font-semibold tracking-wide">{{ notice.name }}</h1>
                <p class="mt-2 text-sm text-white/75">
                  {{ notice.gender }} · {{ notice.age > 0 ? `${notice.age} 岁` : '年龄保密' }} · {{ notice.workCity }}
                </p>
              </div>
              <BaseTag v-if="notice.isPublisherVerified" tone="gold" class="!border-gold-300 !bg-gold-500/20 !text-gold-200">
                <Check class="mr-1 h-3 w-3" />已实名
              </BaseTag>
            </div>
            <p class="mt-5 text-xs text-white/55">
              {{ notice.publisherRole }}发布 · {{ relativeTime(notice.createdAt) || '近期' }}
            </p>
          </div>

          <div class="p-6">
            <div class="flex flex-wrap gap-2">
              <BaseTag v-if="notice.occupation" tone="neutral">{{ notice.occupation }}</BaseTag>
              <BaseTag v-if="notice.education" tone="rouge">{{ notice.education }}</BaseTag>
              <BaseTag v-if="notice.income" tone="gold">{{ formatIncome(notice.income) }}</BaseTag>
              <BaseTag v-if="notice.isPublicSector" tone="success">体制内</BaseTag>
            </div>

            <!-- 联系方式：默认脱敏，解锁有过渡动画 -->
            <div class="relative mt-6 overflow-hidden rounded-md border border-line bg-surface-2 p-5">
              <p class="mb-3 flex items-center gap-2 text-xs font-medium text-content-subtle">
                <LockKeyhole class="h-3.5 w-3.5" />联系方式
              </p>

              <Transition name="unlock" mode="out-in">
                <div v-if="contact" key="open">
                  <p class="font-serif text-2xl font-semibold tracking-wider text-content">{{ contact.phone }}</p>
                  <p v-if="contact.socialAccount" class="mt-2 text-sm text-content-muted">
                    社交账号：{{ contact.socialAccount }}
                  </p>
                  <p v-if="contact.publisherRealNameMasked" class="mt-2 flex items-center gap-1.5 text-xs text-success">
                    <ShieldCheck class="h-3.5 w-3.5" />实名核验 {{ contact.publisherRealNameMasked }}
                  </p>
                </div>

                <div v-else key="locked">
                  <p class="select-none font-serif text-2xl font-semibold tracking-wider text-content-muted blur-[6px]">
                    {{ maskPhone(notice.phone) }}
                  </p>
                  <p class="mt-2 blur-[3px] text-sm text-content-subtle">登录后可查看完整联系方式</p>
                  <div class="absolute inset-0 flex items-center justify-center bg-surface/25 backdrop-blur-[1px]">
                    <BaseButton size="sm" :loading="unlocking" @click="unlockContact">
                      <template #prefix><Phone class="h-4 w-4" /></template>
                      查看完整联系方式
                    </BaseButton>
                  </div>
                </div>
              </Transition>
            </div>

            <BaseButton block size="lg" class="mt-5" :variant="wished ? 'gold' : 'primary'" @click="onWish">
              <template #prefix>
                <Heart class="h-5 w-5" :fill="wished ? 'currentColor' : 'none'" />
              </template>
              {{ wished ? '已心动 · 点击取消' : '心动 · 我想认识 TA' }}
            </BaseButton>

            <p class="mt-4 flex items-start gap-2 text-xs leading-relaxed text-content-subtle">
              <ShieldCheck class="mt-0.5 h-3.5 w-3.5 shrink-0" />
              所有联系方式均经平台核验，请勿在转账前泄露个人信息。
            </p>

            <div class="mt-5 flex items-center justify-between border-t border-line pt-4 text-xs">
              <button class="flex items-center gap-1.5 text-content-muted transition-colors hover:text-accent" @click="ui.openReport(notice.id)">
                <Flag class="h-3.5 w-3.5" />举报启事
              </button>
              <button class="flex items-center gap-1.5 text-content-muted transition-colors hover:text-danger" :disabled="blocking" @click="onBlock">
                <Ban class="h-3.5 w-3.5" />屏蔽用户
              </button>
            </div>

            <button
              v-if="contact"
              class="mt-4 flex w-full items-center justify-center gap-2 rounded-sm border border-line py-2.5 text-sm text-content-muted transition-colors hover:border-gold-300 hover:text-accent"
              @click="ui.toast('私信功能即将开放，请先通过电话联系', 'info')"
            >
              <MessageCircle class="h-4 w-4" />发送私信
            </button>
          </div>
        </div>
      </aside>
    </div>
  </div>
</template>

<style scoped>
.unlock-enter-active,
.unlock-leave-active {
  transition: all var(--dur-page) var(--ease-silk);
}

.unlock-enter-from {
  opacity: 0;
  transform: translate3d(0, 10px, 0);
  filter: blur(8px);
}

.unlock-leave-to {
  opacity: 0;
  filter: blur(8px);
}
</style>
