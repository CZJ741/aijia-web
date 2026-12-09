<template>
  <!-- 实名认证弹窗：仅未认证用户可进入并填写核验信息 -->
  <van-popup
    v-model:show="visible"
    round
    :style="{ width: '88%', maxWidth: '360px' }"
    @close="handleClose"
  >
    <div class="verify-box">
      <!-- 顶部标题行 -->
      <div class="modal-header">
        <span class="modal-title">实名认证</span>
        <div class="modal-close" @click="handleClose"><van-icon name="cross" size="18" /></div>
      </div>

      <!-- 未认证提示横幅 -->
      <div class="status-banner">
        <span class="status-icon"><van-icon name="edit" size="20" /></span>
        <div class="status-info">
          <div class="status-title">实名认证</div>
          <div class="status-desc">
            认证后启事点亮【已实名】标识。
          </div>
        </div>
      </div>

      <div class="form-panel">
        <div class="section-title">填写核验信息</div>

        <div class="form-item">
          <span class="form-label">姓名 <span class="required">*</span></span>
          <input
            v-model.trim="realName"
            class="form-input"
            placeholder="请输入身份证上的真实姓名"
            maxlength="15"
          />
        </div>

        <div class="form-item">
          <span class="form-label">身份证号码 <span class="required">*</span></span>
          <input
            v-model.trim="idCardNo"
            class="form-input font-num"
            placeholder="请输入18位二代身份证号码"
            maxlength="18"
          />
        </div>

        <div class="agree-box" @click="agreePrivacy = !agreePrivacy">
          <div class="checkbox" :class="{ checked: agreePrivacy }">
            <span v-if="agreePrivacy">✓</span>
          </div>
          <div class="agree-text">
            我已阅读并同意
            <span class="link" @click.stop="openPrivacy">《个人信息保护与实名授权协议》</span>
            ，授权平台对身份证信息与姓名进行合法一致性核验。
          </div>
        </div>

        <button
          class="btn-submit"
          :disabled="loading"
          @click="handleSubmit"
        >
          {{ loading ? '正在进行比对...' : '立即提交' }}
        </button>


      </div>
    </div>
  </van-popup>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { useRouter } from 'vue-router'
import { showToast, showSuccessToast, showLoadingToast, closeToast } from 'vant'
import { useUserStore } from '@/stores/user'
import { getVerificationStatus, submitVerification } from '@/api/user'

const router = useRouter()
const userStore = useUserStore()

const realName = ref('')
const idCardNo = ref('')
const agreePrivacy = ref(false)
const loading = ref(false)

const visible = computed({
  get: () => userStore.showVerifyModal,
  set: (val) => {
    if (!val) userStore.closeVerifyModal()
  }
})

const resetForm = () => {
  realName.value = ''
  idCardNo.value = ''
  agreePrivacy.value = false
  loading.value = false
}

// 兜底校验：本地缓存可能过期，服务端返回已认证时直接关闭弹窗，不展示任何认证界面
const guardVerified = async () => {
  try {
    const res = await getVerificationStatus()
    if (res.code === 0 && res.data?.isVerified) {
      userStore.closeVerifyModal()
      showToast('您已完成实名认证')
    }
  } catch (err) {
    // 状态拉取失败时不阻断填写流程，由提交接口最终裁决
  }
}

watch(visible, (val) => {
  if (val) {
    resetForm()
    guardVerified()
  }
})

const handleSubmit = async () => {
  if (!realName.value) {
    showToast('请输入真实姓名')
    return
  }
  if (!idCardNo.value || idCardNo.value.length !== 18) {
    showToast('请输入18位有效身份证号')
    return
  }
  if (!agreePrivacy.value) {
    showToast('请先同意实名授权与信息保护协议')
    return
  }

  loading.value = true
  showLoadingToast({ message: '正在权威核身比对...', forbidClick: true, duration: 0 })

  try {
    await submitVerification({
      realName: realName.value,
      idCardNo: idCardNo.value
    })
    closeToast()
    loading.value = false

    showSuccessToast({
      message: '实名认证成功！\n名下启事已点亮【已实名】标识',
      duration: 2500
    })

    // 刷新全局用户资料，并关闭弹窗
    await userStore.fetchProfile()
    userStore.closeVerifyModal()
  } catch (err) {
    closeToast()
    loading.value = false
    const errMsg = err?.response?.data?.msg || err?.message || '核验未通过，请检查姓名与证件号'
    showToast({ message: errMsg, duration: 2500 })
  }
}

const handleClose = () => {
  userStore.closeVerifyModal()
}

const openPrivacy = () => {
  userStore.closeVerifyModal()
  router.push('/privacy')
}
</script>

<style scoped>
.verify-box {
  padding: 16px 16px 20px;
  max-height: 82vh;
  overflow-y: auto;
  box-sizing: border-box;
  background: #ffffff;
}

/* 顶部标题行 */
.modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 14px;
}

.modal-title {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-main);
}

.modal-close {
  font-size: 15px;
  color: #c0c4cc;
  line-height: 1;
  padding: 2px;
  cursor: pointer;
}

/* 未认证提示横幅 */
.status-banner {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 12px;
  border-radius: 10px;
  margin-bottom: 14px;
  background: linear-gradient(135deg, #ffffff 0%, #fffcf5 100%);
  border: 1px solid #fed7aa;
}

.status-icon {
  display: flex;
  align-items: center;
  color: var(--primary-text);
  line-height: 1.1;
}

.status-info {
  flex: 1;
  min-width: 0;
}

.status-title {
  font-size: 14px;
  font-weight: 700;
  color: var(--text-main);
  margin-bottom: 3px;
}

.status-desc {
  font-size: 12px;
  color: var(--text-secondary);
  line-height: 1.5;
}

/* 表单 */
.section-title {
  font-size: 14px;
  font-weight: 700;
  color: var(--text-main);
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 1px solid #f1f5f9;
}

.form-item {
  margin-bottom: 14px;
}

.form-label {
  display: block;
  font-size: 13px;
  font-weight: 600;
  color: #374151;
  margin-bottom: 6px;
}

.required {
  color: #ef4444;
}

.form-input {
  width: 100%;
  height: 42px;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  padding: 0 12px;
  font-size: 14px;
  color: var(--text-main);
  box-sizing: border-box;
  background-color: #f8fafc;
  transition: all 0.2s;
}

.form-input:focus {
  outline: none;
  border-color: #10b981;
  background-color: #ffffff;
}

.agree-box {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  margin: 14px 0 18px;
  cursor: pointer;
}

.checkbox {
  width: 18px;
  height: 18px;
  border: 1.5px solid #cbd5e1;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  color: #ffffff;
  margin-top: 1px;
  flex-shrink: 0;
  transition: all 0.2s;
}

.checkbox.checked {
  background: #10b981;
  border-color: #10b981;
}

.agree-text {
  font-size: 12px;
  color: var(--text-secondary);
  line-height: 1.5;
}

.agree-text .link {
  color: #2563eb;
  text-decoration: underline;
}

.btn-submit {
  width: 100%;
  height: 44px;
  background: linear-gradient(135deg, #10b981 0%, #059669 100%);
  color: #ffffff;
  font-size: 15px;
  font-weight: 700;
  border: none;
  border-radius: 22px;
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
  cursor: pointer;
  transition: all 0.2s;
}

.btn-submit:disabled {
  opacity: 0.65;
  cursor: not-allowed;
}

.notice-tip {
  text-align: center;
  font-size: 12px;
  color: var(--text-secondary);
  margin-top: 10px;
}

.font-num {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}
</style>
