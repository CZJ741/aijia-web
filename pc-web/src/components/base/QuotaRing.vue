<script setup lang="ts">
import { computed, ref, watch } from 'vue'

const props = withDefaults(
  defineProps<{
    value: number
    max?: number
    size?: number
    label?: string
  }>(),
  { max: 10, size: 108, label: '剩余配额' },
)

const display = ref(0)
const radius = computed(() => 44)
const circumference = computed(() => 2 * Math.PI * radius.value)
const ratio = computed(() => {
  if (props.max <= 0) return 0
  return Math.max(0, Math.min(1, props.value / props.max))
})
const dashOffset = computed(() => circumference.value * (1 - ratio.value))

watch(
  () => props.value,
  (target) => {
    const from = display.value
    const start = performance.now()
    const tick = (now: number): void => {
      const progress = Math.min(1, (now - start) / 700)
      const eased = 1 - Math.pow(1 - progress, 3)
      display.value = Math.round(from + (target - from) * eased)
      if (progress < 1) requestAnimationFrame(tick)
    }
    requestAnimationFrame(tick)
  },
  { immediate: true },
)
</script>

<template>
  <div class="relative inline-flex flex-col items-center" :style="{ width: `${size}px` }">
    <svg :width="size" :height="size" viewBox="0 0 100 100" class="-rotate-90">
      <circle cx="50" cy="50" :r="radius" fill="none" stroke="rgb(var(--border))" stroke-width="6" />
      <circle
        cx="50"
        cy="50"
        :r="radius"
        fill="none"
        stroke="rgb(var(--gold-500))"
        stroke-width="6"
        stroke-linecap="round"
        :stroke-dasharray="circumference"
        :stroke-dashoffset="dashOffset"
        style="transition: stroke-dashoffset 900ms var(--ease-silk)"
      />
    </svg>
    <div class="absolute inset-0 flex flex-col items-center justify-center">
      <span class="font-serif text-2xl font-semibold leading-none text-content">{{ display }}</span>
      <span class="mt-1 text-xs text-content-subtle">{{ label }}</span>
    </div>
  </div>
</template>
