<script setup lang="ts">
withDefaults(
  defineProps<{
    width?: string
    height?: string
    circle?: boolean
    rounded?: string
  }>(),
  { width: '100%', height: '16px', rounded: 'var(--r-sm)' },
)
</script>

<template>
  <div
    class="skeleton"
    :style="{
      width,
      height,
      borderRadius: circle ? '50%' : rounded,
    }"
  />
</template>
