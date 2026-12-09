<script setup lang="ts">
import { computed } from 'vue'

const props = withDefaults(
  defineProps<{
    label?: string
    tone?: 'neutral' | 'rouge' | 'gold' | 'success'
    size?: 'sm' | 'md'
  }>(),
  { tone: 'neutral', size: 'sm' },
)

const toneClass = computed(() => {
  const map = {
    neutral: 'bg-surface-3 text-content-muted border-line',
    rouge: 'bg-rouge-50 text-rouge-700 border-rouge-100 dark:bg-rouge-800/60 dark:text-rouge-200 dark:border-rouge-700',
    gold: 'bg-gold-50 text-gold-700 border-gold-200 dark:bg-gold-900/30 dark:text-gold-300 dark:border-gold-800',
    success: 'bg-success/10 text-success border-success/20',
  }
  return map[props.tone]
})
</script>

<template>
  <span
    class="inline-flex items-center rounded-full border font-medium whitespace-nowrap"
    :class="[toneClass, size === 'sm' ? 'px-2.5 py-0.5 text-xs' : 'px-3 py-1 text-sm']"
  >
    <slot>{{ label }}</slot>
  </span>
</template>
