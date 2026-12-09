<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { onClickOutside, useWindowScroll } from '@vueuse/core'
import {
  Search,
  Moon,
  Sun,
  ChevronDown,
  LogOut,
  ShieldCheck,
  Heart,
  Crown,
  Compass,
  PlusCircle,
  Menu,
  X,
} from 'lucide-vue-next'
import { useAuthStore } from '@/stores/auth'
import { useUiStore } from '@/stores/ui'
import { useUserStore } from '@/stores/user'
import { requireAuth } from '@/composables/useAuthGuard'
import BaseAvatar from '@/components/base/BaseAvatar.vue'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const ui = useUiStore()
const userStore = useUserStore()
const { y } = useWindowScroll()

const condensed = computed(() => y.value > 24)
const menuOpen = ref(false)
const mobileOpen = ref(false)
const menuRef = ref<HTMLElement | null>(null)
onClickOutside(menuRef, () => (menuOpen.value = false))

const navItems = [
  { label: '发现', path: '/', icon: Compass, auth: false },
  { label: '我的心动', path: '/wishes', icon: Heart, auth: true },
  { label: '发布启事', path: '/publish', icon: PlusCircle, auth: true },
  { label: '会员权益', path: '/membership', icon: Crown, auth: false },
]

function isActive(path: string): boolean {
  return path === '/' ? route.path === '/' : route.path.startsWith(path)
}

function navigate(path: string, needsAuth: boolean): void {
  if (needsAuth && !requireAuth()) return
  menuOpen.value = false
  mobileOpen.value = false
  void router.push(path)
}

async function logout(): Promise<void> {
  await auth.logout()
  userStore.clear()
  menuOpen.value = false
  ui.success('已安全退出')
  await router.push('/')
}
</script>

<template>
  <header
    class="glass-panel fixed inset-x-0 top-0 z-50 border-x-0 border-t-0 transition-all duration-base ease-silk"
    :class="condensed ? 'py-2 shadow-near' : 'py-4'"
  >
    <div class="page-container flex items-center justify-between gap-4">
      <!-- 品牌标识：官方 Logo（透明底，深色模式下轻微提亮以维持对比） -->
      <button class="group flex items-center" aria-label="返回首页" @click="navigate('/', false)">
        <img
          src="/logo.png"
          alt="爱家婚恋"
          class="brand-logo h-11 w-auto object-contain transition-transform duration-base ease-silk group-hover:scale-[1.03]"
        />
      </button>

      <!-- 桌面导航 -->
      <nav class="hidden items-center gap-8 lg:flex" aria-label="主导航">
        <button
          v-for="item in navItems"
          :key="item.path"
          class="nav-link relative py-2 text-sm font-medium transition-colors duration-base"
          :class="isActive(item.path) ? 'text-brand' : 'text-content-muted hover:text-content'"
          @click="navigate(item.path, item.auth)"
        >
          {{ item.label }}
          <span
            class="nav-underline absolute -bottom-0.5 left-0 h-0.5 rounded-full bg-brand"
            :class="isActive(item.path) ? 'w-full !bg-accent' : 'w-0'"
          />
        </button>
      </nav>

      <!-- 右侧操作 -->
      <div class="flex items-center gap-2 sm:gap-3">
        <button
          class="hidden items-center gap-2 rounded-sm border border-line bg-surface/60 px-3 py-2 text-sm text-content-subtle transition-all duration-base hover:border-gold-300 hover:text-content sm:flex"
          aria-label="打开搜索"
          @click="ui.openCommand()"
        >
          <Search class="h-4 w-4" />
          <span class="hidden xl:inline">搜索</span>
          <kbd class="hidden rounded border border-line px-1.5 py-0.5 font-sans text-[10px] xl:inline">⌘K</kbd>
        </button>

        <button
          class="rounded-full p-2 text-content-muted transition-colors hover:bg-surface-3 hover:text-content"
          :aria-label="ui.theme === 'light' ? '切换深色模式' : '切换浅色模式'"
          @click="ui.toggleTheme()"
        >
          <Sun v-if="ui.theme === 'dark'" class="h-[18px] w-[18px]" />
          <Moon v-else class="h-[18px] w-[18px]" />
        </button>

        <button
          class="rounded-full p-2 text-content-muted sm:hidden"
          aria-label="打开菜单"
          @click="mobileOpen = !mobileOpen"
        >
          <X v-if="mobileOpen" class="h-5 w-5" />
          <Menu v-else class="h-5 w-5" />
        </button>

        <!-- 已登录：头像下拉 -->
        <div v-if="auth.isLoggedIn" ref="menuRef" class="relative hidden sm:block">
          <button
            class="flex items-center gap-2 rounded-full border border-line bg-surface/70 py-1 pl-1 pr-2 transition-colors hover:border-gold-300"
            @click="menuOpen = !menuOpen"
          >
            <BaseAvatar :name="auth.user?.name || '我'" :size="30" />
            <span class="max-w-24 truncate text-sm text-content">{{ auth.user?.name }}</span>
            <ChevronDown class="h-3.5 w-3.5 text-content-subtle" />
          </button>
          <Transition name="pop">
            <div
              v-if="menuOpen"
              class="glass-panel absolute right-0 top-full mt-2 w-52 rounded-md p-2 shadow-far"
            >
              <button class="menu-item" @click="navigate('/me', true)">
                <ShieldCheck class="h-4 w-4" /> 个人中心
              </button>
              <button class="menu-item" @click="navigate('/verify', true)">
                <ShieldCheck class="h-4 w-4" /> 实名认证
              </button>
              <button class="menu-item" @click="navigate('/membership', false)">
                <Crown class="h-4 w-4" /> 会员权益
              </button>
              <div class="my-1 h-px bg-line" />
              <button class="menu-item text-danger" @click="logout">
                <LogOut class="h-4 w-4" /> 退出登录
              </button>
            </div>
          </Transition>
        </div>

        <BaseButton v-else class="hidden sm:inline-flex" size="sm" @click="ui.openAuth('login')">
          登录 / 注册
        </BaseButton>
      </div>
    </div>

    <!-- 移动端展开菜单 -->
    <Transition name="pop">
      <nav
        v-if="mobileOpen"
        class="page-container mt-3 flex flex-col gap-1 border-t border-line pt-3 lg:hidden"
      >
        <button
          v-for="item in navItems"
          :key="item.path"
          class="flex items-center gap-3 rounded-sm px-3 py-3 text-left text-sm text-content-muted hover:bg-surface-3"
          @click="navigate(item.path, item.auth)"
        >
          <component :is="item.icon" class="h-4 w-4" />
          {{ item.label }}
        </button>
        <button
          class="flex items-center gap-3 rounded-sm px-3 py-3 text-left text-sm text-content-muted"
          @click="ui.openCommand(); mobileOpen = false"
        >
          <Search class="h-4 w-4" /> 搜索与跳转
        </button>
      </nav>
    </Transition>
  </header>
</template>

<style scoped>
/* Logo 自带深酒红文字，深色模式下提亮以免沉入背景 */
[data-theme='dark'] .brand-logo {
  filter: brightness(1.45) saturate(0.95);
}

.nav-underline {
  transition: width var(--dur-base) var(--ease-silk);
}

.nav-link:hover .nav-underline {
  width: 100%;
}

.menu-item {
  display: flex;
  width: 100%;
  align-items: center;
  gap: 10px;
  border-radius: var(--r-xs);
  padding: 9px 12px;
  font-size: var(--fs-sm);
  color: rgb(var(--text-2));
  transition: background-color var(--dur-micro) var(--ease-silk);
}

.menu-item:hover {
  background: rgb(var(--surface-3));
}
</style>
