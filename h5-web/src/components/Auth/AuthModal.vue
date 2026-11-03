<template>
  <!-- 登录/注册弹窗：居中卡片，顶部 Tab 切换「登录 / 注册」 -->
  <van-popup
    v-model:show="visible"
    round
    :style="{ width: '82%', maxWidth: '340px' }"
    @close="handleClose"
  >
    <div class="auth-box">
      <!-- 顶部 Tab 行：登录、注册与关闭按钮 -->
      <div class="auth-tabs">
        <div class="tab-list">
          <div
            class="tab-item"
            :class="{ active: mode === 'login' }"
            @click="switchMode('login')"
          >
            登录
          </div>
          <div
            class="tab-item"
            :class="{ active: mode === 'register' }"
            @click="switchMode('register')"
          >
            注册
          </div>
        </div>
        <div class="auth-close" @click="handleClose">✕</div>
      </div>

      <!-- 表单区域 -->
      <van-form @submit="onSubmit">
        <div class="field-wrap">
          <input
            v-model="phone"
            type="tel"
            inputmode="numeric"
            maxlength="11"
            class="auth-input"
            placeholder="输入手机号"
          />
        </div>

        <!-- 注册模式：短信验证码 -->
        <div v-if="mode === 'register'" class="field-wrap">
          <input
            v-model="smsCode"
            type="tel"
            inputmode="numeric"
            maxlength="6"
            class="auth-input"
            placeholder="输入验证码"
          />
          <button
            type="button"
            class="sms-btn"
            :disabled="countingDown || !isValidPhone"
            @click.prevent="handleSendSms"
          >
            {{ countingDown ? `${count}s` : '获取验证码' }}
          </button>
        </div>

        <button
          type="submit"
          class="submit-btn"
          :disabled="loading"
        >
          {{ loading ? '处理中...' : mode === 'login' ? '登录' : '注册' }}
        </button>
      </van-form>

      <div class="privacy-agreement">
        <span class="link" @click.stop="openPrivacy">《用户隐私保护协议》</span>
      </div>
    </div>
  </van-popup>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { useRouter } from 'vue-router'
import { showToast, showSuccessToast } from 'vant'
import { useUserStore } from '@/stores/user'
import { sendSms, verifyRegister, loginByPhone } from '@/api/auth'

const router = useRouter()
const userStore = useUserStore()

const visible = computed({
  get: () => userStore.showAuthModal,
  set: (val) => {
    if (!val) userStore.closeAuthModal()
  }
})

const phone = ref('')
const smsCode = ref('')
const mode = ref('login') // 'login' | 'register'
const loading = ref(false)
const countingDown = ref(false)
const count = ref(60)
let timer = null

const isValidPhone = computed(() => /^1[3-9]\d{9}$/.test(phone.value))

watch(visible, (val) => {
  if (!val) {
    phone.value = ''
    smsCode.value = ''
    mode.value = 'login'
    loading.value = false
    clearInterval(timer)
    countingDown.value = false
  }
})

const switchMode = (target) => {
  if (mode.value === target) return
  mode.value = target
  smsCode.value = ''
}

const handleSendSms = async () => {
  if (!isValidPhone.value) {
    showToast('请输入有效的手机号')
    return
  }
  try {
    await sendSms(phone.value)
    showToast('验证码已发送，请查收短信')
    startCountdown()
  } catch (err) {
    // 错误提示由 request 拦截器统一处理
  }
}

const startCountdown = () => {
  countingDown.value = true
  count.value = 60
  timer = setInterval(() => {
    count.value--
    if (count.value <= 0) {
      clearInterval(timer)
      countingDown.value = false
    }
  }, 1000)
}

const onSubmit = async () => {
  if (!isValidPhone.value) {
    showToast('请输入有效的手机号')
    return
  }

  loading.value = true
  try {
    if (mode.value === 'register') {
      const trimmedCode = String(smsCode.value || '').trim()
      const trimmedPhone = String(phone.value || '').trim()
      if (!trimmedCode) {
        showToast('请输入短信验证码')
        return
      }
      // 验证码注册/登录
      const res = await verifyRegister(trimmedPhone, trimmedCode)
      if (res && res.user) {
        userStore.setAuth(res.user)
        showSuccessToast('登录成功')
        userStore.closeAuthModal()
      }
    } else {
      // 手机号快捷免密登录
      const res = await loginByPhone(String(phone.value || '').trim())
      if (res && res.isNewUser) {
        mode.value = 'register'
        showToast('该手机号尚未注册，请通过短信验证码完成')
      } else if (res && res.user) {
        userStore.setAuth(res.user)
        showSuccessToast('登录成功')
        userStore.closeAuthModal()
      }
    }
  } catch (err) {
    console.error('Login failed:', err)
  } finally {
    loading.value = false
  }
}

const handleClose = () => {
  userStore.closeAuthModal()
}

const openPrivacy = () => {
  userStore.closeAuthModal()
  router.push('/privacy')
}
</script>

<style scoped>
.auth-box {
  padding: 16px 18px 14px;
  background: #ffffff;
}

/* 顶部 Tab 行 */
.auth-tabs {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 14px;
}

.tab-list {
  display: flex;
  align-items: flex-end;
  gap: 18px;
}

.tab-item {
  position: relative;
  font-size: 17px;
  color: #9ca3af;
  font-weight: 500;
  padding-bottom: 7px;
  line-height: 1.2;
  cursor: pointer;
}

.tab-item.active {
  color: #1f2937;
  font-weight: 700;
}

/* 选中态下方红色短横条 */
.tab-item.active::after {
  content: '';
  position: absolute;
  left: 0;
  bottom: 0;
  width: 100%;
  height: 2.5px;
  background: #e74c3c;
  border-radius: 2px;
}

.auth-close {
  font-size: 16px;
  color: #c0c4cc;
  line-height: 1;
  padding: 2px 2px 8px;
  cursor: pointer;
}

/* 输入框：灰底无边框 */
.field-wrap {
  position: relative;
  margin-bottom: 12px;
}

.auth-input {
  box-sizing: border-box;
  display: block;
  width: 100%;
  height: 44px;
  padding: 0 13px;
  background: #f2f2f2;
  border: none;
  border-radius: 6px;
  font-size: 14px;
  color: #1f2937;
  outline: none;
}

.auth-input::placeholder {
  color: #9ca3af;
}

.auth-input:focus {
  background: #ededed;
}

/* 注册模式内嵌「获取验证码」 */
.field-wrap .auth-input {
  padding-right: 94px;
}

.sms-btn {
  position: absolute;
  right: 6px;
  top: 50%;
  transform: translateY(-50%);
  height: 30px;
  padding: 0 10px;
  font-size: 12px;
  color: #e74c3c;
  background: #ffffff;
  border: 1px solid #f3c1bb;
  border-radius: 15px;
  cursor: pointer;
}

.sms-btn:disabled {
  color: #b8bcc4;
  border-color: #e2e5ea;
}

/* 主按钮：红色实心圆角 */
.submit-btn {
  display: block;
  width: 100%;
  height: 44px;
  margin-top: 4px;
  border: none;
  border-radius: 7px;
  background: #e74c3c;
  color: #ffffff;
  font-size: 15px;
  font-weight: 600;
  letter-spacing: 2px;
  cursor: pointer;
}

.submit-btn:active {
  background: #d8402f;
}

.submit-btn:disabled {
  opacity: 0.7;
}

.privacy-agreement {
  margin-top: 11px;
  font-size: 10.5px;
  color: #b0b4bb;
  text-align: center;
  line-height: 1.5;
}

.privacy-agreement .link {
  color: #e74c3c;
  cursor: pointer;
}
</style>
