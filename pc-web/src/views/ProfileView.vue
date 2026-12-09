<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import {
  Pencil,
  ShieldCheck,
  Crown,
  FileText,
  Heart,
  Trash2,
  LogOut,
  Check,
  AlertTriangle,
} from 'lucide-vue-next'
import { noticeApi } from '@/api/notice'
import { userApi } from '@/api/user'
import { useAuthStore } from '@/stores/auth'
import { useUserStore } from '@/stores/user'
import { useUiStore } from '@/stores/ui'
import { useNoticeStore } from '@/stores/notice'
import { relativeTime, formatIncome } from '@/utils/format'
import BaseButton from '@/components/base/BaseButton.vue'
import BaseInput from '@/components/base/BaseInput.vue'
import BaseModal from '@/components/base/BaseModal.vue'
import BaseTag from '@/components/base/BaseTag.vue'
import BaseAvatar from '@/components/base/BaseAvatar.vue'
import QuotaRing from '@/components/base/QuotaRing.vue'
import EmptyState from '@/components/base/EmptyState.vue'

const router = useRouter()
const auth = useAuthStore()
const userStore = useUserStore()
const ui = useUiStore()
const noticeStore = useNoticeStore()

const tabs = [
  { key: 'notices', label: '我的启事', icon: FileText },
  { key: 'wishes', label: '我的心动', icon: Heart },
  { key: 'verify', label: '实名认证', icon: ShieldCheck },
]
const activeTab = ref('notices')

const nameOpen = ref(false)
const newName = ref('')
const deleteTarget = ref<number | null>(null)
const deleteOpen = ref(false)
const deleteCode = ref('')
const deleteLoading = ref(false)
const codeSent = ref(false)

const user = computed(() => auth.user)
const tabStyle = computed(() => ({
  width: `${100 / tabs.length}%`,
  left: `${tabs.findIndex((tab) => tab.key === activeTab.value) * (100 / tabs.length)}%`,
}))

async function refresh(): Promise<void> {
  await Promise.allSettled([
    userStore.fetchProfile(),
    userStore.fetchMyNotices(),
    userStore.fetchWishIds(),
  ])
}

async function saveName(): Promise<void> {
  if (!newName.value.trim()) return
  try {
    await userStore.updateName(newName.value.trim())
    await auth.refreshUser()
    ui.success('名称已更新')
    nameOpen.value = false
  } catch {
    // 统一提示
  }
}

async function removeNotice(): Promise<void> {
  if (deleteTarget.value === null) return
  try {
    await noticeApi.remove(deleteTarget.value)
    ui.success('启事已删除')
    deleteOpen.value = false
    deleteTarget.value = null
    await refresh()
  } catch {
    // 统一提示
  }
}

async function sendDeleteCode(): Promise<void> {
  if (!user.value?.phone) return
  try {
    await userApi.sendDeleteCode(user.value.phone)
    codeSent.value = true
    ui.success('验证码已发送')
  } catch {
    // 统一提示
  }
}

async function deleteAccount(): Promise<void> {
  if (deleteCode.value.length < 4) {
    ui.error('请输入短信验证码')
    return
  }
  deleteLoading.value = true
  try {
    await userApi.deleteAccount(deleteCode.value)
    ui.success('账号已注销，感谢曾经同行')
    auth.clear()
    userStore.clear()
    noticeStore.clear()
    await router.replace('/')
  } catch {
    // 统一提示
  } finally {
    deleteLoading.value = false
  }
}

onMounted(refresh)
</script>

<template>
  <div class="page-container pb-10">
    <div class="mb-8">
      <p class="text-xs uppercase tracking-widest2 text-gold-600">PERSONAL CENTER</p>
      <h1 class="mt-3 font-serif text-3xl font-semibold tracking-wide">个人中心</h1>
    </div>

    <div class="grid gap-8 lg:grid-cols-[300px_minmax(0,1fr)]">
      <!-- 固定资料卡 -->
      <aside class="lg:sticky lg:top-28 lg:self-start">
        <div class="card-surface overflow-hidden">
          <div class="profile-banner h-24 bg-gradient-to-br from-rouge-200 via-rouge-100 to-gold-200" />
          <div class="-mt-10 px-6 pb-6">
            <BaseAvatar
              :name="user?.name || '我'"
              :size="76"
              class="ring-4 ring-white/90 shadow-near dark:ring-surface"
            />
            <div class="mt-3 flex items-center gap-2">
              <h2 class="font-serif text-2xl font-semibold">{{ user?.name || '未设置昵称' }}</h2>
              <button class="text-content-subtle hover:text-accent" aria-label="修改名称" @click="nameOpen = true; newName = user?.name || ''">
                <Pencil class="h-3.5 w-3.5" />
              </button>
            </div>
            <p class="mt-1 text-sm text-content-muted">{{ user?.phone }}</p>

            <div class="mt-4 flex flex-wrap gap-2">
              <BaseTag v-if="user?.isVerified" tone="success"><ShieldCheck class="mr-1 h-3 w-3" />已实名</BaseTag>
              <BaseTag v-else tone="neutral">未实名</BaseTag>
              <BaseTag v-if="['member', 'vip'].includes(user?.membershipType || '')" tone="gold">
                <Crown class="mr-1 h-3 w-3" />{{ user?.membershipType === 'vip' ? '大会员' : '会员' }}
              </BaseTag>
              <BaseTag v-else tone="rouge">普通用户</BaseTag>
            </div>

            <div class="my-6 h-px bg-line" />

            <div class="flex items-center gap-5">
              <QuotaRing :value="userStore.remaining" :max="10" :size="104" />
              <div class="text-sm">
                <p class="font-medium text-content">发现配额</p>
                <p class="mt-1 text-xs leading-relaxed text-content-muted">
                  {{ userStore.quota.periodType === 'day' ? '每日' : '每月' }}重置<br />
                  已发布 {{ userStore.noticeCount }} 条启事
                </p>
              </div>
            </div>

            <BaseButton variant="ghost" block class="mt-5" @click="router.push('/membership')">
              <template #prefix><Crown class="h-4 w-4" /></template>
              {{ ['member', 'vip'].includes(user?.membershipType || '') ? '续费会员' : '开通会员' }}
            </BaseButton>
          </div>
        </div>

        <button
          class="mt-4 flex w-full items-center justify-center gap-2 text-xs text-content-subtle transition-colors hover:text-danger"
          @click="deleteOpen = true"
        >
          <LogOut class="h-3.5 w-3.5" />注销账号
        </button>
      </aside>

      <!-- 右侧 Tab 内容 -->
      <section>
        <div class="card-surface overflow-hidden">
          <div class="relative flex border-b border-line">
            <button
              v-for="tab in tabs"
              :key="tab.key"
              class="flex flex-1 items-center justify-center gap-2 py-4 text-sm font-medium transition-colors"
              :class="activeTab === tab.key ? 'text-brand' : 'text-content-muted hover:text-content'"
              @click="activeTab = tab.key"
            >
              <component :is="tab.icon" class="h-4 w-4" />{{ tab.label }}
            </button>
            <div class="absolute bottom-0 h-0.5 bg-accent transition-all duration-base ease-silk" :style="tabStyle" />
          </div>

          <div class="p-6">
            <!-- 我的启事 -->
            <div v-if="activeTab === 'notices'">
              <div class="mb-4 flex items-center justify-between">
                <h3 class="font-serif text-lg font-semibold">我发布的启事</h3>
                <BaseButton size="sm" @click="router.push('/publish')">
                  <template #prefix><FileText class="h-4 w-4" /></template>发布新启事
                </BaseButton>
              </div>

              <EmptyState
                v-if="userStore.myNotices.length === 0"
                title="还没有发布启事"
                description="写下一段真诚的自我介绍，让对的人有机会遇见你。"
              >
                <BaseButton @click="router.push('/publish')">立即发布</BaseButton>
              </EmptyState>

              <div v-else class="flex flex-col gap-3">
                <div
                  v-for="item in userStore.myNotices"
                  :key="item.id"
                  v-reveal
                  class="flex items-center gap-4 rounded-md border border-line bg-surface-2/60 p-4 transition-colors hover:border-gold-300"
                >
                  <BaseAvatar :name="item.name" :size="46" />
                  <div class="min-w-0 flex-1">
                    <div class="flex flex-wrap items-center gap-2">
                      <p class="font-medium text-content">{{ item.name }}</p>
                      <BaseTag v-if="item.isPublisherVerified" tone="success">已实名</BaseTag>
                      <span class="text-xs text-content-subtle">{{ relativeTime(item.createdAt) }}</span>
                    </div>
                    <p class="mt-1 truncate text-sm text-content-muted">
                      {{ item.gender }} · {{ item.age }}岁 · {{ item.workCity }}
                      <template v-if="item.income"> · {{ formatIncome(item.income) }}</template>
                    </p>
                  </div>
                  <button class="rounded-sm p-2 text-content-subtle hover:bg-surface-3 hover:text-accent" aria-label="编辑" @click="router.push(`/publish/${item.id}`)">
                    <Pencil class="h-4 w-4" />
                  </button>
                  <button class="rounded-sm p-2 text-content-subtle hover:bg-surface-3 hover:text-danger" aria-label="删除" @click="deleteTarget = item.id; deleteOpen = true">
                    <Trash2 class="h-4 w-4" />
                  </button>
                </div>
              </div>
            </div>

            <!-- 我的心动 -->
            <div v-else-if="activeTab === 'wishes'">
              <div class="mb-4 flex items-center justify-between">
                <h3 class="font-serif text-lg font-semibold">我的心动</h3>
                <button class="text-sm text-brand hover:text-accent" @click="router.push('/wishes')">查看全部 →</button>
              </div>
              <div v-if="userStore.wishIds.length === 0" class="py-10 text-center text-sm text-content-muted">
                还没有心动的启事，去发现页看看吧。
              </div>
              <div v-else class="grid grid-cols-2 gap-3 sm:grid-cols-3">
                <button
                  v-for="id in userStore.wishIds.slice(0, 6)"
                  :key="id"
                  class="rounded-md border border-line bg-surface-2/60 py-6 text-center transition-colors hover:border-gold-300"
                  @click="router.push(`/notice/${id}`)"
                >
                  <Heart class="mx-auto h-5 w-5 text-danger" fill="currentColor" />
                  <span class="mt-2 block text-sm text-content-muted">启事 #{{ id }}</span>
                </button>
              </div>
            </div>

            <!-- 认证 -->
            <div v-else>
              <h3 class="mb-5 font-serif text-lg font-semibold">实名认证</h3>
              <div class="rounded-md border p-5" :class="user?.isVerified ? 'border-success/30 bg-success/5' : 'border-line bg-surface-2'">
                <div class="flex items-start gap-4">
                  <div class="flex h-11 w-11 shrink-0 items-center justify-center rounded-full" :class="user?.isVerified ? 'bg-success/15 text-success' : 'bg-surface-3 text-content-subtle'">
                    <ShieldCheck class="h-5 w-5" />
                  </div>
                  <div class="flex-1">
                    <p class="font-medium text-content">{{ user?.isVerified ? '已完成实名认证' : '尚未完成实名认证' }}</p>
                    <p class="mt-1 text-sm text-content-muted">
                      <template v-if="user?.isVerified">
                        核验姓名：{{ user.idCardNameMasked }} · 证件号：{{ user.idCardNoMasked }}
                      </template>
                      <template v-else>实名认证可提升可信度，并解锁更多筛选权益。</template>
                    </p>
                    <BaseButton v-if="!user?.isVerified" size="sm" class="mt-4" @click="router.push('/verify')">
                      立即认证
                    </BaseButton>
                  </div>
                </div>
              </div>

              <div class="mt-6 grid gap-3 sm:grid-cols-3">
                <div v-for="feature in [
                  { title: '身份核验', desc: '二要素比对，确保信息真实' },
                  { title: '隐私脱敏', desc: '证件信息仅保存哈希与掩码' },
                  { title: '一证一号', desc: '同一证件不可重复认证' },
                ]" :key="feature.title" class="rounded-md bg-surface-2/70 p-4">
                  <Check class="h-4 w-4 text-success" />
                  <p class="mt-2 text-sm font-medium text-content">{{ feature.title }}</p>
                  <p class="mt-1 text-xs text-content-muted">{{ feature.desc }}</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>
    </div>

    <!-- 修改名称 -->
    <BaseModal v-model="nameOpen" title="修改称呼" width="400px">
      <BaseInput v-model="newName" label="称呼" placeholder="1~20 个字符" :maxlength="20" />
      <div class="mt-6 flex justify-end gap-3">
        <BaseButton variant="ghost" @click="nameOpen = false">取消</BaseButton>
        <BaseButton @click="saveName">保存</BaseButton>
      </div>
    </BaseModal>

    <!-- 删除启事确认 -->
    <BaseModal v-model="deleteOpen" :title="deleteTarget ? '删除启事' : '注销账号'" width="440px">
      <template v-if="deleteTarget">
        <p class="flex items-start gap-2 text-sm leading-relaxed text-content-muted">
          <AlertTriangle class="mt-0.5 h-4 w-4 shrink-0 text-danger" />
          删除后将同时移除浏览记录、收藏记录与本地图片，操作不可恢复。
        </p>
        <div class="mt-6 flex justify-end gap-3">
          <BaseButton variant="ghost" @click="deleteOpen = false">取消</BaseButton>
          <BaseButton variant="danger" @click="removeNotice">确认删除</BaseButton>
        </div>
      </template>

      <template v-else>
        <p class="flex items-start gap-2 text-sm leading-relaxed text-content-muted">
          <AlertTriangle class="mt-0.5 h-4 w-4 shrink-0 text-danger" />
          注销将删除名下所有启事、订单、收藏与浏览记录，且无法恢复。
        </p>
        <div class="mt-5 flex items-end gap-3">
          <div class="flex-1">
            <BaseInput v-model="deleteCode" label="短信验证码" placeholder="发送至当前手机号" :maxlength="6" />
          </div>
          <BaseButton variant="ghost" class="mb-0.5 shrink-0" @click="sendDeleteCode">获取验证码</BaseButton>
        </div>
        <div class="mt-6 flex justify-end gap-3">
          <BaseButton variant="ghost" @click="deleteOpen = false">取消</BaseButton>
          <BaseButton variant="danger" :loading="deleteLoading" @click="deleteAccount">确认注销</BaseButton>
        </div>
      </template>
    </BaseModal>
  </div>
</template>
