<template>
  <div class="notice-page">
    <!-- 1. 登录提示引导条（未登录时吸顶提示，点击直接唤起登录弹窗） -->
    <div v-if="!userStore.isLoggedIn" class="unlogin-banner" @click="userStore.openAuthModal">
      <div class="banner-left">
        <span class="banner-icon">🔒</span>
        <span class="banner-text">登录解锁更多内容</span>
      </div>
      <span class="banner-btn">去登录</span>
    </div>

    <!-- 2. 吸顶头部组合容器：Tabs 切换栏 + 筛选栏，滚动时统一锁定在顶部 -->
    <div class="sticky-header-wrapper">
      <!-- 主 Tab 切换栏：为你推荐、我的意愿 -->
      <div class="tabs-header">
        <div
          class="tab-item"
          :class="{ active: currentTab === 'assigned' }"
          @click="switchTab('assigned')"
        >
          <span>为你推荐</span>
          <div v-if="currentTab === 'assigned'" class="tab-indicator"></div>
        </div>

        <div
          class="tab-item"
          :class="{ active: currentTab === 'mine' }"
          @click="switchTab('mine')"
        >
          <span>我的心动</span>
          <div v-if="currentTab === 'mine'" class="tab-indicator"></div>
        </div>
      </div>

      <!-- 多维筛选组件（仅在为你推荐时显示） -->
      <div v-if="currentTab === 'assigned'" class="filter-bar-sticky-box">
        <FilterBar @filter-change="onFilterChange" />
      </div>
    </div>

    <!-- 5. 启事内容列表瀑布流与空状态 -->
    <van-pull-refresh v-model="refreshing" @refresh="onRefresh">
      <div class="list-container">
        <!-- 加载中 -->
        <div v-if="loading && currentList.length === 0" class="loading-box">
          <van-loading type="spinner" color="#e74c3c">正在为您推荐心仪嘉宾...</van-loading>
        </div>

        <!-- 我的意愿 - 未登录空状态 -->
        <div v-else-if="currentTab === 'mine' && !userStore.isLoggedIn" class="empty-state-box">
          <span class="icon">🔒</span>
          <span class="main-text">登录查看</span>
          <button class="btn-primary" style="margin-top: 14px; width: 120px; font-size: 13px; padding: 6px 0;" @click="userStore.openAuthModal">
            立即登录
          </button>
        </div>

        <!-- 列表暂无数据空状态 -->
        <div v-else-if="currentList.length === 0" class="empty-state-box">
          <span class="icon">{{ currentTab === 'mine' ? '💖' : '🔍' }}</span>
          <span class="main-text">{{ currentTab === 'mine' ? '暂无' : '暂无' }}</span>
          <button v-if="currentTab === 'mine'" class="btn-outline" style="margin-top: 14px;" @click="switchTab('assigned')">
            去挑选
          </button>
        </div>

        <!-- 单列列表排版 -->
        <div v-else class="single-list">
          <NoticeCard
            v-for="item in currentList"
            :key="item.id || item._id"
            :notice="item"
            @click-detail="handleOpenDetail"
          />
        </div>

        <!-- 触底开通 VIP 提示条（仅在为你推荐时展示，我的意愿不展示） -->
        <div v-if="currentList.length > 0 && currentTab === 'assigned'" class="vip-bottom-tip" @click="$router.push('/my')">
          <span class="vip-icon">✨</span>
          <span class="vip-text">开通vip权益获取更多</span>
        </div>

        <!-- 网站 ICP 备案信息 -->
        <footer class="site-icp-footer">
          <a href="https://beian.miit.gov.cn/" target="_blank" rel="noopener noreferrer">
            鄂ICP备17003072号-17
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
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { getNoticeList, viewPhone } from '@/api/notice'
import { getUserWishes, getMyWishIds } from '@/api/user'
import FilterBar from '@/components/Notice/FilterBar.vue'
import NoticeCard from '@/components/Notice/NoticeCard.vue'
import DetailModal from '@/components/Notice/DetailModal.vue'

const router = useRouter()
const userStore = useUserStore()

const currentTab = ref('assigned') // 'assigned' | 'mine'
const list = ref([])
const myWishes = ref([])
const wishIds = ref(new Set())
const loading = ref(false)
const refreshing = ref(false)

const showDetailModal = ref(false)
const selectedNotice = ref(null)

const activeFilters = ref({
  gender: '',
  housing: '',
  ageRange: '',
  height: '',
  weight: '',
  income: '',
  education: '',
  isPublicSector: ''
})

const currentList = computed(() => {
  return currentTab.value === 'mine' ? myWishes.value : list.value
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
    if (currentTab.value === 'mine') {
      if (!userStore.isLoggedIn) {
        myWishes.value = []
        return
      }
      const res = await getUserWishes()
      myWishes.value = Array.isArray(res) ? res : res?.notices || []
    } else {
      const params = {
        gender: activeFilters.value.gender || undefined,
        housingLocation: activeFilters.value.housing || undefined,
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
    }
  } catch (err) {
    console.error('Fetch notices error:', err)
  } finally {
    loading.value = false
    refreshing.value = false
  }
}

const switchTab = (tabName) => {
  currentTab.value = tabName
  fetchList()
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
    if (currentTab.value === 'mine') {
      myWishes.value = myWishes.value.filter((n) => Number(n.id || n._id) !== nid)
    }
  }
}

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

/* 未登录吸顶黄色引导条 */
.unlogin-banner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background-color: #fffbe6;
  border-bottom: 1px solid #ffe58f;
  padding: 8px 16px;
  font-size: 13px;
  cursor: pointer;
  position: sticky;
  top: 0;
  z-index: 30;
}

.banner-left {
  display: flex;
  align-items: center;
  gap: 6px;
}

.banner-icon {
  font-size: 14px;
}

.banner-text {
  color: #d46b08;
  font-weight: 500;
}

.banner-btn {
  background-color: #e74c3c;
  color: #ffffff;
  padding: 2px 10px;
  border-radius: 12px;
  font-size: 11px;
}

/* 吸顶组合容器 */
.sticky-header-wrapper {
  position: sticky;
  top: 0;
  z-index: 25;
  background-color: var(--bg-color);
}

/* 三个主 Tab 切换栏 */
.tabs-header {
  display: flex;
  background-color: #ffffff;
  border-bottom: 1px solid #eeeeee;
}

.filter-bar-sticky-box {
  padding: 8px 10px 6px;
  background-color: var(--bg-color);
}

.tab-item {
  flex: 1;
  text-align: center;
  padding: 12px 0 10px;
  font-size: 14px;
  color: #666666;
  position: relative;
  cursor: pointer;
}

.tab-item.active {
  color: #e74c3c;
  font-weight: 700;
}

.tab-indicator {
  position: absolute;
  bottom: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 28px;
  height: 2.5px;
  background-color: #e74c3c;
  border-radius: 2px;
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

/* 触底开通 VIP 提示条 */
.vip-bottom-tip {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 16px 0;
  font-size: 12px;
  color: #ff9800;
  cursor: pointer;
}

.vip-icon {
  font-size: 14px;
}

/* 网站 ICP 备案信息 */
.site-icp-footer {
  text-align: center;
  padding: 14px 0 20px 0;
}

.site-icp-footer a {
  font-size: 12px;
  color: #a0aec0;
  text-decoration: none;
  transition: color 0.2s ease;
}

.site-icp-footer a:hover,
.site-icp-footer a:active {
  color: #718096;
  text-decoration: underline;
}
</style>
