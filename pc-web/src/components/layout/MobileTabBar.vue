<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Compass, Heart, PlusCircle, UserRound } from 'lucide-vue-next'
import { requireAuth } from '@/composables/useAuthGuard'

const route = useRoute()
const router = useRouter()

const items = [
  { label: '发现', path: '/', icon: Compass, auth: false },
  { label: '心动', path: '/wishes', icon: Heart, auth: true },
  { label: '发布', path: '/publish', icon: PlusCircle, auth: true },
  { label: '我的', path: '/me', icon: UserRound, auth: true },
]

const active = computed(() => (path: string) =>
  path === '/' ? route.path === '/' : route.path.startsWith(path),
)

function go(path: string, needsAuth: boolean): void {
  if (needsAuth && !requireAuth()) return
  void router.push(path)
}
</script>

<template>
  <nav
    class="glass-panel fixed inset-x-0 bottom-0 z-40 flex border-x-0 border-b-0 pb-[env(safe-area-inset-bottom)] md:hidden"
    aria-label="底部导航"
  >
    <button
      v-for="item in items"
      :key="item.path"
      class="relative flex min-h-[56px] flex-1 flex-col items-center justify-center gap-1 transition-colors"
      :class="active(item.path) ? 'text-brand' : 'text-content-subtle'"
      @click="go(item.path, item.auth)"
    >
      <component :is="item.icon" class="h-5 w-5" :stroke-width="active(item.path) ? 2.2 : 1.7" />
      <span class="text-[11px] font-medium">{{ item.label }}</span>
    </button>
  </nav>
</template>
