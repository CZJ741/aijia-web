<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { Search, CornerDownLeft, Compass, Heart, PlusCircle, Crown, UserRound, Moon, Sun } from 'lucide-vue-next'
import { useUiStore } from '@/stores/ui'
import { useAuthStore } from '@/stores/auth'
import { requireAuth } from '@/composables/useAuthGuard'
import BaseModal from '@/components/base/BaseModal.vue'

interface Command {
  label: string
  hint: string
  icon: typeof Compass
  action: () => void
}

const ui = useUiStore()
const auth = useAuthStore()
const router = useRouter()
const keyword = ref('')
const activeIndex = ref(0)
const inputRef = ref<HTMLInputElement | null>(null)

const commands = computed<Command[]>(() => {
  const base: Command[] = [
    {
      label: '发现启事',
      hint: '首页',
      icon: Compass,
      action: () => void router.push('/'),
    },
    {
      label: '搜索启事关键词',
      hint: keyword.value ? `搜索「${keyword.value}」` : '输入后回车',
      icon: Search,
      action: () => void router.push({ path: '/', query: keyword.value ? { q: keyword.value } : {} }),
    },
    {
      label: '我的心动',
      hint: '收藏列表',
      icon: Heart,
      action: () => {
        if (requireAuth()) void router.push('/wishes')
      },
    },
    {
      label: '发布启事',
      hint: '分步向导',
      icon: PlusCircle,
      action: () => {
        if (requireAuth()) void router.push('/publish')
      },
    },
    {
      label: '会员权益',
      hint: '开通与续费',
      icon: Crown,
      action: () => void router.push('/membership'),
    },
    {
      label: '个人中心',
      hint: '资料与配额',
      icon: UserRound,
      action: () => {
        if (requireAuth()) void router.push('/me')
      },
    },
    {
      label: '切换主题',
      hint: ui.theme === 'light' ? '切换深色' : '切换浅色',
      icon: ui.theme === 'light' ? Moon : Sun,
      action: () => ui.toggleTheme(),
    },
  ]
  const q = keyword.value.trim().toLowerCase()
  return q ? base.filter((item) => `${item.label}${item.hint}`.toLowerCase().includes(q)) : base
})

watch(
  () => ui.commandOpen,
  async (open) => {
    if (open) {
      keyword.value = ''
      activeIndex.value = 0
      await nextTick()
      inputRef.value?.focus()
    }
  },
)

function onKeydown(event: KeyboardEvent): void {
  if (event.key === 'ArrowDown') {
    event.preventDefault()
    activeIndex.value = (activeIndex.value + 1) % commands.value.length
  } else if (event.key === 'ArrowUp') {
    event.preventDefault()
    activeIndex.value = (activeIndex.value - 1 + commands.value.length) % commands.value.length
  } else if (event.key === 'Enter') {
    event.preventDefault()
    run(commands.value[activeIndex.value])
  }
}

function run(command?: Command): void {
  if (!command) return
  command.action()
  ui.closeCommand()
}

// 全局快捷键注册在组件挂载时完成
function onGlobalKey(event: KeyboardEvent): void {
  if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k') {
    event.preventDefault()
    ui.commandOpen ? ui.closeCommand() : ui.openCommand()
  }
}
window.addEventListener('keydown', onGlobalKey)
onBeforeUnmount(() => window.removeEventListener('keydown', onGlobalKey))
</script>

<template>
  <BaseModal
    :model-value="ui.commandOpen"
    title="快速跳转"
    width="560px"
    @update:model-value="ui.closeCommand()"
  >
    <div class="flex items-center gap-3 border-b border-line pb-4">
      <Search class="h-5 w-5 text-content-subtle" />
      <input
        ref="inputRef"
        v-model="keyword"
        class="w-full bg-transparent text-base outline-none placeholder:text-content-subtle"
        placeholder="搜索页面或输入关键词…"
        @keydown="onKeydown"
      />
      <kbd class="rounded border border-line px-1.5 py-0.5 text-[10px] text-content-subtle">ESC</kbd>
    </div>

    <div class="mt-3 max-h-[50vh] overflow-y-auto">
      <p v-if="commands.length === 0" class="py-8 text-center text-sm text-content-subtle">
        没有匹配的命令
      </p>
      <button
        v-for="(command, index) in commands"
        :key="command.label"
        class="flex w-full items-center gap-3 rounded-sm px-3 py-3 text-left transition-colors"
        :class="index === activeIndex ? 'bg-rouge-50 dark:bg-rouge-800/60' : 'hover:bg-surface-3'"
        @mouseenter="activeIndex = index"
        @click="run(command)"
      >
        <component :is="command.icon" class="h-4 w-4 text-brand" />
        <span class="flex-1 text-sm font-medium text-content">{{ command.label }}</span>
        <span class="text-xs text-content-subtle">{{ command.hint }}</span>
        <CornerDownLeft v-if="index === activeIndex" class="h-3.5 w-3.5 text-content-subtle" />
      </button>
    </div>

    <p class="mt-4 border-t border-line pt-3 text-xs text-content-subtle">
      ↑↓ 选择 · Enter 执行 · Esc 关闭
    </p>
  </BaseModal>
</template>
