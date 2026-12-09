<script setup lang="ts">
import { CheckCircle2, AlertCircle, Info, AlertTriangle, X } from 'lucide-vue-next'
import { useUiStore } from '@/stores/ui'

const ui = useUiStore()
const icons = {
  success: CheckCircle2,
  error: AlertCircle,
  warning: AlertTriangle,
  info: Info,
} as const
</script>

<template>
  <Teleport to="body">
    <div
      class="pointer-events-none fixed left-1/2 top-4 z-[200] flex w-[min(92vw,440px)] -translate-x-1/2 flex-col gap-2"
      role="status"
      aria-live="polite"
    >
      <TransitionGroup name="toast">
        <div
          v-for="item in ui.toasts"
          :key="item.id"
          class="glass-panel pointer-events-auto flex items-start gap-3 rounded-md px-4 py-3 shadow-far"
          :class="{
            'text-success': item.type === 'success',
            'text-danger': item.type === 'error',
            'text-warning': item.type === 'warning',
            'text-brand': item.type === 'info',
          }"
        >
          <component :is="icons[item.type]" class="mt-0.5 h-5 w-5 shrink-0" />
          <p class="flex-1 text-sm font-medium leading-relaxed text-content">{{ item.message }}</p>
          <button
            class="rounded-full p-0.5 text-content-subtle transition-colors hover:text-content"
            aria-label="关闭提示"
            @click="ui.dismissToast(item.id)"
          >
            <X class="h-4 w-4" />
          </button>
        </div>
      </TransitionGroup>
    </div>
  </Teleport>
</template>

<style scoped>
.toast-enter-active,
.toast-leave-active {
  transition: all var(--dur-base) var(--ease-silk);
}

.toast-enter-from {
  opacity: 0;
  transform: translate3d(0, -16px, 0) scale(0.96);
}

.toast-leave-to {
  opacity: 0;
  transform: translate3d(0, -8px, 0) scale(0.98);
}

.toast-move {
  transition: transform var(--dur-base) var(--ease-silk);
}
</style>
