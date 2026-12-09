<template>
  <div class="notice-page">
    <!-- 1. 吸顶头部组合容器：筛选栏，滚动时统一锁定在顶部（让位给全局品牌栏） -->
    <div class="sticky-header-wrapper">
      <!-- 多维筛选组件 -->
      <div class="filter-bar-sticky-box">
        <FilterBar @filter-change="onFilterChange" />
      </div>
    </div>

    <!-- 5. 启事内容列表瀑布流与空状态 -->
    <van-pull-refresh v-model="refreshing" @refresh="onRefresh">
      <div class="list-container">
        <!-- 加载中 -->
        <div v-if="loading && list.length === 0" class="loading-box">
          <van-loading type="spinner" color="#e74c3c">正在为您推荐心仪嘉宾...</van-loading>
        </div>

        <!-- 列表暂无数据空状态 -->
        <div v-else-if="list.length === 0" class="empty-state-box">
          <van-icon class="icon" name="search" size="40" />
          <span class="main-text">{{ hasActiveFilter ? '没有符合条件的启事' : '暂时还没有启事' }}</span>
          <span class="sub-tip">
            {{ hasActiveFilter ? '试试放宽筛选条件' : '点底部「发布」即可发布第一条' }}
          </span>
        </div>

        <!-- 单列列表排版：外层 reveal-item 承载滚动入场动效，避免与卡片自身 :active 缩放冲突 -->
        <div v-else class="single-list">
          <div
            v-for="item in list"
            :key="item.id || item._id"
            class="reveal-item"
          >
            <NoticeCard
              :notice="item"
              @click-detail="handleOpenDetail"
            />
          </div>
        </div>

        <!-- 触底开通 VIP 提示条 -->
        <div v-if="list.length > 0" class="vip-bottom-tip" @click="$router.push('/my')">
          <van-icon name="gem-o" />
          <span class="vip-text">开通会员可查看更多启事</span>
        </div>

        <!-- 网站 ICP 备案信息（仅首页展示） -->
        <footer class="site-icp-footer">
          <a href="https://beian.miit.gov.cn/" target="_blank" rel="noopener noreferrer">
            鄂ICP备17003072号-17
          </a>
          <a
            class="site-gongan-link"
            href="https://beian.mps.gov.cn/#/query/webSearch?code=42110002000513"
            target="_blank"
            rel="noopener noreferrer"
          >
            <img class="site-gongan-icon" :src="gonganIcon" alt="公安备案" />
            <span>鄂公网安备42110002000513号</span>
          </a>
        </footer>
      </div>
    </van-pull-refresh>

    <!-- 6. 全屏/半屏详细信息资料弹窗 -->
    <DetailModal
      v-model:show="showDetailModal"
      :notice="selectedNotice"
      :is-mine="false"
      :is-wished="selectedNotice ? wishIds.has(Number(selectedNotice.id || selectedNotice._id)) : false"
      @unlocked="onContactUnlocked"
      @blocked="onUserBlocked"
      @wish-change="onWishChanged"
    />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { getNoticeList, viewPhone } from '@/api/notice'
import { getMyWishIds } from '@/api/user'
import FilterBar from '@/components/Notice/FilterBar.vue'
import NoticeCard from '@/components/Notice/NoticeCard.vue'
import DetailModal from '@/components/Notice/DetailModal.vue'
import gonganIcon from '@/assets/images/gongan.png'

const router = useRouter()
const userStore = useUserStore()

const list = ref([])
const wishIds = ref(new Set())
const loading = ref(false)
const refreshing = ref(false)

const showDetailModal = ref(false)
const selectedNotice = ref(null)

const activeFilters = ref({
  gender: '',
  ageRange: '',
  height: '',
  weight: '',
  income: '',
  education: '',
  isPublicSector: ''
})

const fetchWishIds = async () => {
  if (!userStore.isLoggedIn) {
    wishIds.value = new Set()
    return
  }
  try {
    const res = await getMyWishIds()
    if (res && Array.isArray(res.wishIds)) {
      wishIds.value = new Set(res.wishIds.map(Number))
    }
  } catch (e) {}
}

const fetchList = async () => {
  loading.value = true
  try {
    const params = {
      gender: activeFilters.value.gender || undefined,
      income: activeFilters.value.income || undefined,
      education: activeFilters.value.education || undefined
    }

    if (activeFilters.value.ageRange) {
      const parts = activeFilters.value.ageRange.split('-')
      params.minAge = parts[0]
      params.maxAge = parts[1]
    }

    if (activeFilters.value.height) {
      const parts = activeFilters.value.height.split('-')
      params.minHeight = parts[0]
      params.maxHeight = parts[1]
    }

    if (activeFilters.value.weight) {
      const parts = activeFilters.value.weight.split('-')
      params.minWeight = parts[0]
      params.maxWeight = parts[1]
    }

    if (activeFilters.value.isPublicSector !== '' && activeFilters.value.isPublicSector !== undefined) {
      params.isPublicSector = activeFilters.value.isPublicSector === '1' ? 'true' : 'false'
    }

    if (activeFilters.value.isVerified !== '' && activeFilters.value.isVerified !== undefined) {
      params.isVerified = activeFilters.value.isVerified
    }

    const res = await getNoticeList(params)
    if (Array.isArray(res)) {
      list.value = res
    } else if (res && Array.isArray(res.notices)) {
      list.value = res.notices
      if (typeof res.remaining !== 'undefined') {
        userStore.quota.remaining = res.remaining
      }
    } else if (res && Array.isArray(res.list)) {
      list.value = res.list
    } else {
      list.value = []
    }
  } catch (err) {
    console.error('Fetch notices error:', err)
  } finally {
    loading.value = false
    refreshing.value = false
    // 列表渲染完成后重新绑定滚动入场观察器（首次加载/下拉刷新/筛选切换均会走到这里）
    applyReveal()
  }
}

const onRefresh = () => {
  if (userStore.isLoggedIn) {
    userStore.fetchProfile()
  }
  fetchList()
}

const onFilterChange = (filters) => {
  activeFilters.value = { ...filters }
  fetchList()
}

// 是否处于筛选态：用于区分「筛选无结果」与「真的没有数据」
const hasActiveFilter = computed(() =>
  Object.values(activeFilters.value).some((v) => v !== '' && v !== undefined && v !== null)
)

// 未登录：点「更多信息」只弹登录弹窗，不进详情
// 已登录：进详情，且联系方式直接明文展示（不展示在首页卡片上）
const handleOpenDetail = (notice) => {
  if (!userStore.isLoggedIn) {
    userStore.openAuthModal()
    return
  }
  // 进入详情弹窗前，先取一次明文手机号（列表接口返回的是脱敏号码）
  hydrateContact(notice)
  selectedNotice.value = notice
  showDetailModal.value = true
}

// 已登录时获取明文联系方式并回写到列表项（不消耗配额）
const contactFetching = new Set()
const hydrateContact = async (notice) => {
  const id = notice.id || notice._id
  if (!id || notice.contactUnlocked || contactFetching.has(id)) return
  contactFetching.add(id)
  try {
    const res = await viewPhone(id)
    if (res) {
      notice.phone = res.phone || res.contact_phone || notice.phone
      if (res.socialAccount) notice.socialAccount = res.socialAccount
      notice.contactUnlocked = true
    }
  } catch (e) {
    // 失败时保持脱敏展示，不阻断详情弹窗
  } finally {
    contactFetching.delete(id)
  }
}

const onContactUnlocked = ({ noticeId, contact }) => {
  userStore.fetchProfile()
  const target = list.value.find((item) => (item.id || item._id) === noticeId)
  if (target) {
    target.contactUnlocked = true
    target.phone = contact.phone
    target.socialAccount = contact.wechat
  }
}

const onUserBlocked = (noticeId) => {
  list.value = list.value.filter((item) => (item.id || item._id) !== noticeId)
}

const onWishChanged = ({ noticeId, isWished }) => {
  const nid = Number(noticeId)
  if (isWished) {
    wishIds.value.add(nid)
  } else {
    wishIds.value.delete(nid)
  }
}

// ===== 滚动入场动效（常驻）：每次进入视口都「偏移浮现」+ 同屏错落延迟 =====
let revealObserver = null

const setupRevealObserver = () => {
  // 兼容不支持 IntersectionObserver 的环境：直接显示全部卡片
  if (typeof IntersectionObserver === 'undefined') {
    document.querySelectorAll('.reveal-item').forEach((el) => el.classList.add('is-visible'))
    return
  }
  if (revealObserver) revealObserver.disconnect()

  revealObserver = new IntersectionObserver(
    (entries) => {
      // 离开视口的卡片：瞬间复位到初始态（无退场动画），供下次进入时重播
      entries.filter((e) => !e.isIntersecting).forEach((entry) => {
        const el = entry.target
        el.classList.add('instant-reset')
        el.classList.remove('is-visible')
        el.style.transitionDelay = ''
      })

      // 同一批进入视口的卡片，按出现顺序依次延迟，形成错落感
      const entering = entries.filter((e) => e.isIntersecting)
      entering.forEach((entry, i) => {
        const el = entry.target
        // 先撤销 instant-reset 恢复过渡，并强制回流，确保下面的状态变化能触发 transition
        el.classList.remove('instant-reset')
        void el.offsetWidth
        el.style.transitionDelay = `${i * 90}ms`
        el.classList.add('is-visible')
      })
      // 不再 unobserve：滚出再滚入时动效会重新播放，实现「常驻」
    },
    {
      root: null,
      rootMargin: '0px 0px -8% 0px', // 元素露出视口约 8% 后才触发，避免刚露头就动
      threshold: 0.08
    }
  )

  document.querySelectorAll('.reveal-item').forEach((el) => revealObserver.observe(el))
}

// 列表数据变化（加载/刷新/筛选）后，重新绑定观察器
// 用 nextTick 等待 DOM 渲染完成，保证拿到最新的卡片节点
const applyReveal = async () => {
  await nextTick()
  setupRevealObserver()
}

onBeforeUnmount(() => {
  if (revealObserver) revealObserver.disconnect()
})

onMounted(() => {
  if (userStore.isLoggedIn) {
    userStore.fetchProfile()
    fetchWishIds()
  }
  fetchList()
})
</script>

<style scoped>
.notice-page {
  min-height: 100vh;
  background-color: var(--bg-color);
  display: flex;
  flex-direction: column;
}

/* 吸顶组合容器：吸在全局品牌栏下方 */
.sticky-header-wrapper {
  position: sticky;
  top: var(--brand-bar-height);
  z-index: 25;
  background-color: var(--bg-color);
  box-shadow: 0 6px 10px -8px rgba(120, 90, 60, 0.22);
}

.filter-bar-sticky-box {
  padding: 8px 10px 6px;
  background-color: var(--bg-color);
}

.list-container {
  padding: 10px;
}

.loading-box {
  display: flex;
  justify-content: center;
  padding: 60px 0;
}

.single-list {
  display: flex;
  flex-direction: column;
}

/* 滚动入场动效：卡片默认下沉 + 透明，进入视口后归位浮现；
   曲线用缓出（cubic-bezier）让位移自然减速，配合 JS 设置的递增 transition-delay 形成错落 */
.reveal-item {
  opacity: 0;
  transform: translateY(28px);
  transition:
    opacity 0.55s ease,
    transform 0.65s cubic-bezier(0.22, 1, 0.36, 1);
  will-change: opacity, transform;
}

.reveal-item.is-visible {
  opacity: 1;
  transform: translateY(0);
}

/* 滚出视口时的复位：关闭过渡，瞬间回到初始态，避免看到「下沉淡出」的反向动画 */
.reveal-item.instant-reset {
  transition: none !important;
}

/* 尊重系统「减少动态效果」偏好 */
@media (prefers-reduced-motion: reduce) {
  .reveal-item {
    opacity: 1;
    transform: none;
    transition: none;
  }
}

/* 触底开通 VIP 提示条 */
.vip-bottom-tip {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 16px 0;
  font-size: 13px;
  color: var(--warning-color);
  cursor: pointer;
}

/* 网站 ICP 备案信息（仅首页） */
.site-icp-footer {
  text-align: center;
  padding: 14px 0 8px 0;
}

.site-icp-footer a {
  font-size: 12px;
  color: var(--text-secondary);
  text-decoration: none;
  transition: color 0.2s ease;
}

.site-icp-footer a:hover,
.site-icp-footer a:active {
  color: var(--text-regular);
  text-decoration: underline;
}

.site-gongan-link {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  margin-top: 6px;
}

.site-gongan-icon {
  width: 14px;
  height: 15px;
  display: block;
  object-fit: contain;
}
</style>
