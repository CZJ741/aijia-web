<script setup lang="ts">
withDefaults(
  defineProps<{
    title?: string
    description?: string
  }>(),
  { title: '这里暂时空空的', description: '调整一下筛选条件，也许缘分就在下一屏。' },
)
</script>

<template>
  <div v-reveal class="flex flex-col items-center justify-center py-16 text-center">
    <!-- 统一线性几何插画语言：双环交叠象征相遇 -->
    <svg width="148" height="112" viewBox="0 0 148 112" fill="none" aria-hidden="true">
      <circle cx="52" cy="54" r="34" stroke="rgb(var(--rouge-300))" stroke-width="1.5" />
      <circle cx="94" cy="54" r="34" stroke="rgb(var(--gold-400))" stroke-width="1.5" />
      <path
        d="M52 20c18.8 0 34 15.2 34 34S70.8 88 52 88"
        stroke="rgb(var(--rouge-200))"
        stroke-width="1"
        stroke-dasharray="3 5"
      />
      <circle cx="73" cy="54" r="4" fill="rgb(var(--gold-400))" />
      <path d="M20 100h108" stroke="rgb(var(--border-strong))" stroke-width="1" />
      <circle cx="30" cy="100" r="2.5" fill="rgb(var(--rouge-300))" />
      <circle cx="118" cy="100" r="2.5" fill="rgb(var(--gold-400))" />
    </svg>
    <h3 class="mt-5 font-serif text-lg font-semibold text-content">{{ title }}</h3>
    <p class="mt-2 max-w-xs text-sm leading-relaxed text-content-muted">{{ description }}</p>
    <div class="mt-6"><slot /></div>
  </div>
</template>
