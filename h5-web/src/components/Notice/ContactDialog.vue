<template>
  <van-dialog
    v-model:show="visible"
    :title="contactInfo ? '联系方式' : '查看联系方式确认'"
    :show-cancel-button="!contactInfo"
    :cancel-button-text="'取消'"
    :confirm-button-text="contactInfo ? '关闭' : '确认查看并扣减配额'"
    @confirm="handleConfirm"
    @cancel="handleCancel"
  >
    <div class="contact-dialog-body">
      <!-- 已经成功扣除并获取联系方式 -->
      <div v-if="contactInfo" class="result-box">
        <div class="phone-display">
          <span class="phone-number">{{ contactInfo.phone || '暂无手机号' }}</span>
          <van-button
            v-if="contactInfo.phone"
            size="mini"
            type="primary"
            round
            class="copy-btn"
            @click="handleCopy(contactInfo.phone)"
          >
            复制号码
          </van-button>
          <a
            v-if="contactInfo.phone"
            :href="`tel:${contactInfo.phone}`"
            class="call-link"
          >
            <van-button size="mini" round plain type="success">直接拨打</van-button>
          </a>
        </div>

        <div v-if="contactInfo.wechat" class="wechat-row">
          <span>微信号: <strong>{{ contactInfo.wechat }}</strong></span>
          <van-button
            size="mini"
            type="default"
            round
            @click="handleCopy(contactInfo.wechat)"
          >
            复制微信
          </van-button>
        </div>

        <div class="tip-text">联系时请说明来自红娘相亲平台，礼貌沟通~</div>
      </div>

      <!-- 未查看前：扣减配额说明 -->
      <div v-else class="confirm-box">
        <p class="desc">
          查看该嘉宾联系方式将扣减 <strong>1</strong> 次查看配额。
        </p>
        <div class="quota-info">
          当前今日剩余配额:
          <span class="quota-count">{{ userStore.quota.remaining }}</span> 次
        </div>
        <p v-if="userStore.quota.remaining <= 0" class="warning-text">
          您的配额已用完，请先开通会员以获取更多查看次数！
        </p>
      </div>
    </div>
  </van-dialog>
</template>

<script setup>
import { ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { showToast, showSuccessToast } from 'vant'
import { useUserStore } from '@/stores/user'
import { viewPhone } from '@/api/notice'

const props = defineProps({
  show: {
    type: Boolean,
    default: false
  },
  notice: {
    type: Object,
    default: null
  }
})

const emit = defineEmits(['update:show', 'success'])

const router = useRouter()
const userStore = useUserStore()
const visible = ref(props.show)
const contactInfo = ref(null)

watch(
  () => props.show,
  (val) => {
    visible.value = val
    if (val) {
      contactInfo.value = null
    }
  }
)

const handleConfirm = async () => {
  if (contactInfo.value) {
    emit('update:show', false)
    return
  }

  if (!userStore.isLoggedIn) {
    emit('update:show', false)
    userStore.openAuthModal()
    return
  }

  if (userStore.quota.remaining <= 0) {
    emit('update:show', false)
    showToast('配额已耗尽，前往开通会员')
    router.push('/my')
    return
  }

  try {
    const res = await viewPhone(props.notice.id)
    if (res) {
      contactInfo.value = {
        phone: res.phone || res.contact_phone,
        wechat: res.socialAccount || res.social_account || res.wechat || res.wechat_id
      }
      userStore.decrementQuota()
      emit('success', { noticeId: props.notice.id, contact: contactInfo.value })
    }
  } catch (err) {
    // 错误在 request 拦截中提示
  }
}

const handleCancel = () => {
  emit('update:show', false)
}

const handleCopy = (text) => {
  if (!text) return
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard
      .writeText(text)
      .then(() => showSuccessToast('已复制到剪贴板'))
      .catch(() => showToast('复制失败，请长按手动复制'))
  } else {
    showToast('请手动复制号码')
  }
}
</script>

<style scoped>
.contact-dialog-body {
  padding: 16px 20px 8px;
}

.confirm-box .desc {
  font-size: 14px;
  color: var(--text-main);
  line-height: 1.5;
  margin-bottom: 12px;
}

.confirm-box .desc strong {
  color: var(--primary-color);
}

.quota-info {
  background: #f7f8fa;
  padding: 8px 12px;
  border-radius: 6px;
  font-size: 13px;
  color: var(--text-regular);
}

.quota-count {
  color: var(--primary-color);
  font-weight: 700;
  font-size: 16px;
}

.warning-text {
  margin-top: 10px;
  color: #ee0a24;
  font-size: 12px;
}

.result-box {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.phone-display {
  display: flex;
  align-items: center;
  gap: 8px;
}

.phone-number {
  font-size: 18px;
  font-weight: 700;
  color: var(--primary-color);
  letter-spacing: 0.5px;
}

.copy-btn {
  background: var(--primary-gradient);
  border: none;
}

.wechat-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: #f7f8fa;
  padding: 8px 12px;
  border-radius: 6px;
  font-size: 13px;
}

.tip-text {
  font-size: 11px;
  color: var(--text-secondary);
  line-height: 1.4;
  margin-top: 4px;
}
</style>
