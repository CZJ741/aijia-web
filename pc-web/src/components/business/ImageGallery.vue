<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { ChevronLeft, ChevronRight, Maximize2, X } from 'lucide-vue-next'
import { formatImageList } from '@/utils/image'

const props = defineProps<{ images: unknown[]; name?: string }>()
const current = ref(0)
const fullscreen = ref(false)
const touchStartX = ref(0)

const list = computed(() => formatImageList(props.images))
watch(list, () => (current.value = 0))

function go(step: number): void {
  if (list.value.length === 0) return
  current.value = (current.value + step + list.value.length) % list.value.length
}

function onKey(event: KeyboardEvent): void {
  if (event.key === 'ArrowLeft') go(-1)
  else if (event.key === 'ArrowRight') go(1)
  else if (event.key === 'Escape') fullscreen.value = false
}

function onTouchStart(event: TouchEvent): void {
  touchStartX.value = event.changedTouches[0].clientX
}

function onTouchEnd(event: TouchEvent): void {
  const delta = event.changedTouches[0].clientX - touchStartX.value
  if (Math.abs(delta) > 40) go(delta < 0 ? 1 : -1)
}

onMounted(() => window.addEventListener('keydown', onKey))
onBeforeUnmount(() => window.removeEventListener('keydown', onKey))
</script>

<template>
  <div v-if="list.length > 0">
    <!-- 主图：键盘左右切换 + 手势滑动 -->
    <div
      class="group relative aspect-[4/3] overflow-hidden rounded-md bg-surface-3 sm:aspect-[16/10]"
      @touchstart.passive="onTouchStart"
      @touchend.passive="onTouchEnd"
    >
      <Transition name="fade" mode="out-in">
        <img
          :key="list[current]"
          :src="list[current]"
          :alt="`${name || '启事'} 图片 ${current + 1}`"
          class="h-full w-full object-cover"
        />
      </Transition>

      <div class="pointer-events-none absolute inset-0 bg-gradient-to-t from-rouge-900/25 to-transparent" />

      <button
        v-if="list.length > 1"
        class="absolute left-4 top-1/2 flex h-10 w-10 -translate-y-1/2 items-center justify-center rounded-full bg-white/85 text-rouge-700 opacity-0 shadow-near transition-opacity duration-base group-hover:opacity-100 max-md:opacity-100"
        aria-label="上一张"
        @click="go(-1)"
      >
        <ChevronLeft class="h-5 w-5" />
      </button>
      <button
        v-if="list.length > 1"
        class="absolute right-4 top-1/2 flex h-10 w-10 -translate-y-1/2 items-center justify-center rounded-full bg-white/85 text-rouge-700 opacity-0 shadow-near transition-opacity duration-base group-hover:opacity-100 max-md:opacity-100"
        aria-label="下一张"
        @click="go(1)"
      >
        <ChevronRight class="h-5 w-5" />
      </button>

      <button
        class="absolute bottom-4 right-4 flex items-center gap-1.5 rounded-full bg-rouge-900/45 px-3 py-1.5 text-xs text-white backdrop-blur-sm transition-colors hover:bg-rouge-900/70"
        @click="fullscreen = true"
      >
        <Maximize2 class="h-3.5 w-3.5" />查看大图
      </button>

      <span class="absolute bottom-4 left-4 rounded-full bg-rouge-900/45 px-3 py-1.5 text-xs text-white backdrop-blur-sm">
        {{ current + 1 }} / {{ list.length }}
      </span>
    </div>

    <!-- 缩略图联动 -->
    <div v-if="list.length > 1" class="no-scrollbar mt-3 flex gap-2 overflow-x-auto pb-1">
      <button
        v-for="(image, index) in list"
        :key="image"
        class="h-16 w-20 shrink-0 overflow-hidden rounded-sm border-2 transition-all duration-base"
        :class="index === current ? 'border-gold-400 opacity-100' : 'border-transparent opacity-60 hover:opacity-100'"
        @click="current = index"
      >
        <img :src="image" alt="" loading="lazy" class="h-full w-full object-cover" />
      </button>
    </div>

    <!-- 全屏预览 -->
    <Teleport to="body">
      <Transition name="overlay">
        <div
          v-if="fullscreen"
          class="fixed inset-0 z-[180] flex items-center justify-center bg-rouge-900/92 p-6"
          @click.self="fullscreen = false"
        >
          <button
            class="absolute right-6 top-6 rounded-full bg-white/10 p-2 text-white hover:bg-white/20"
            aria-label="关闭大图"
            @click="fullscreen = false"
          >
            <X class="h-6 w-6" />
          </button>
          <img :src="list[current]" :alt="name" class="max-h-full max-w-full object-contain" />
          <button
            v-if="list.length > 1"
            class="absolute left-6 top-1/2 -translate-y-1/2 rounded-full bg-white/10 p-3 text-white hover:bg-white/20"
            aria-label="上一张"
            @click="go(-1)"
          ><ChevronLeft class="h-6 w-6" /></button>
          <button
            v-if="list.length > 1"
            class="absolute right-6 top-1/2 -translate-y-1/2 rounded-full bg-white/10 p-3 text-white hover:bg-white/20"
            aria-label="下一张"
            @click="go(1)"
          ><ChevronRight class="h-6 w-6" /></button>
        </div>
      </Transition>
    </Teleport>
  </div>
</template>

<style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: opacity var(--dur-micro) var(--ease-silk);
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
