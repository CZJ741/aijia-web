<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ShieldCheck, ArrowLeft, Check, Clock3, BadgeCheck, LockKeyhole } from 'lucide-vue-next'
import { useUserStore } from '@/stores/user'
import { useAuthStore } from '@/stores/auth'
import { useUiStore } from '@/stores/ui'
import BaseButton from '@/components/base/BaseButton.vue'
import BaseInput from '@/components/base/BaseInput.vue'

const router = useRouter()
const userStore = useUserStore()
const auth = useAuthStore()
const ui = useUiStore()

const realName = ref('')
const idCardNo = ref('')
const errors = reactive({ realName: '', idCardNo: '' })
const submitting = ref(false)
const verifying = ref(false)

const verified = computed(() => Boolean(auth.user?.isVerified || userStore.verification?.isVerified))
const maskedId = computed(() => {
  const value = idCardNo.value.replace(/\s/g, '')
  if (value.length < 8) return ''
  return `${value.slice(0, 4)}${'*'.repeat(Math.max(0, value.length - 8))}${value.slice(-4)}`
})

function submit(): void {
  errors.realName = realName.value.trim().length >= 2 ? '' : '请输入真实姓名'
  const value = idCardNo.value.replace(/\s/g, '').toUpperCase()
  errors.idCardNo = /^\d{17}[\dX]$/.test(value) ? '' : '请输入 18 位有效身份证号码'
  if (errors.realName || errors.idCardNo) return

  verifying.value = true
  submitting.value = true
  // 短暂核验态，让状态过渡有节奏；接口本身即时返回结果
  window.setTimeout(async () => {
    try {
      await userStore.submitVerification(realName.value.trim(), value)
      await auth.refreshUser()
      ui.success('实名认证成功')
    } catch {
      // 统一提示
    } finally {
      verifying.value = false
      submitting.value = false
    }
  }, 900)
}

onMounted(() => {
  void userStore.fetchVerification().catch(() => undefined)
})
</script>

<template>
  <div class="page-container pb-10">
    <button class="mb-6 flex items-center gap-2 text-sm text-content-muted hover:text-accent" @click="router.back()">
      <ArrowLeft class="h-4 w-4" />返回个人中心
    </button>

    <div class="mx-auto max-w-2xl">
      <header class="mb-8">
        <p class="flex items-center gap-2 text-xs uppercase tracking-widest2 text-gold-600">
          <ShieldCheck class="h-3.5 w-3.5" /> IDENTITY VERIFICATION
        </p>
        <h1 class="mt-3 font-serif text-3xl font-semibold tracking-wide">实名认证</h1>
        <p class="mt-2 text-sm leading-relaxed text-content-muted">
          我们通过二要素核验确认身份。证件信息仅保存哈希与掩码，不会公开展示。
        </p>
      </header>

      <!-- 核验中 / 已完成 -->
      <div v-if="verifying || verified" class="card-surface overflow-hidden">
        <div class="flex flex-col items-center bg-gradient-to-b from-success/5 to-transparent px-6 py-12 text-center">
          <div class="relative flex h-20 w-20 items-center justify-center rounded-full bg-success/12 text-success">
            <span v-if="verifying" class="absolute inset-0 animate-pulse-ring rounded-full bg-success/30" />
            <BadgeCheck v-if="verified" class="h-10 w-10" />
            <Clock3 v-else class="h-9 w-9 animate-pulse" />
          </div>
          <h2 class="mt-6 font-serif text-2xl font-semibold">{{ verified ? '认证已通过' : '正在核验身份…' }}</h2>
          <p class="mt-2 max-w-md text-sm text-content-muted">
            {{ verified ? '您的实名信息已核验通过，可信度标识将在启事中展示。' : '正在与权威数据源比对，请稍候。' }}
          </p>

          <div v-if="verified" class="mt-6 w-full max-w-md space-y-3 text-left">
            <div class="flex items-center justify-between rounded-sm bg-surface-2 px-4 py-3 text-sm">
              <span class="text-content-muted">核验姓名</span>
              <span class="font-medium text-content">{{ auth.user?.idCardNameMasked }}</span>
            </div>
            <div class="flex items-center justify-between rounded-sm bg-surface-2 px-4 py-3 text-sm">
              <span class="text-content-muted">证件号码</span>
              <span class="font-medium text-content">{{ auth.user?.idCardNoMasked }}</span>
            </div>
          </div>

          <BaseButton v-if="verified" class="mt-8" @click="router.push('/me')">返回个人中心</BaseButton>
        </div>

        <div class="border-t border-line px-8 py-6">
          <p class="mb-5 text-sm font-medium text-content">认证进度</p>
          <ol class="space-y-4">
            <li v-for="(step, index) in [
              { title: '提交身份信息', desc: '姓名与证件号已加密传输' },
              { title: '二要素比对', desc: '与权威数据源核验一致性' },
              { title: '一证一号查重', desc: '确保同一证件仅认证一个账号' },
              { title: '设置可信标识', desc: '在启事中展示实名徽章' },
            ]" :key="step.title" class="flex gap-4">
              <div class="flex flex-col items-center">
                <span class="flex h-7 w-7 items-center justify-center rounded-full text-xs font-semibold"
                  :class="verified || index === 0 ? 'bg-success text-white' : 'bg-surface-3 text-content-subtle'">
                  <Check v-if="verified || index === 0" class="h-4 w-4" />
                  <template v-else>{{ index + 1 }}</template>
                </span>
                <span v-if="index < 3" class="my-1 h-6 w-px bg-line" />
              </div>
              <div class="pb-2">
                <p class="text-sm font-medium text-content">{{ step.title }}</p>
                <p class="mt-0.5 text-xs text-content-muted">{{ step.desc }}</p>
              </div>
            </li>
          </ol>
        </div>
      </div>

      <!-- 认证表单 -->
      <form v-else class="card-surface p-6 sm:p-8" @submit.prevent="submit">
        <BaseInput v-model="realName" label="真实姓名" placeholder="与身份证保持一致" :error="errors.realName" />
        <div class="mt-4">
          <BaseInput v-model="idCardNo" label="身份证号码" placeholder="18 位身份证号码" :error="errors.idCardNo" :maxlength="18" />
          <div v-if="maskedId" class="mt-3 rounded-sm bg-surface-2 px-4 py-3">
            <p class="text-xs text-content-subtle">掩码预览</p>
            <p class="mt-1 font-mono text-sm tracking-wider text-content-muted">{{ maskedId }}</p>
          </div>
        </div>

        <div class="mt-6 flex items-start gap-2 rounded-sm bg-rouge-50 p-4 text-xs leading-relaxed text-content-muted dark:bg-rouge-800/40">
          <LockKeyhole class="mt-0.5 h-4 w-4 shrink-0 text-brand" />
          我们采用哈希存储与脱敏展示。认证信息仅用于身份核验，不会用于任何其他用途。
        </div>

        <BaseButton type="submit" size="lg" block class="mt-7" :loading="submitting">提交认证</BaseButton>
      </form>
    </div>
  </div>
</template>
