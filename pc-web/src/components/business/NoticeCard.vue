<script setup lang="ts">
import { computed, ref } from 'vue'
import { Heart, Eye, MapPin, Images, ArrowUpRight } from 'lucide-vue-next'
import type { Notice } from '@/types'
import { useUserStore } from '@/stores/user'
import { useAuthStore } from '@/stores/auth'
import { useNoticeStore } from '@/stores/notice'
import { requireAuth } from '@/composables/useAuthGuard'
import { formatIncome, initialsOf } from '@/utils/format'
import { formatImageList } from '@/utils/image'
import BaseTag from '@/components/base/BaseTag.vue'

const props = defineProps<{ notice: Notice; index?: number }>()
const emit = defineEmits<{ detail: [notice: Notice] }>()

const userStore = useUserStore()
const authStore = useAuthStore()
const noticeStore = useNoticeStore()
const bursting = ref(false)

const images = computed(() => formatImageList(props.notice.images))
const cover = computed(() => images.value[0] || '')

/** 访客模式姓氏掩码（如 张子杰 -> *子杰），与 h5 端保持一致 */
const displayName = computed(() => {
  const name = props.notice.name || ''
  if (!authStore.isLoggedIn) return name.length > 1 ? `*${name.slice(1)}` : '*'
  return name
})

/** 整卡可点：未登录先登录，已登录进详情 */
function onCardClick(): void {
  if (!requireAuth()) return
  emit('detail', props.notice)
}
const wished = computed(() => userStore.wishIds.includes(props.notice.id))
const ageText = computed(() => (props.notice.age > 0 ? `${props.notice.age} 岁` : '年龄保密'))
const bodyText = computed(() => {
  const h = props.notice.height ? `${props.notice.height}cm` : ''
  const w = props.notice.weight ? `${props.notice.weight}kg` : ''
  return h && w ? `${h} / ${w}` : h || w
})

/** 乐观更新 + 心形粒子微动效，点击反馈先于网络返回 */
async function onWish(): Promise<void> {
  if (!requireAuth()) return
  if (!wished.value) {
    bursting.value = true
    window.setTimeout(() => (bursting.value = false), 520)
  }
  try {
    await noticeStore.toggleWish(props.notice.id)
  } catch {
    // 回滚已在 store 内完成
  }
}
</script>

<template>
  <article
    v-reveal
    :data-reveal-delay="(index ?? 0) % 6 * 60"
    class="group card-surface cursor-pointer overflow-hidden transition-all duration-base ease-silk hover:-translate-y-1.5 hover:border-gold-300 hover:shadow-lift"
    @click="onCardClick"
  >
    <!-- 图片区：hover 缓慢放大 + 遮罩渐变加深 -->
    <div class="relative aspect-[4/3] overflow-hidden bg-surface-3">
      <img
        v-if="cover"
        :src="cover"
        :alt="displayName"
        loading="lazy"
        class="h-full w-full object-cover transition-transform duration-[700ms] ease-silk group-hover:scale-[1.04]"
      />
      <div
        v-else
        class="flex h-full w-full items-center justify-center bg-gradient-to-br from-rouge-200 to-gold-200 font-serif text-5xl font-light text-white/85"
      >
        {{ initialsOf(displayName) }}
      </div>

      <div
        class="absolute inset-0 bg-gradient-to-t from-rouge-900/70 via-rouge-900/5 to-transparent opacity-80 transition-opacity duration-base group-hover:opacity-95"
      />

      <div class="absolute left-4 top-4 flex flex-wrap gap-2">
        <BaseTag v-if="notice.isPublisherVerified" tone="gold">已实名</BaseTag>
        <BaseTag v-if="notice.publisherRole !== '本人'" tone="rouge">{{ notice.publisherRole }}发布</BaseTag>
      </div>

      <!-- 心动按钮：粒子扩散 -->
      <button
        class="absolute right-4 top-4 flex h-10 w-10 items-center justify-center rounded-full bg-white/85 backdrop-blur-sm transition-all duration-base hover:scale-110"
        :class="wished ? 'text-danger' : 'text-rouge-600'"
        :aria-label="wished ? '取消心动' : '加入心动'"
        @click.stop="onWish"
      >
        <Heart class="h-[18px] w-[18px]" :fill="wished ? 'currentColor' : 'none'" />
        <template v-if="bursting">
          <span
            v-for="i in 6"
            :key="i"
            class="particle"
            :style="{ '--angle': `${i * 60}deg` } as Record<string, string>"
          />
        </template>
      </button>

      <div class="absolute inset-x-4 bottom-4 text-white">
        <h3 class="font-serif text-xl font-semibold tracking-wide drop-shadow-sm">
          {{ displayName }}
          <span class="ml-1 text-sm font-normal opacity-90">{{ ageText }}</span>
        </h3>
        <p class="mt-1 flex items-center gap-1 text-xs opacity-90">
          <MapPin class="h-3 w-3" /> {{ notice.workCity || '城市未填写' }}
          <span class="mx-1 opacity-50">·</span>{{ notice.gender }}
        </p>
      </div>

      <span
        v-if="images.length > 1"
        class="absolute bottom-4 right-4 flex items-center gap-1 rounded-full bg-rouge-900/45 px-2 py-1 text-[11px] text-white backdrop-blur-sm"
      >
        <Images class="h-3 w-3" />{{ images.length }}
      </span>
    </div>

    <!-- 信息区：标签为第二层级 -->
    <div class="p-4">
      <div class="flex flex-wrap gap-1.5">
        <BaseTag v-if="notice.occupation" tone="neutral">{{ notice.occupation }}</BaseTag>
        <BaseTag v-if="notice.education" tone="rouge">{{ notice.education }}</BaseTag>
        <BaseTag v-if="bodyText" tone="neutral">{{ bodyText }}</BaseTag>
        <BaseTag v-if="notice.income" tone="gold">{{ formatIncome(notice.income) }}</BaseTag>
        <BaseTag v-if="notice.isPublicSector" tone="success">体制内</BaseTag>
      </div>

      <p class="mt-3 line-clamp-2 min-h-[42px] text-sm leading-relaxed text-content-muted">
        {{ notice.remark || '一位认真生活的人，期待遇见同频的你。' }}
      </p>

      <div class="mt-4 flex items-center justify-between border-t border-line pt-3">
        <span class="flex items-center gap-1 text-xs text-content-subtle">
          <Eye class="h-3.5 w-3.5" />{{ notice.viewCount }} 次浏览
        </span>
        <button
          class="group/btn flex items-center gap-1 text-sm font-medium text-brand transition-colors hover:text-accent"
          @click.stop="onCardClick"
        >
          查看详情
          <ArrowUpRight class="h-3.5 w-3.5 transition-transform duration-base group-hover/btn:translate-x-0.5 group-hover/btn:-translate-y-0.5" />
        </button>
      </div>
    </div>
  </article>
</template>

<style scoped>
.particle {
  position: absolute;
  left: 50%;
  top: 50%;
  width: 5px;
  height: 5px;
  margin: -2.5px;
  border-radius: 50%;
  background: rgb(var(--danger));
  animation: burst 520ms var(--ease-silk) forwards;
}

@keyframes burst {
  from {
    transform: rotate(var(--angle)) translateY(0) scale(1);
    opacity: 1;
  }
  to {
    transform: rotate(var(--angle)) translateY(-24px) scale(0);
    opacity: 0;
  }
}
</style>
