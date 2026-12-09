<script setup lang="ts">
import { computed } from 'vue'
import { LoaderCircle } from 'lucide-vue-next'

type Variant = 'primary' | 'gold' | 'soft' | 'ghost' | 'danger'
type Size = 'sm' | 'md' | 'lg'

const props = withDefaults(
  defineProps<{
    variant?: Variant
    size?: Size
    loading?: boolean
    disabled?: boolean
    block?: boolean
    type?: 'button' | 'submit' | 'reset'
  }>(),
  { variant: 'primary', size: 'md', type: 'button' },
)

const emit = defineEmits<{ click: [event: MouseEvent] }>()

const variantClass = computed(() => {
  const map: Record<Variant, string> = {
    primary:
      'bg-rouge-700 text-white hover:bg-rouge-800 shadow-near dark:bg-rouge-600 dark:hover:bg-rouge-500 dark:text-rouge-900',
    gold: 'bg-gold-500 text-white hover:bg-gold-600 shadow-glow',
    soft: 'bg-rouge-50 text-rouge-700 hover:bg-rouge-100 dark:bg-rouge-800/50 dark:text-rouge-200 dark:hover:bg-rouge-800',
    ghost:
      'border border-line text-content-muted hover:border-gold-400 hover:text-accent bg-surface/40',
    danger: 'bg-danger/10 text-danger hover:bg-danger/20',
  }
  return map[props.variant]
})

const sizeClass = computed(() => {
  const map: Record<Size, string> = {
    sm: 'h-8 px-3 text-sm gap-1',
    md: 'h-10 px-5 text-sm gap-2',
    lg: 'h-12 px-7 text-base gap-2',
  }
  return map[props.size]
})

function onClick(event: MouseEvent): void {
  if (props.disabled || props.loading) return
  emit('click', event)
}
</script>

<template>
  <button
    :type="type"
    :disabled="disabled || loading"
    class="base-btn relative inline-flex items-center justify-center rounded-sm font-semibold tracking-wide transition-all duration-base ease-silk sheen disabled:cursor-not-allowed disabled:opacity-50"
    :class="[variantClass, sizeClass, block ? 'w-full' : '']"
    @click="onClick"
  >
    <LoaderCircle v-if="loading" class="relative z-10 h-4 w-4 animate-spin-slow" />
    <template v-else>
      <span v-if="$slots.prefix" class="relative z-10 flex items-center"><slot name="prefix" /></span>
      <span class="relative z-10"><slot /></span>
      <span v-if="$slots.suffix" class="relative z-10 flex items-center"><slot name="suffix" /></span>
    </template>
  </button>
</template>
