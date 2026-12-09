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
            v-if="mode !== 'reset'"
            class="tab-item"
            :class="{ active: mode === 'login' }"
            @click="switchMode('login')"
          >
            登录
          </div>
          <div
            v-if="mode !== 'reset'"
            class="tab-item"
            :class="{ active: mode === 'register' }"
            @click="switchMode('register')"
          >
            注册
          </div>
          <span v-else class="tab-item active">找回密码</span>
        </div>
        <div class="auth-close" @click="handleClose"><van-icon name="cross" size="18" /></div>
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

        <!-- 注册用短信验证码；登录用密码 -->
        <div v-if="mode === 'register' || mode === 'reset'" class="field-wrap">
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
        <div v-else class="field-wrap">
          <input
            v-model="password"
            type="password"
            maxlength="32"
            class="auth-input"
            placeholder="输入密码"
            autocomplete="current-password"
          />
        </div>

        <!-- 找回密码：设置新密码 -->
        <div v-if="mode === 'reset'" class="field-wrap">
          <input
            v-model="newPassword"
            type="password"
            maxlength="32"
            class="auth-input"
            placeholder="设置新密码（5～32 位）"
            autocomplete="new-password"
          />
        </div>

        <button
          type="submit"
          class="submit-btn"
          :disabled="loading"
        >
          {{ loading ? '处理中...' : submitText }}
        </button>
      </van-form>

      <div class="extra-links">
        <span v-if="mode === 'login'" class="link" @click="switchMode('reset')">忘记密码</span>
        <span v-else-if="mode === 'reset'" class="link" @click="switchMode('login')">返回登录</span>
      </div>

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
import { sendSms, verifyRegister, passwordLogin, resetPassword } from '@/api/auth'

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
const password = ref('')
const newPassword = ref('')
const mode = ref('login') // 'login' | 'register' | 'reset'
const loading = ref(false)
const countingDown = ref(false)
const count = ref(60)
let timer = null

const isValidPhone = computed(() => /^1[3-9]\d{9}$/.test(phone.value))

const submitText = computed(() => {
  if (mode.value === 'register') return '注册'
  if (mode.value === 'reset') return '重置密码'
  return '登录'
})

const smsScene = computed(() => (mode.value === 'reset' ? 'reset_password' : mode.value))

watch(visible, (val) => {
  if (!val) {
    phone.value = ''
    smsCode.value = ''
    password.value = ''
    newPassword.value = ''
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
  password.value = ''
  newPassword.value = ''
  clearInterval(timer)
  countingDown.value = false
}

const handleSendSms = async () => {
  if (!isValidPhone.value) {
    showToast('请输入有效的手机号')
    return
  }
  try {
    await sendSms(phone.value, smsScene.value)
    showToast('验证码已发送，请查收短信')
    startCountdown()
  } catch (err) {
    // 登录场景下手机号尚未注册：引导到注册
    const msg = (err && err.response && err.response.data && err.response.data.msg) || (err && err.message) || ''
    if (mode.value === 'login' && msg.includes('还未注册')) {
      switchMode('register')
    }
    // 其余错误提示由 request 拦截器统一处理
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
  const trimmedPhone = String(phone.value || '').trim()
  const trimmedCode = String(smsCode.value || '').trim()
  const trimmedPassword = String(password.value || '')
  const trimmedNewPassword = String(newPassword.value || '')

  if (mode.value === 'register' && !trimmedCode) {
    showToast('请输入短信验证码')
    return
  }
  if (mode.value === 'login' && !trimmedPassword) {
    showToast('请输入密码')
    return
  }
  if (mode.value === 'reset') {
    if (!trimmedCode) {
      showToast('请输入短信验证码')
      return
    }
    if (trimmedNewPassword.length < 5 || trimmedNewPassword.length > 32) {
      showToast('密码长度需为 5～32 位')
      return
    }
  }

  loading.value = true
  try {
    if (mode.value === 'reset') {
      await resetPassword(trimmedPhone, trimmedCode, trimmedNewPassword)
      showSuccessToast('密码已重置，请用新密码登录')
      switchMode('login')
      return
    }

    let res
    if (mode.value === 'register') {
      res = await verifyRegister(trimmedPhone, trimmedCode)
    } else {
      res = await passwordLogin(trimmedPhone, trimmedPassword)
    }
    if (res && res.user && res.token) {
      userStore.setAuth(res.user, res.token)
      if (mode.value === 'register') {
        showSuccessToast('注册成功，默认密码 11111')
      } else {
        showSuccessToast('登录成功')
      }
      userStore.closeAuthModal()
    }
  } catch (err) {
    // 登录时提示未注册：切换至注册
    const msg = (err && err.response && err.response.data && err.response.data.msg) || (err && err.message) || ''
    if (mode.value === 'login' && msg.includes('还未注册')) {
      switchMode('register')
    }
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
  color: var(--text-secondary);
  font-weight: 500;
  padding-bottom: 7px;
  line-height: 1.2;
  cursor: pointer;
}

.tab-item.active {
  color: var(--text-main);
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
  font-size: 15px;
  color: var(--text-main);
  outline: none;
}

.auth-input::placeholder {
  color: var(--text-secondary);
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
  color: var(--primary-text);
  background: #ffffff;
  border: 1px solid #efc8c1;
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

.extra-links {
  display: flex;
  justify-content: flex-end;
  margin-top: 9px;
  font-size: 12.5px;
}

.extra-links .link {
  color: var(--text-secondary);
  cursor: pointer;
}

.privacy-agreement {
  margin-top: 11px;
  font-size: 12px;
  color: var(--text-secondary);
  text-align: center;
  line-height: 1.5;
}

.privacy-agreement .link {
  color: var(--primary-text);
  cursor: pointer;
}
</style>
