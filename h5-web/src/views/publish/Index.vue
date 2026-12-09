<template>
  <div class="publish-page">
    <!-- 顶栏：轻量化标题 + 悬浮胶囊按钮 -->
    <div class="page-header">
      <div class="header-content">
        <div class="title-wrap">
          <span class="page-title">我的发布</span>
          <span v-if="myNotices.length > 0" class="page-count">共 {{ myNotices.length }} 条</span>
        </div>
        <div v-if="userStore.isLoggedIn" class="btn-create" @click="onNewNotice">
          <span class="icon-plus">+</span>
          <span>发布启事</span>
        </div>
      </div>
    </div>

    <!-- 页面主体容器 -->
    <div class="page-body">
      <!-- 加载中 -->
      <div v-if="loading" class="loading-state">
        <van-loading type="spinner" color="#ff5e62">加载中...</van-loading>
      </div>

      <!-- 未登录空状态 -->
      <div v-else-if="!userStore.isLoggedIn" class="empty-card">
        <van-icon class="empty-art" name="lock" size="44" />
        <span class="empty-title">登录后管理您的启事</span>
        <span class="empty-desc">发布与管理您或家人的相亲启事</span>
        <button class="btn-empty-action" @click="userStore.openAuthModal">立即登录</button>
      </div>

      <!-- 空状态 -->
      <div v-else-if="myNotices.length === 0" class="empty-card">
        <van-icon class="empty-art" name="edit" size="44" />
        <span class="empty-title">您还没有发布过相亲启事</span>
        <span class="empty-desc">填写基本资料即可发布，随时可以修改</span>
        <button class="btn-empty-action" @click="onNewNotice">立即发布</button>
      </div>

      <!-- 启事列表：单列布局，与首页 NoticeCard 保持一致 -->
      <div v-else class="single-list">
        <div
          v-for="item in myNotices"
          :key="item.id || item._id"
          class="publish-card-wrapper"
        >
          <!-- 直接复用首页 NoticeCard 组件 -->
          <NoticeCard
            :notice="item"
            :is-logged-in="true"
            @click-card="handleOpenDetail"
            @click-detail="handleOpenDetail"
          >
            <!-- 卡片专属管理操作：与「更多信息」同一行 -->
            <template #footer-left>
              <button class="btn-manage btn-edit" @click.stop="onEditNotice(item)">
                <van-icon class="manage-icon" name="edit" />
                <span>编辑</span>
              </button>
              <div class="manage-divider"></div>
              <button class="btn-manage btn-del" @click.stop="onDeleteNotice(item)">
                <van-icon class="manage-icon" name="delete-o" />
                <span>删除</span>
              </button>
            </template>
          </NoticeCard>
        </div>
      </div>
    </div>

    <!-- 复用首页详细信息资料弹窗（点击更多信息/卡片直接查看风采照与联系方式） -->
    <DetailModal
      v-model:show="showDetailModal"
      :notice="selectedNotice"
      :is-mine="true"
    />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { showToast, showSuccessToast, showConfirmDialog } from 'vant'
import { useUserStore } from '@/stores/user'
import { getUserNotices } from '@/api/user'
import { deleteNotice } from '@/api/notice'
import NoticeCard from '@/components/Notice/NoticeCard.vue'
import DetailModal from '@/components/Notice/DetailModal.vue'

const router = useRouter()
const userStore = useUserStore()

const loading = ref(false)
const myNotices = ref([])
const showDetailModal = ref(false)
const selectedNotice = ref(null)

const fetchNotices = async () => {
  if (!userStore.isLoggedIn) {
    myNotices.value = []
    return
  }

  loading.value = true
  try {
    const res = await getUserNotices()
    if (Array.isArray(res)) {
      myNotices.value = res
    } else if (res && Array.isArray(res.notices)) {
      myNotices.value = res.notices
    } else {
      myNotices.value = []
    }
  } catch (err) {
    console.error('Fetch my notices error:', err)
  } finally {
    loading.value = false
  }
}

const onNewNotice = () => {
  if (!userStore.isLoggedIn) {
    userStore.openAuthModal()
    return
  }
  sessionStorage.removeItem('editNoticeData')
  router.push('/publish/edit')
}

const onEditNotice = (item) => {
  sessionStorage.setItem('editNoticeData', JSON.stringify(item))
  router.push(`/publish/edit?id=${item.id || item._id}`)
}

const onDeleteNotice = (item) => {
  showConfirmDialog({
    title: '确认删除',
    message: `确定要删除「${item.name}」的相亲启事吗？删除后不可恢复。`,
    confirmButtonColor: '#e74c3c'
  })
    .then(async () => {
      try {
        await deleteNotice(item.id || item._id)
        showSuccessToast('删除成功')
        if (selectedNotice.value && (selectedNotice.value.id === item.id || selectedNotice.value._id === item._id)) {
          showDetailModal.value = false
        }
        fetchNotices()
      } catch (e) {
        showToast('删除失败，请重试')
      }
    })
    .catch(() => {})
}

const handleOpenDetail = (notice) => {
  selectedNotice.value = notice
  showDetailModal.value = true
}

onMounted(() => {
  fetchNotices()
})
</script>

<style scoped>
.publish-page {
  padding-bottom: 16px;
  background-color: var(--bg-color);
  min-height: 100vh;
}

/* 页面标题栏：吸在全局品牌栏下方 */
.page-header {
  position: sticky;
  top: var(--brand-bar-height);
  z-index: 20;
  background: #ffffff;
  padding: 12px 16px;
  border-bottom: 1px solid #f1f5f9;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.title-wrap {
  display: flex;
  align-items: baseline;
  gap: 8px;
}

.page-title {
  font-size: 19px;
  font-weight: 700;
  color: var(--text-main);
}

.page-count {
  font-size: 13px;
  color: var(--text-secondary);
}

.btn-create {
  display: flex;
  align-items: center;
  gap: 4px;
  background: var(--primary-gradient);
  color: #ffffff;
  height: 34px;
  padding: 0 14px;
  border-radius: 999px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
}

.icon-plus {
  font-size: 15px;
  line-height: 1;
}

.page-body {
  padding: 10px;
}

.loading-state {
  display: flex;
  justify-content: center;
  padding: 60px 0;
}

.empty-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  text-align: center;
}

.empty-art {
  color: var(--text-light);
  margin-bottom: 14px;
}

.empty-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-main);
  margin-bottom: 6px;
}

.empty-desc {
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 20px;
}

.btn-empty-action {
  background: var(--primary-gradient);
  color: #ffffff;
  border: none;
  height: 42px;
  padding: 0 26px;
  border-radius: 999px;
  font-size: 14px;
  font-weight: 600;
}

/* 单列列表 */
.single-list {
  display: flex;
  flex-direction: column;
}

/* 卡片容器：仅控制外边距，卡片形状/底纹/阴影交由 NoticeCard 依 variant 自行呈现，
   避免 wrapper 的白底与 overflow 裁掉票券缺口 */
.publish-card-wrapper {
  margin-bottom: 12px;
}

/* 仅去掉重复的外边距，保留卡片自身形状与阴影 */
.publish-card-wrapper :deep(.notice-card) {
  margin-bottom: 0;
}

/* 卡片专属管理操作按钮（嵌入 NoticeCard 底部插槽） */
.btn-manage {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 3px;
  border: none;
  background: transparent;
  font-size: 13px;
  font-weight: 500;
  min-height: 40px;
  padding: 0 4px;
  cursor: pointer;
  border-radius: 4px;
  transition: all 0.15s ease;
  white-space: nowrap;
}

.btn-manage:active {
  background: rgba(0, 0, 0, 0.05);
  transform: scale(0.97);
}

.btn-edit {
  color: var(--male-color);
}

.btn-del {
  color: var(--primary-text);
}

.manage-icon {
  font-size: 13px;
}

.manage-divider {
  width: 1px;
  height: 11px;
  background: var(--border-light);
}
</style>
