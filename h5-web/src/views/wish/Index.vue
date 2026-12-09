<template>
  <div class="wish-page">
    <div class="wish-header">
      <span class="wish-title">我的心动</span>
      <span class="wish-count">{{ wishList.length }} 位</span>
    </div>

    <van-pull-refresh v-model="refreshing" @refresh="onRefresh">
      <div class="list-container">
        <!-- 未登录空状态 -->
        <div v-if="!userStore.isLoggedIn" class="empty-state-box">
          <van-icon class="icon" name="lock" size="40" />
          <span class="main-text">登录后可收藏心动的人</span>
          <button class="btn-primary" @click="userStore.openAuthModal">立即登录</button>
        </div>

        <!-- 加载中 -->
        <div v-else-if="loading && wishList.length === 0" class="loading-box">
          <van-loading type="spinner" color="#e74c3c">正在加载心动记录...</van-loading>
        </div>

        <!-- 空状态 -->
        <div v-else-if="wishList.length === 0" class="empty-state-box">
          <van-icon class="icon" name="like-o" size="40" />
          <span class="main-text">还没有心动的人</span>
          <button class="btn-outline" @click="$router.push('/notice')">去看看推荐</button>
        </div>

        <div v-else class="single-list">
          <NoticeCard
            v-for="item in wishList"
            :key="item.id || item._id"
            :notice="item"
            @click-detail="handleOpenDetail"
          />
        </div>
      </div>
    </van-pull-refresh>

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
import { ref, onMounted } from 'vue'
import { useUserStore } from '@/stores/user'
import { viewPhone } from '@/api/notice'
import { getUserWishes, getMyWishIds } from '@/api/user'
import NoticeCard from '@/components/Notice/NoticeCard.vue'
import DetailModal from '@/components/Notice/DetailModal.vue'

const userStore = useUserStore()

const wishList = ref([])
const wishIds = ref(new Set())
const loading = ref(false)
const refreshing = ref(false)

const showDetailModal = ref(false)
const selectedNotice = ref(null)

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

const fetchWishes = async () => {
  if (!userStore.isLoggedIn) {
    wishList.value = []
    return
  }
  loading.value = true
  try {
    const res = await getUserWishes()
    wishList.value = Array.isArray(res) ? res : res?.notices || []
  } catch (err) {
    console.error('Fetch wishes error:', err)
  } finally {
    loading.value = false
    refreshing.value = false
  }
}

const onRefresh = async () => {
  if (userStore.isLoggedIn) {
    userStore.fetchProfile()
  }
  await fetchWishIds()
  await fetchWishes()
}

const handleOpenDetail = (notice) => {
  if (!userStore.isLoggedIn) {
    userStore.openAuthModal()
    return
  }
  hydrateContact(notice)
  selectedNotice.value = notice
  showDetailModal.value = true
}

// 登录用户获取明文联系方式并回写（不消耗配额）
const contactFetching = new Set()
const hydrateContact = async (notice) => {
  const id = notice.id || notice._id
  if (!id || notice.contactUnlocked || contactFetching.has(id)) return
  contactFetching.add(id)
  try {
    const res = await viewPhone(id)
    if (res) {
      notice.phone = res.phone || notice.contact_phone || notice.phone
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
  const target = wishList.value.find((item) => (item.id || item._id) === noticeId)
  if (target) {
    target.contactUnlocked = true
    target.phone = contact.phone
    target.socialAccount = contact.wechat
  }
}

const onUserBlocked = (noticeId) => {
  wishList.value = wishList.value.filter((item) => (item.id || item._id) !== noticeId)
}

const onWishChanged = ({ noticeId, isWished }) => {
  const nid = Number(noticeId)
  if (isWished) {
    wishIds.value.add(nid)
  } else {
    wishIds.value.delete(nid)
    wishList.value = wishList.value.filter((n) => Number(n.id || n._id) !== nid)
    showDetailModal.value = false
  }
}

onMounted(() => {
  if (userStore.isLoggedIn) {
    userStore.fetchProfile()
    fetchWishIds()
  }
  fetchWishes()
})
</script>

<style scoped>
.wish-page {
  min-height: 100vh;
  background-color: var(--bg-color);
  display: flex;
  flex-direction: column;
}

.wish-header {
  position: sticky;
  top: var(--brand-bar-height);
  z-index: 25;
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  padding: 12px 14px 10px;
  background-color: var(--bg-color);
}

.wish-title {
  font-size: 17px;
  font-weight: 700;
  color: var(--text-main);
}

.wish-count {
  font-size: 13px;
  color: var(--text-secondary);
}

.list-container {
  padding: 0 10px 16px;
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

.empty-state-box {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 0;
}

.empty-state-box .icon {
  color: var(--text-light);
  margin-bottom: 12px;
}

.empty-state-box .main-text {
  font-size: 14px;
  color: var(--text-secondary);
  margin-bottom: 16px;
}

.btn-primary {
  width: 140px;
  height: 40px;
  border: none;
  border-radius: 999px;
  background: var(--primary-gradient);
  color: #ffffff;
  font-size: 14px;
  font-weight: 600;
}

.btn-outline {
  height: 40px;
  padding: 0 22px;
  border: 1px solid var(--primary-color);
  border-radius: 999px;
  background: transparent;
  color: var(--primary-text);
  font-size: 14px;
}
</style>
