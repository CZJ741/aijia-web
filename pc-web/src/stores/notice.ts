import { defineStore } from 'pinia'
import { ref } from 'vue'
import { noticeApi } from '@/api/notice'
import { userApi } from '@/api/user'
import type { Notice, NoticeFilters, NoticeListData } from '@/types'
import { useUserStore } from './user'

const CACHE_KEY = 'hg_notice_cache_v1'
const CACHE_TTL = 5 * 60 * 1000

interface CachedList {
  at: number
  data: NoticeListData
  filters: NoticeFilters
}

function readCache(): CachedList | null {
  try {
    const raw = localStorage.getItem(CACHE_KEY)
    if (!raw) return null
    const parsed = JSON.parse(raw) as CachedList
    if (Date.now() - parsed.at > CACHE_TTL) return null
    return parsed
  } catch {
    return null
  }
}

function writeCache(data: NoticeListData, filters: NoticeFilters): void {
  try {
    localStorage.setItem(CACHE_KEY, JSON.stringify({ at: Date.now(), data, filters }))
  } catch {
    // 隐私模式或配额超限：缓存失败不影响主流程
  }
}

export const useNoticeStore = defineStore('notice', () => {
  const notices = ref<Notice[]>([])
  const filters = ref<NoticeFilters>({})
  const loading = ref(false)
  const moreLoading = ref(false)
  const finished = ref(false)
  const remaining = ref(0)
  const membershipType = ref('free')
  const periodType = ref('')
  const limitReached = ref(false)
  const detail = ref<Notice | null>(null)

  // 首屏先用缓存填充，避免骨架屏长时间空白；随后总是向服务端刷新
  const cached = readCache()
  if (cached) {
    notices.value = cached.data.notices ?? []
    filters.value = cached.filters ?? {}
    remaining.value = cached.data.remaining ?? 0
  }

  function applyList(data: NoticeListData, reset: boolean): void {
    if (reset) {
      notices.value = data.notices ?? []
    } else {
      const existing = new Set(notices.value.map((item) => item.id))
      const fresh = (data.notices ?? []).filter((item) => !existing.has(item.id))
      notices.value = [...notices.value, ...fresh]
    }
    remaining.value = data.remaining ?? 0
    membershipType.value = data.membershipType ?? 'free'
    periodType.value = data.periodType ?? ''
    limitReached.value = Boolean(data.limitReached)
    finished.value = limitReached.value
    writeCache(data, filters.value)
  }

  async function load(reset = true): Promise<void> {
    if (reset) loading.value = true
    try {
      const data = await noticeApi.list(filters.value)
      applyList(data, reset)
    } finally {
      loading.value = false
    }
  }

  /** 会员按配额分配，重复请求不再新增；游客随机推荐可持续“换一批” */
  async function loadMore(): Promise<void> {
    if (loading.value || moreLoading.value || finished.value) return
    moreLoading.value = true
    try {
      const before = notices.value.length
      const data = await noticeApi.list(filters.value)
      applyList(data, false)
      if (notices.value.length === before) finished.value = true
    } finally {
      moreLoading.value = false
    }
  }

  async function setFilters(next: Partial<NoticeFilters>): Promise<void> {
    filters.value = { ...filters.value, ...next }
    finished.value = false
    await load(true)
  }

  async function resetFilters(): Promise<void> {
    filters.value = {}
    finished.value = false
    await load(true)
  }

  async function openDetail(notice: Notice): Promise<void> {
    detail.value = notice
    try {
      const result = await noticeApi.view(notice.id)
      notice.viewCount = result.viewCount
    } catch {
      // 浏览计数失败不阻断详情查看
    }
  }

  async function toggleWish(noticeId: number): Promise<boolean> {
    const userStore = useUserStore()
    const before = [...userStore.wishIds]
    const wasWished = before.includes(noticeId)
    const optimistic = wasWished
      ? before.filter((id) => id !== noticeId)
      : [...before, noticeId]

    // 乐观更新：先改 UI，网络失败再回滚
    userStore.setWishIds(optimistic)
    const target = notices.value.find((item) => item.id === noticeId)
    if (target) target.isWished = !wasWished

    try {
      const result = await userApi.toggleWish(noticeId)
      const finalIds = result.isWished
        ? [...before.filter((id) => id !== noticeId), noticeId]
        : before.filter((id) => id !== noticeId)
      userStore.setWishIds(finalIds)
      if (target) target.isWished = result.isWished
      return result.isWished
    } catch {
      userStore.setWishIds(before)
      if (target) target.isWished = wasWished
      throw Error('收藏同步失败')
    }
  }

  function clear(): void {
    notices.value = []
    detail.value = null
    finished.value = false
    localStorage.removeItem(CACHE_KEY)
  }

  return {
    notices,
    filters,
    loading,
    moreLoading,
    finished,
    remaining,
    membershipType,
    periodType,
    limitReached,
    detail,
    load,
    loadMore,
    setFilters,
    resetFilters,
    openDetail,
    toggleWish,
    clear,
  }
})
