import { defineStore } from 'pinia'
import { ref } from 'vue'
import { bus, Events } from '@/utils/bus'
import type { ToastKind } from '@/types'

export interface ToastItem {
  id: number
  message: string
  type: ToastKind
}

let toastSeq = 0
let busBound = false

export const useUiStore = defineStore('ui', () => {
  const theme = ref<'light' | 'dark'>(
    (localStorage.getItem('hg_theme') as 'light' | 'dark') || 'light',
  )
  const toasts = ref<ToastItem[]>([])
  const authModalOpen = ref(false)
  const authIntent = ref<'login' | 'register' | 'reset'>('login')
  const commandOpen = ref(false)
  const reportTarget = ref<number | null>(null)

  function applyTheme(): void {
    document.documentElement.setAttribute('data-theme', theme.value)
    const meta = document.querySelector('meta[name="theme-color"]')
    if (meta) meta.setAttribute('content', theme.value === 'dark' ? '#151B30' : '#F7F5F1')
  }

  function setTheme(next: 'light' | 'dark'): void {
    theme.value = next
    localStorage.setItem('hg_theme', next)
    applyTheme()
  }

  function toggleTheme(): void {
    setTheme(theme.value === 'light' ? 'dark' : 'light')
  }

  applyTheme()

  function dismissToast(id: number): void {
    toasts.value = toasts.value.filter((item) => item.id !== id)
  }

  /** Toast 可堆叠，从顶部滑入，自动消失 */
  function toast(message: string, type: ToastKind = 'info', duration = 3200): number {
    const id = ++toastSeq
    toasts.value.push({ id, message, type })
    window.setTimeout(() => dismissToast(id), duration)
    return id
  }

  const success = (message: string) => toast(message, 'success')
  const error = (message: string) => toast(message, 'error')
  const info = (message: string) => toast(message, 'info')

  function openAuth(intent: 'login' | 'register' | 'reset' = 'login'): void {
    authIntent.value = intent
    authModalOpen.value = true
    commandOpen.value = false
  }

  function closeAuth(): void {
    authModalOpen.value = false
  }

  function openCommand(): void {
    commandOpen.value = true
  }

  function closeCommand(): void {
    commandOpen.value = false
  }

  function openReport(noticeId: number): void {
    reportTarget.value = noticeId
  }

  function closeReport(): void {
    reportTarget.value = null
  }

  /** 绑定跨层事件：网络层不直接依赖 store，彻底避免循环引用 */
  function bindBus(): void {
    if (busBound) return
    busBound = true
    bus.on<{ message: string; type?: ToastKind }>(Events.Toast, (payload) => {
      toast(payload.message, payload.type || 'error')
    })
    bus.on<{ intent?: 'login' | 'register' | 'reset' } | undefined>(
      Events.AuthRequired,
      (payload) => openAuth(payload?.intent || 'login'),
    )
    bus.on(Events.CommandPalette, () => openCommand())
  }

  return {
    theme,
    toasts,
    authModalOpen,
    authIntent,
    commandOpen,
    reportTarget,
    setTheme,
    toggleTheme,
    toast,
    success,
    error,
    info,
    dismissToast,
    openAuth,
    closeAuth,
    openCommand,
    closeCommand,
    openReport,
    closeReport,
    bindBus,
  }
})
