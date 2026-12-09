<script setup lang="ts">
import { computed } from 'vue'
import { avatarGradient, initialsOf } from '@/utils/format'
import { formatImageUrl } from '@/utils/image'

const props = withDefaults(
  defineProps<{
    name?: string
    src?: string
    seed?: string
    size?: number
    rounded?: 'full' | 'md'
  }>(),
  { name: '', seed: '', size: 44, rounded: 'full' },
)

const gradient = computed(() => avatarGradient(props.seed || props.name || '爱家婚恋'))
const initial = computed(() => initialsOf(props.name || '叙'))
const image = computed(() => formatImageUrl(props.src))
const px = computed(() => `${props.size}px`)
</script>

<template>
  <div
    class="relative shrink-0 overflow-hidden ring-1 ring-line/70"
    :class="rounded === 'full' ? 'rounded-full' : 'rounded-md'"
    :style="{ width: px, height: px }"
  >
    <div
      class="absolute inset-0"
      :style="{ background: `linear-gradient(135deg, ${gradient.from} 0%, ${gradient.to} 100%)` }"
    >
      <!-- 确定性几何装饰：同一用户每次一致 -->
      <svg class="absolute inset-0 h-full w-full opacity-25" viewBox="0 0 64 64" aria-hidden="true">
        <circle cx="48" cy="16" r="18" fill="white" fill-opacity="0.35" />
        <path d="M-6 64 L34 20 L70 64 Z" fill="white" fill-opacity="0.18" />
      </svg>
      <span
        class="absolute inset-0 flex items-center justify-center font-serif font-semibold text-white drop-shadow-sm"
        :style="{ fontSize: `calc(${px} * 0.42)` }"
        >{{ initial }}</span
      >
    </div>
    <img
      v-if="image"
      :src="image"
      :alt="name"
      loading="lazy"
      class="absolute inset-0 h-full w-full object-cover"
    />
  </div>
</template>
