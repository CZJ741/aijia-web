<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useIntersectionObserver } from '@vueuse/core'
import { SlidersHorizontal, Crown, SearchX } from 'lucide-vue-next'
import { useNoticeStore } from '@/stores/notice'
import { useUserStore } from '@/stores/user'
import { useAuthStore } from '@/stores/auth'
import { useUiStore } from '@/stores/ui'
import type { Notice, NoticeFilters } from '@/types'
import BaseButton from '@/components/base/BaseButton.vue'
import BaseModal from '@/components/base/BaseModal.vue'
import BaseSkeleton from '@/components/base/BaseSkeleton.vue'
import EmptyState from '@/components/base/EmptyState.vue'
import NoticeCard from '@/components/business/NoticeCard.vue'
import FilterPanel from '@/components/business/FilterPanel.vue'

const noticeStore = useNoticeStore()
const userStore = useUserStore()
const auth = useAuthStore()
const ui = useUiStore()
const route = useRoute()
const router = useRouter()

const mobileFilterOpen = ref(false)
const sentinel = ref<HTMLElement | null>(null)

const isMember = computed(() => ['member', 'vip'].includes(userStore.membershipType))
const keyword = computed(() => String(route.query.q || '').trim())

/** 后端未提供全文检索，此处对当前批次做本地关键词过滤 */
const visibleNotices = computed<Notice[]>(() => {
  const q = keyword.value.toLowerCase()
  if (!q) return noticeStore.notices
  return noticeStore.notices.filter((item) =>
    `${item.name}${item.occupation}${item.remark}${item.workCity}${item.education}`
      .toLowerCase()
      .includes(q),
  )
})

const quotaText = computed(() => {
  if (!auth.isLoggedIn) return '游客模式 · 随机推荐 10 条，登录可解锁更多'
  if (noticeStore.limitReached) return '本周期配额已用完，开通会员可继续发现'
  return `${noticeStore.periodType === 'day' ? '今日' : '本月'}剩余 ${noticeStore.remaining} 次查看机会`
})

function goDetail(notice: Notice): void {
  void router.push(`/notice/${notice.id}`)
}

function applyFilters(filters: NoticeFilters): void {
  void noticeStore.setFilters(filters)
  mobileFilterOpen.value = false
}

function resetFilters(): void {
  void noticeStore.resetFilters()
  mobileFilterOpen.value = false
}

onMounted(() => {
  void noticeStore.load(true)
})

watch(
  () => auth.isLoggedIn,
  () => void noticeStore.load(true),
)

// 触底自动加载：会员配额用尽或游客无新增时自动停止
useIntersectionObserver(
  sentinel,
  ([entry]) => {
    if (entry?.isIntersecting) void noticeStore.loadMore()
  },
  { rootMargin: '300px' },
)
</script>

<template>
  <div>
    <!-- 列表区 -->
    <section id="discover" class="page-container scroll-mt-28 pb-8 pt-8 sm:pt-12">
      <div class="mb-6 flex flex-wrap items-end justify-between gap-4 border-b border-line pb-5">
        <div>
          <h2 class="font-serif text-2xl font-semibold tracking-wide">发现启事</h2>
          <p class="mt-1.5 flex items-center gap-2 text-sm text-content-muted">
            <Crown v-if="isMember" class="h-4 w-4 text-accent" />
            {{ quotaText }}
          </p>
        </div>
        <div class="flex items-center gap-3">
          <span v-if="keyword" class="rounded-full bg-gold-50 px-3 py-1.5 text-xs text-gold-700 dark:bg-gold-900/30 dark:text-gold-300">
            搜索：{{ keyword }}
          </span>
          <BaseButton variant="ghost" size="sm" class="lg:hidden" @click="mobileFilterOpen = true">
            <template #prefix><SlidersHorizontal class="h-4 w-4" /></template>
            筛选
          </BaseButton>
        </div>
      </div>

      <div class="flex gap-8">
        <!-- 宽屏侧边筛选 -->
        <aside class="hidden w-60 shrink-0 lg:block">
          <div class="card-surface sticky top-28 p-5">
            <FilterPanel
              :model-value="noticeStore.filters"
              :is-member="isMember"
              @update:model-value="applyFilters"
            />
          </div>
        </aside>

        <div class="min-w-0 flex-1">
          <!-- 加载骨架：交错占位，避免整页闪烁 -->
          <div v-if="noticeStore.loading && visibleNotices.length === 0" class="grid grid-cols-1 gap-5 sm:grid-cols-2 xl:grid-cols-3">
            <div v-for="i in 6" :key="i" class="card-surface overflow-hidden p-4">
              <BaseSkeleton height="150px" rounded="var(--r-sm)" />
              <BaseSkeleton class="mt-4" width="45%" height="20px" />
              <div class="mt-4 flex gap-2">
                <BaseSkeleton width="70px" height="22px" rounded="var(--r-full)" />
                <BaseSkeleton width="60px" height="22px" rounded="var(--r-full)" />
              </div>
              <BaseSkeleton class="mt-4" height="36px" />
            </div>
          </div>

          <template v-else-if="visibleNotices.length > 0">
            <div class="grid grid-cols-1 gap-5 sm:grid-cols-2 xl:grid-cols-3">
              <NoticeCard
                v-for="(notice, index) in visibleNotices"
                :key="notice.id"
                :notice="notice"
                :index="index"
                @detail="goDetail"
              />
            </div>

            <!-- 自定义脉冲加载指示器 -->
            <div ref="sentinel" class="flex h-24 items-center justify-center">
              <div v-if="noticeStore.moreLoading" class="flex items-center gap-3 text-sm text-content-muted">
                <span class="pulse-dot" />
                正在遇见更多人…
              </div>
              <p v-else-if="noticeStore.finished" class="text-xs text-content-subtle">
                {{ noticeStore.limitReached ? '本周期推荐已全部呈现' : '已经看到这里了 · 缘分值得等待' }}
              </p>
            </div>
          </template>

          <EmptyState
            v-else
            title="没有找到符合条件的启事"
            :description="keyword ? '换个关键词试试，或看看全部推荐。' : '调整一下筛选条件，也许缘分就在下一屏。'"
          >
            <div class="flex items-center justify-center gap-3">
              <BaseButton variant="ghost" @click="router.push('/')">查看全部</BaseButton>
              <BaseButton @click="resetFilters">
                <template #prefix><SearchX class="h-4 w-4" /></template>
                重置筛选
              </BaseButton>
            </div>
          </EmptyState>
        </div>
      </div>
    </section>

    <!-- 窄屏筛选：全屏浮层 + 吸底操作条 -->
    <BaseModal
      :model-value="mobileFilterOpen"
      title="筛选条件"
      width="100vw"
      @update:model-value="mobileFilterOpen = false"
    >
      <FilterPanel
        :model-value="noticeStore.filters"
        :is-member="isMember"
        with-actions
        @update:model-value="applyFilters"
        @reset="resetFilters"
        @apply="mobileFilterOpen = false"
      />
    </BaseModal>
  </div>
</template>

<style scoped>
.pulse-dot {
  position: relative;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: rgb(var(--accent));
}

.pulse-dot::after {
  content: '';
  position: absolute;
  inset: 0;
  border-radius: 50%;
  background: rgb(var(--accent));
  animation: pulse-ring 1.8s var(--ease-silk) infinite;
}
</style>
