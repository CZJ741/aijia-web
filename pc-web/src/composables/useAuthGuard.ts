import { bus, Events } from '@/utils/bus'
import { useAuthStore } from '@/stores/auth'

/** 统一登录守卫：未登录时打开登录浮层，返回 false 阻止后续动作 */
export function requireAuth(intent: 'login' | 'register' | 'reset' = 'login'): boolean {
  const auth = useAuthStore()
  if (auth.isLoggedIn) return true
  bus.emit(Events.AuthRequired, { intent })
  return false
}
