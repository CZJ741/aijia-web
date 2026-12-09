<script setup lang="ts">
import { watch } from 'vue'
import { useRouter } from 'vue-router'
import { useUiStore } from '@/stores/ui'
import { useAuthStore } from '@/stores/auth'
import { useUserStore } from '@/stores/user'
import { bus, Events } from '@/utils/bus'
import BaseToastHost from '@/components/base/BaseToastHost.vue'
import AppHeader from '@/components/layout/AppHeader.vue'
import AppFooter from '@/components/layout/AppFooter.vue'
import MobileTabBar from '@/components/layout/MobileTabBar.vue'
import CommandPalette from '@/components/layout/CommandPalette.vue'
import AuthModal from '@/components/business/AuthModal.vue'
import ReportModal from '@/components/business/ReportModal.vue'

const ui = useUiStore()
const auth = useAuthStore()
const userStore = useUserStore()
const router = useRouter()

ui.bindBus()

bus.on(Events.Unauthorized, () => {
  userStore.clear()
  void router.replace('/')
})

// 登录态变化时同步用户域数据；失败静默，由请求层统一提示
watch(
  () => auth.isLoggedIn,
  async (loggedIn) => {
    if (loggedIn) {
      await Promise.allSettled([userStore.fetchProfile(), userStore.fetchWishIds()])
    } else {
      userStore.clear()
    }
  },
  { immediate: true },
)
</script>

<template>
  <BaseToastHost />
  <AppHeader />

  <main class="min-h-[60vh] pt-20 md:pt-24">
    <RouterView v-slot="{ Component, route }">
      <Transition name="page" mode="out-in">
        <component :is="Component" :key="route.path" />
      </Transition>
    </RouterView>
  </main>

  <AppFooter />
  <MobileTabBar />

  <!-- 全局浮层 -->
  <AuthModal />
  <ReportModal />
  <CommandPalette />
</template>
