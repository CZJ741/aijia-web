<template>
  <!-- 详情弹窗：小程序同款底部上滑半屏卡片 -->
  <van-popup
    v-model:show="visible"
    position="bottom"
    round
    class="detail-popup"
    :style="{ height: '82%', maxHeight: '85%' }"
    @close="handleClose"
  >
    <div v-if="notice" class="detail-card">
      <!-- 弹窗顶栏：姓名、性别标签、身份角标与关闭叉号 -->
      <div class="detail-header">
        <div class="detail-title-row">
          <span class="detail-name">{{ notice.name || notice.alias }}</span>
          <span
            class="detail-gender-tag"
            :class="notice.gender === '男' ? 'male' : 'female'"
          >
            {{ notice.gender }}
          </span>
          <div class="detail-role-wrap">
            <span class="detail-role">
              {{ notice.publisherRole || '本人' }}发布
            </span>
            <div v-if="notice.isPublisherVerified" class="detail-stamp-verified">
              <span class="detail-stamp-inner">已实名</span>
            </div>
          </div>
        </div>

        <div class="header-right-actions">
          <button
            v-if="!isMine"
            class="btn-wish-icon"
            :class="{ 'is-wished': isWished }"
            @click="handleToggleWish"
          >
            {{ isWished ? '❤️意愿' : '🤍 加入意愿' }}
          </button>
          <div class="detail-close" @click="handleClose">✕</div>
        </div>
      </div>

      <!-- 弹窗可滚动主体区 -->
      <div class="detail-scroll">
        <!-- 个人照片轮播相册 -->
        <div v-if="imagesList.length > 0" class="detail-section">
          <span class="section-sub-title">个人照片 ({{ imagesList.length }}张)</span>
          <div class="photos-scroll">
            <img
              v-for="(img, idx) in imagesList"
              :key="idx"
              :src="formatImageUrl(img)"
              class="photo-thumb-lg"
              @click="onPreviewPhoto(idx)"
            />
          </div>
        </div>

        <!-- 详细信息网格 -->
        <div class="detail-section">
          <span class="section-sub-title">基本信息</span>
          <div class="detail-grid">
            <div v-if="notice.age" class="detail-field">
              <span class="field-label">年龄</span>
              <span class="field-value">{{ notice.age }}岁</span>
            </div>
            <div v-if="notice.housingLocation" class="detail-field">
              <span class="field-label">住房</span>
              <span class="field-value">{{ notice.housingLocation }}房</span>
            </div>
            <div v-if="notice.height" class="detail-field">
              <span class="field-label">身高</span>
              <span class="field-value">{{ notice.height }} cm</span>
            </div>
            <div v-if="notice.weight" class="detail-field">
              <span class="field-label">体重</span>
              <span class="field-value">{{ notice.weight }} kg</span>
            </div>
            <div v-if="notice.occupation" class="detail-field">
              <span class="field-label">职业</span>
              <span class="field-value">{{ notice.occupation }}</span>
            </div>
            <div v-if="notice.education" class="detail-field">
              <span class="field-label">学历</span>
              <span class="field-value font-highlight">{{ notice.education }}</span>
            </div>
            <div v-if="notice.income || notice.income_level" class="detail-field">
              <span class="field-label">年收入</span>
              <span class="field-value font-highlight">{{ notice.income || notice.income_level }}</span>
            </div>
            <div v-if="notice.isPublicSector || notice.is_system_staff" class="detail-field">
              <span class="field-label">体制内</span>
              <span class="field-value text-red">体制内单位</span>
            </div>
          </div>
        </div>

        <!-- 个人备注与择偶要求 -->
        <div v-if="notice.remark" class="detail-section">
          <div class="detail-remark-box">
            <p class="remark-content">{{ notice.remark }}</p>
          </div>
        </div>

        <!-- 联系方式卡片区 -->
        <div class="detail-section">
          <span class="section-sub-title">联系途径</span>
          <div class="contact-info-card">
            <!-- 手机号 -->
            <div class="contact-line">
              <div class="line-left">
                <span class="line-label">手机号码</span>
                <span class="line-val phone-highlight">{{ displayPhone }}</span>
              </div>
              <div class="line-actions">
                <!-- 未解锁状态：显示“查看联系方式”按钮 -->
                <button
                  v-if="!isUnlocked"
                  class="mini-btn btn-call"
                  @click="handleUnlockPhone"
                >
                  查看联系方式
                </button>
                <!-- 已解锁状态：显示拨打和复制按钮 -->
                <template v-else>
                  <a :href="`tel:${rawPhone}`" class="mini-btn btn-call" style="text-decoration:none;">拨打</a>
                  <button class="mini-btn" @click="handleCopy(rawPhone)">复制</button>
                </template>
              </div>
            </div>

            <!-- 微信号（已解锁或本人且存在时展示） -->
            <div v-if="isUnlocked && displaySocial" class="contact-line">
              <div class="line-left">
                <span class="line-label">微信 / 社交账号</span>
                <span class="line-val social-highlight">{{ displaySocial }}</span>
              </div>
              <div class="line-actions">
                <button class="mini-btn" @click="handleCopy(displaySocial)">复制</button>
              </div>
            </div>
          </div>
        </div>

        <!-- UGC 维权操作区：举报与屏蔽拉黑（小程序同款审核规范，仅对他人的启事展示） -->
        <div v-if="!isMine" class="detail-ugc-actions">
          <div class="ugc-btn" @click="openReport">
            <span class="ugc-icon">🚨</span>
            <span class="ugc-text">举报违规</span>
          </div>
          <span class="ugc-split">|</span>
          <div class="ugc-btn" @click="handleBlock">
            <span class="ugc-icon">🚫</span>
            <span class="ugc-text">屏蔽此人</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 举报违规弹窗 -->
    <van-dialog
      v-model:show="showReportModal"
      title="举报不良信息"
      show-cancel-button
      confirm-button-color="#e74c3c"
      @confirm="submitReport"
    >
      <div class="report-content-body">
        <div class="report-tip">为了共同维护健康真实的相亲交友环境，请选择违规类型：</div>
        <div class="report-picker-trigger" @click="showReasonPicker = true">
          <span class="picker-label">违规类型：</span>
          <span class="picker-val">{{ selectedReason }}</span>
          <span class="picker-arrow">▼</span>
        </div>
        <van-field
          v-model="reportDescription"
          type="textarea"
          rows="2"
          placeholder="可在此补充违规详情与描述说明（选填）"
          maxlength="200"
          show-word-limit
        />
      </div>
    </van-dialog>

    <van-popup v-model:show="showReasonPicker" position="bottom" round class="detail-reason-popup">
      <van-picker
        title="选择违规原因"
        :columns="reportReasons"
        @confirm="onReasonConfirm"
        @cancel="showReasonPicker = false"
      />
    </van-popup>
  </van-popup>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { useRouter } from 'vue-router'
import { showImagePreview, showConfirmDialog, showToast, showSuccessToast } from 'vant'
import { useUserStore } from '@/stores/user'
import { viewPhone, reportNotice } from '@/api/notice'
import { blockUser, toggleWish } from '@/api/user'
import { formatImageUrl } from '@/utils/image'

const props = defineProps({
  show: {
    type: Boolean,
    default: false
  },
  notice: {
    type: Object,
    default: null
  },
  isMine: {
    type: Boolean,
    default: false
  },
  isWished: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['update:show', 'unlocked', 'blocked', 'wish-change'])
const router = useRouter()
const userStore = useUserStore()

const visible = ref(props.show)
const localContact = ref(null)

const showReportModal = ref(false)
const showReasonPicker = ref(false)
const selectedReason = ref('垃圾广告或虚假信息')
const reportDescription = ref('')

const reportReasons = [
  { text: '垃圾广告或虚假信息', value: '垃圾广告或虚假信息' },
  { text: '色情低俗或骚扰', value: '色情低俗或骚扰' },
  { text: '冒充他人或侵犯隐私', value: '冒充他人或侵犯隐私' },
  { text: '诈骗或要求转账', value: '诈骗或要求转账' },
  { text: '政治或违法违规', value: '政治或违法违规' },
  { text: '其他不当行为', value: '其他不当行为' }
]

watch(
  () => props.show,
  (val) => {
    visible.value = val
    if (val) {
      localContact.value = null
    }
  }
)

const imagesList = computed(() => {
  if (!props.notice) return []
  if (Array.isArray(props.notice.images) && props.notice.images.length > 0) {
    return props.notice.images
  }
  if (Array.isArray(props.notice.photos) && props.notice.photos.length > 0) {
    return props.notice.photos
  }
  return []
})

const isUnlocked = computed(() => {
  if (props.isMine) return true
  // 登录用户直接可见，无需再点“查看联系方式”消耗配额
  if (userStore.isLoggedIn) return true
  if (props.notice?.contactUnlocked) return true
  if (localContact.value) return true
  return false
})

const rawPhone = computed(() => {
  if (localContact.value?.phone) return localContact.value.phone
  return props.notice?.fullPhone || props.notice?.phone || ''
})

const displayPhone = computed(() => {
  if (isUnlocked.value) {
    return rawPhone.value
  }
  const p = props.notice?.phone || props.notice?.contact_phone || ''
  if (p.length === 11) {
    return `${p.slice(0, 3)}****${p.slice(7)}`
  }
  return p ? `${p.slice(0, 3)}****` : '***********'
})

const displaySocial = computed(() => {
  if (localContact.value?.wechat) return localContact.value.wechat
  return props.notice?.socialAccount || props.notice?.wechat || ''
})

const onPreviewPhoto = (index) => {
  showImagePreview({
    images: imagesList.value.map(formatImageUrl),
    startPosition: index,
    closeable: true
  })
}

// 解锁联系方式
const handleUnlockPhone = () => {
  if (!userStore.isLoggedIn) {
    visible.value = false
    emit('update:show', false)
    userStore.openAuthModal()
    return
  }

  if (userStore.quota.remaining <= 0) {
    showConfirmDialog({
      title: '查看配额已用完',
      message: '您当期的相亲启事联系方式查看配额已耗尽，可前往会员中心开通或升级会员享受海量匹配。',
      confirmButtonText: '去开通会员',
      cancelButtonText: '取消'
    })
      .then(() => {
        visible.value = false
        emit('update:show', false)
        router.push('/my')
      })
      .catch(() => {})
    return
  }

  showConfirmDialog({
    title: '查看联系方式确认',
    message: '查看该相亲启事联系方式将消耗 1 次查看配额，是否继续？',
    confirmButtonText: '查看',
    confirmButtonColor: '#e74c3c',
    cancelButtonText: '取消'
  })
    .then(async () => {
      try {
        const res = await viewPhone(props.notice.id || props.notice._id)
        if (res) {
          localContact.value = {
            phone: res.phone || res.contact_phone,
            wechat: res.socialAccount || res.wechat
          }
          userStore.decrementQuota()
          showSuccessToast('已成功查看')
          emit('unlocked', { noticeId: props.notice.id || props.notice._id, contact: localContact.value })
        }
      } catch (err) {}
    })
    .catch(() => {})
}

const handleCopy = (text) => {
  if (!text) return
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard
      .writeText(text)
      .then(() => showSuccessToast('已复制到剪贴板'))
      .catch(() => showToast('复制失败'))
  } else {
    showToast('请手动长按复制')
  }
}

const openReport = () => {
  if (!userStore.isLoggedIn) {
    userStore.openAuthModal()
    return
  }
  showReportModal.value = true
}

const onReasonConfirm = ({ selectedOptions }) => {
  selectedReason.value = selectedOptions[0].text
  showReasonPicker.value = false
}

const submitReport = async () => {
  try {
    await reportNotice({
      // 后端 report_notice 读取的是 noticeId，此前误传为 targetNoticeId，
      // 导致 noticeId 恒为 undefined，接口必然返回 400「请选择要举报的启事」
      noticeId: props.notice?.id || props.notice?._id,
      reason: selectedReason.value,
      description: reportDescription.value
    })
    showSuccessToast('感谢您的反馈，已收到举报')
    reportDescription.value = ''
  } catch (e) {}
}

const handleBlock = () => {
  if (!userStore.isLoggedIn) {
    userStore.openAuthModal()
    return
  }
  showConfirmDialog({
    title: '确认拉黑',
    message: '屏蔽拉黑后，您将不再看到该嘉宾发布的任何启事，确认拉黑吗？',
    confirmButtonColor: '#e74c3c'
  })
    .then(async () => {
      try {
        const targetUserId = props.notice?.userId || props.notice?.user_id
        const noticeId = props.notice?.id || props.notice?._id
        // 同时传 noticeId：userId 缺失时后端可从启事反查目标用户
        await blockUser(targetUserId, noticeId)
        showSuccessToast('已拉黑该用户')
        visible.value = false
        emit('update:show', false)
        emit('blocked', noticeId)
      } catch (e) {}
    })
    .catch(() => {})
}

const handleToggleWish = async () => {
  if (!userStore.isLoggedIn) {
    userStore.openAuthModal()
    return
  }
  const noticeId = props.notice?.id || props.notice?._id
  if (!noticeId) return
  try {
    const res = await toggleWish(noticeId)
    const newStatus = res?.isWished ?? !props.isWished
    showSuccessToast(newStatus ? '已加入心动意愿' : '已移出意愿')
    emit('wish-change', { noticeId, isWished: newStatus })
  } catch (err) {}
}

const handleClose = () => {
  visible.value = false
  emit('update:show', false)
}
</script>

<style scoped>
/* 详情卡片容器 */
.detail-card {
  display: flex;
  flex-direction: column;
  height: 100%;
  background: #ffffff;
}

/* 顶部 Header */
.detail-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 18px 10px;
  border-bottom: 1px solid #f1f5f9;
}

.header-right-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}

.btn-wish-icon {
  border: 1px solid #fed7aa;
  background: #fff7ed;
  color: #ea580c;
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 4px;
}

.btn-wish-icon.is-wished {
  background: #fef2f2;
  border-color: #fecaca;
  color: #e11d48;
}

.detail-title-row {
  display: flex;
  align-items: center;
  gap: 6px;
}

.detail-name {
  font-size: 19px;
  font-weight: 800;
  color: #1e293b;
}

.detail-gender-tag {
  font-size: 11px;
  font-weight: 600;
  padding: 2px 7px;
  border-radius: 8px;
}

.detail-gender-tag.male {
  background: #ebf5fb;
  color: #2980b9;
}

.detail-gender-tag.female {
  background: #fdf2e9;
  color: #d35400;
}

.detail-role-wrap {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.detail-role {
  font-size: 10px;
  color: #8c9ba5;
  background: #f4f6f8;
  padding: 2px 6px;
  border-radius: 4px;
}

.detail-stamp-verified {
  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border: 1.5px solid #e11d48;
  border-radius: 3px;
  padding: 1px 4px;
  transform: rotate(-6deg);
  background: rgba(254, 242, 242, 0.7);
  box-shadow: 0 1px 3px rgba(225, 29, 72, 0.12);
}

.detail-stamp-inner {
  font-size: 9px;
  font-weight: 800;
  color: #e11d48;
  letter-spacing: 1px;
  line-height: 1.1;
  text-shadow: 0.2px 0.2px 0px rgba(225, 29, 72, 0.25);
}

.detail-close {
  font-size: 19px;
  color: #94a3b8;
  padding: 3px 6px;
  line-height: 1;
  cursor: pointer;
}

/* 滚动区 */
.detail-scroll {
  flex: 1;
  overflow-y: auto;
  padding: 12px 18px calc(40px + env(safe-area-inset-bottom));
  box-sizing: border-box;
}

.detail-section {
  margin-bottom: 14px;
}

.section-sub-title {
  font-size: 12.5px;
  font-weight: 700;
  color: #64748b;
  margin-bottom: 7px;
  display: block;
}

/* 照片横向滚动条 */
.photos-scroll {
  display: flex;
  gap: 8px;
  overflow-x: auto;
  padding-bottom: 4px;
  white-space: nowrap;
}

.photo-thumb-lg {
  width: 90px;
  height: 90px;
  border-radius: 7px;
  object-fit: cover;
  flex-shrink: 0;
  background: #f1f5f9;
  cursor: pointer;
}

/* 小程序同款两列详情网格 */
.detail-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.detail-field {
  width: calc(50% - 3px);
  background: #f8fafc;
  padding: 8px 10px;
  border-radius: 6px;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
}

.field-label {
  font-size: 11px;
  color: #94a3b8;
  margin-bottom: 2px;
}

.field-value {
  font-size: 13.5px;
  color: #1e293b;
  font-weight: 600;
}

.font-highlight {
  color: #e67e22;
}

.text-red {
  color: #e11d48;
}

/* 备注盒子（小程序同款浅粉微橘色背景） */
.detail-remark-box {
  background: #fdf6f4;
  border-left: 3px solid #f2b8b8;
  border-radius: 5px;
  padding: 10px 12px;
}

.remark-content {
  font-size: 13px;
  color: #475569;
  line-height: 1.6;
  word-break: break-all;
  margin: 0;
}

/* 联系方式卡片 */
.contact-info-card {
  background: #fafafa;
  border: 1px solid #f1f5f9;
  border-radius: 8px;
  padding: 4px 12px;
}

.contact-line {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 0;
  border-bottom: 1px dashed #e2e8f0;
}

.contact-line:last-child {
  border-bottom: none;
}

.line-left {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.line-label {
  font-size: 11px;
  color: #94a3b8;
}

.line-val {
  font-size: 15px;
  font-weight: 700;
  letter-spacing: 0.5px;
}

.phone-highlight {
  color: #e11d48;
}

.social-highlight {
  color: #2563eb;
}

.line-actions {
  display: flex;
  gap: 6px;
}

.mini-btn {
  font-size: 11.5px;
  color: #475569;
  background: #ffffff;
  border: 1px solid #cbd5e1;
  padding: 4px 11px;
  border-radius: 15px;
  font-weight: 500;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.mini-btn:active {
  background: #f1f5f9;
}

.mini-btn.btn-call {
  background: linear-gradient(135deg, #ff5e62, #ff9966);
  color: #ffffff;
  border: none;
  box-shadow: 0 2px 5px rgba(255, 94, 98, 0.3);
}

.mini-btn.btn-call:active {
  opacity: 0.9;
}

/* UGC 维权操作区：举报与屏蔽拉黑 */
.detail-ugc-actions {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
  padding: 18px 0 15px;
}

.ugc-btn {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 13px;
  color: #888;
  padding: 4px 8px;
  cursor: pointer;
}

.ugc-text {
  font-size: 12px;
}

.ugc-split {
  color: #ddd;
  font-size: 12px;
}

/* 举报弹窗内容 */
.report-content-body {
  padding: 12px 16px;
}

.report-tip {
  font-size: 13px;
  color: #666;
  margin-bottom: 12px;
  line-height: 1.4;
}

.report-picker-trigger {
  display: flex;
  align-items: center;
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 6px;
  padding: 10px 12px;
  font-size: 14px;
  margin-bottom: 12px;
  cursor: pointer;
}

.picker-label {
  color: #94a3b8;
}

.picker-val {
  flex: 1;
  color: #1e293b;
  font-weight: 500;
}

.picker-arrow {
  color: #94a3b8;
  font-size: 11px;
}
</style>
