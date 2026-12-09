import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import { authApi } from '@/api/auth'
import { tokenStore } from '@/api/request'
import { userApi } from '@/api/user'
import type { AuthResult, User } from '@/types'

function readStoredUser(): User | null {
  try {
    const raw = localStorage.getItem('hg_user_info')
    return raw ? (JSON.parse(raw) as User) : null
  } catch {
    return null
  }
}

export const useAuthStore = defineStore('auth', () => {
  const user = ref<User | null>(readStoredUser())
  const token = ref<string | null>(tokenStore.get())

  const isLoggedIn = computed(() => Boolean(user.value && token.value))
  const isMember = computed(() => ['member', 'vip'].includes(user.value?.membershipType || ''))
  const isVip = computed(() => user.value?.membershipType === 'vip')

  function persist(result: AuthResult): void {
    token.value = result.token
    user.value = result.user
    tokenStore.set(result.token)
    localStorage.setItem('hg_user_info', JSON.stringify(result.user))
  }

  function clear(): void {
    token.value = null
    user.value = null
    tokenStore.clear()
    localStorage.removeItem('hg_user_info')
  }

  async function loginWithPassword(phone: string, password: string): Promise<AuthResult> {
    const result = await authApi.passwordLogin({ phone, password })
    persist(result)
    return result
  }

  async function register(phone: string, code: string): Promise<AuthResult> {
    const result = await authApi.verifyRegister({ phone, code })
    persist(result)
    return result
  }

  async function resetPassword(phone: string, code: string, password: string): Promise<void> {
    await authApi.resetPassword({ phone, code, password })
  }

  async function logout(): Promise<void> {
    try {
      await authApi.logout()
    } finally {
      clear()
    }
  }

  /** 支付成功后刷新会员身份，保持登录态与界面同步 */
  async function refreshUser(): Promise<void> {
    if (!isLoggedIn.value) return
    const profile = await userApi.profile()
    user.value = profile.user
    localStorage.setItem('hg_user_info', JSON.stringify(profile.user))
  }

  return {
    user,
    token,
    isLoggedIn,
    isMember,
    isVip,
    persist,
    clear,
    loginWithPassword,
    register,
    resetPassword,
    logout,
    refreshUser,
  }
})
