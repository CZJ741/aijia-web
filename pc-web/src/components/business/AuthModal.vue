<script setup lang="ts">
import { computed, onBeforeUnmount, reactive, ref, watch } from 'vue'
import { authApi, type SmsType } from '@/api/auth'
import { useAuthStore } from '@/stores/auth'
import { useUiStore } from '@/stores/ui'
import BaseModal from '@/components/base/BaseModal.vue'
import BaseInput from '@/components/base/BaseInput.vue'
import BaseButton from '@/components/base/BaseButton.vue'

const ui = useUiStore()
const auth = useAuthStore()
const mode = ref<'login' | 'register' | 'reset'>('login')
const loading = ref(false)
const codeLoading = ref(false)
const countdown = ref(0)
let timer: number | null = null

const form = reactive({ phone: '', code: '', password: '' })
const errors = reactive({ phone: '', code: '', password: '' })

const titles = { login: '欢迎回来', register: '创建账户', reset: '重设密码' }
const title = computed(() => titles[mode.value])

watch(
  () => ui.authIntent,
  (value) => {
    mode.value = value
    errors.phone = errors.code = errors.password = ''
  },
)

watch(
  () => ui.authModalOpen,
  (open) => {
    if (open) mode.value = ui.authIntent
  },
)

function validate(needPassword: boolean, needCode: boolean): boolean {
  errors.phone = /^1[3-9]\d{9}$/.test(form.phone) ? '' : '请输入正确的 11 位手机号'
  errors.code = needCode && !/^\d{4,8}$/.test(form.code) ? '请输入短信验证码' : ''
  errors.password =
    needPassword && (form.password.length < 5 || form.password.length > 32)
      ? '密码长度需为 5~32 位'
      : ''
  return !errors.phone && !errors.code && !errors.password
}

async function sendCode(): Promise<void> {
  if (countdown.value > 0) return
  if (!/^1[3-9]\d{9}$/.test(form.phone)) {
    errors.phone = '请先输入正确的手机号'
    return
  }
  const type: SmsType =
    mode.value === 'register' ? 'register' : mode.value === 'reset' ? 'reset_password' : 'login'
  codeLoading.value = true
  try {
    await authApi.sendSms({ phone: form.phone, type })
    ui.success('验证码已发送')
    countdown.value = 60
    timer = window.setInterval(() => {
      countdown.value -= 1
      if (countdown.value <= 0 && timer !== null) {
        window.clearInterval(timer)
        timer = null
      }
    }, 1000)
  } catch {
    // 统一由请求层提示
  } finally {
    codeLoading.value = false
  }
}

async function submit(): Promise<void> {
  const needPassword = mode.value !== 'register'
  const needCode = mode.value !== 'login'
  if (!validate(needPassword, needCode)) return

  loading.value = true
  try {
    if (mode.value === 'login') {
      await auth.loginWithPassword(form.phone, form.password)
      ui.success('欢迎回来')
    } else if (mode.value === 'register') {
      const result = await auth.register(form.phone, form.code)
      ui.success(result.isNewUser ? '注册成功，欢迎加入' : '登录成功')
    } else {
      await auth.resetPassword(form.phone, form.code, form.password)
      ui.success('密码已重置，请重新登录')
      mode.value = 'login'
      form.code = ''
      form.password = ''
    }
    ui.closeAuth()
  } catch {
    // 错误文案由请求层统一 Toast
  } finally {
    loading.value = false
  }
}

onBeforeUnmount(() => {
  if (timer !== null) window.clearInterval(timer)
})
</script>

<template>
  <BaseModal
    :model-value="ui.authModalOpen"
    :title="title"
    width="440px"
    @update:model-value="ui.closeAuth()"
  >
    <p class="-mt-2 mb-6 text-sm leading-relaxed text-content-muted">
      {{ mode === 'login' ? '每一次认真相遇，都从一次坦诚的开始。' : '请填写手机号，我们会发送验证码确认您的身份。' }}
    </p>

    <form class="flex flex-col gap-1" @submit.prevent="submit">
      <BaseInput
        v-model="form.phone"
        label="手机号"
        type="tel"
        autocomplete="tel"
        placeholder="请输入手机号"
        :error="errors.phone"
        :maxlength="11"
      />

      <div v-if="mode !== 'login'" class="flex items-end gap-3">
        <div class="flex-1">
          <BaseInput
            v-model="form.code"
            label="验证码"
            type="text"
            inputmode="numeric"
            placeholder="6 位数字"
            :error="errors.code"
            :maxlength="6"
          />
        </div>
        <BaseButton
          variant="ghost"
          class="mb-[1px] shrink-0"
          :loading="codeLoading"
          :disabled="countdown > 0"
          @click="sendCode"
        >
          {{ countdown > 0 ? `${countdown}s 后重发` : '获取验证码' }}
        </BaseButton>
      </div>

      <BaseInput
        v-if="mode !== 'register'"
        v-model="form.password"
        label="密码"
        type="password"
        :autocomplete="mode === 'login' ? 'current-password' : 'new-password'"
        placeholder="5~32 位密码"
        :error="errors.password"
        :maxlength="32"
        @enter="submit"
      />

      <BaseButton type="submit" size="lg" block class="mt-6" :loading="loading">
        {{ mode === 'login' ? '登录' : mode === 'register' ? '注册并登录' : '确认重置' }}
      </BaseButton>
    </form>

    <div class="mt-5 flex items-center justify-between text-sm">
      <button
        v-if="mode === 'login'"
        class="text-content-muted transition-colors hover:text-accent"
        @click="ui.openAuth('reset')"
      >
        忘记密码？
      </button>
      <span v-else></span>
      <button class="font-medium text-brand transition-colors hover:text-accent" @click="ui.openAuth(mode === 'register' ? 'login' : 'register')">
        {{ mode === 'register' ? '已有账号，去登录' : '还没有账号？立即注册' }}
      </button>
    </div>

    <p class="mt-6 border-t border-line pt-4 text-center text-xs leading-relaxed text-content-subtle">
      登录即表示同意平台的服务条款与隐私政策。我们不会公开您的联系方式。
    </p>
  </BaseModal>
</template>
