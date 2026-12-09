<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Heart } from 'lucide-vue-next'
import { useUserStore } from '@/stores/user'
import { useNoticeStore } from '@/stores/notice'
import { useUiStore } from '@/stores/ui'
import BaseButton from '@/components/base/BaseButton.vue'
import EmptyState from '@/components/base/EmptyState.vue'
import NoticeCard from '@/components/business/NoticeCard.vue'

const router = useRouter()
const userStore = useUserStore()
const noticeStore = useNoticeStore()
const ui = useUiStore()

const wishNotices = computed(() =>
  userStore.wishIds
    .map((id) => noticeStore.notices.find((item) => item.id === id))
    .filter((item): item is NonNullable<typeof item> => Boolean(item)),
)

async function refresh(): Promise<void> {
  await Promise.allSettled([userStore.fetchWishes(), noticeStore.load(true)])
}

async function removeWish(id: number): Promise<void> {
  try {
    await noticeStore.toggleWish(id)
    ui.toast('已移出心动列表', 'info')
  } catch {
    // 已回滚
  }
}

onMounted(refresh)
</script>

<template>
  <div class="page-container pb-10">
    <div class="mb-8 flex flex-wrap items-end justify-between gap-4">
      <div>
        <p class="flex items-center gap-2 text-xs uppercase tracking-widest2 text-gold-600">
          <Heart class="h-3.5 w-3.5" /> SAVED WITH CARE
        </p>
        <h1 class="mt-3 font-serif text-3xl font-semibold tracking-wide">我的心动</h1>
        <p class="mt-2 text-sm text-content-muted">共收藏 {{ userStore.wishIds.length }} 份启事，按加入时间倒序排列。</p>
      </div>
      <BaseButton variant="ghost" @click="router.push('/')">继续发现</BaseButton>
    </div>

    <EmptyState
      v-if="wishNotices.length === 0 && !noticeStore.loading"
      title="还没有心动的人"
      description="遇见让你会心一笑的启事，点一下心形，就能在这里再次找到 TA。"
    >
      <BaseButton @click="router.push('/')">去发现页看看</BaseButton>
    </EmptyState>

    <div v-else class="grid grid-cols-1 gap-5 sm:grid-cols-2 xl:grid-cols-3">
      <div v-for="(notice, index) in wishNotices" :key="notice.id" class="relative">
        <NoticeCard :notice="notice" :index="index" @detail="router.push(`/notice/${notice.id}`)" />
        <button
          class="absolute right-5 top-5 z-10 flex h-10 w-10 items-center justify-center rounded-full bg-white/85 opacity-0 shadow-near transition-opacity hover:text-danger group-hover:opacity-100"
          aria-label="移出心动"
          @click="removeWish(notice.id)"
        >
          <Heart class="h-4 w-4" fill="currentColor" />
        </button>
      </div>
    </div>
  </div>
</template>
