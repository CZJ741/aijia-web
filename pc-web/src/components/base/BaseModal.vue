<script setup lang="ts">
import { nextTick, onBeforeUnmount, ref, useId, watch } from 'vue'
import { X } from 'lucide-vue-next'

const props = withDefaults(
  defineProps<{
    modelValue: boolean
    title?: string
    width?: string
    closable?: boolean
  }>(),
  { width: '520px', closable: true },
)

const emit = defineEmits<{ 'update:modelValue': [value: boolean]; close: [] }>()
const dialog = ref<HTMLElement | null>(null)
const titleId = useId()
let previousFocus: HTMLElement | null = null

function close(): void {
  emit('update:modelValue', false)
  emit('close')
}

function focusFirst(): void {
  const focusable = dialog.value?.querySelectorAll<HTMLElement>(
    'button:not([disabled]), input:not([disabled]), textarea:not([disabled]), select:not([disabled]), [tabindex]:not([tabindex="-1"])',
  )
  focusable?.[0]?.focus()
}

/** 焦点陷阱 + Esc 关闭：浮层可达性 */
function onKeydown(event: KeyboardEvent): void {
  if (event.key === 'Escape' && props.closable) {
    close()
    return
  }
  if (event.key !== 'Tab' || !dialog.value) return
  const nodes = Array.from(
    dialog.value.querySelectorAll<HTMLElement>(
      'button:not([disabled]), input:not([disabled]), textarea:not([disabled]), select:not([disabled]), [tabindex]:not([tabindex="-1"])',
    ),
  ).filter((node) => node.offsetParent !== null)
  if (nodes.length === 0) return
  const first = nodes[0]
  const last = nodes[nodes.length - 1]
  if (event.shiftKey && document.activeElement === first) {
    event.preventDefault()
    last.focus()
  } else if (!event.shiftKey && document.activeElement === last) {
    event.preventDefault()
    first.focus()
  }
}

watch(
  () => props.modelValue,
  async (open) => {
    if (open) {
      previousFocus = document.activeElement as HTMLElement | null
      document.body.style.overflow = 'hidden'
      window.addEventListener('keydown', onKeydown)
      await nextTick()
      focusFirst()
    } else {
      document.body.style.overflow = ''
      window.removeEventListener('keydown', onKeydown)
      previousFocus?.focus?.()
    }
  },
)

onBeforeUnmount(() => {
  document.body.style.overflow = ''
  window.removeEventListener('keydown', onKeydown)
})
</script>

<template>
  <Teleport to="body">
    <Transition name="overlay">
      <div
        v-if="modelValue"
        class="fixed inset-0 z-[150] flex items-end justify-center bg-rouge-900/45 backdrop-blur-[3px] sm:items-center sm:p-6"
        @click.self="closable && close()"
      >
        <Transition name="pop" appear>
          <section
            ref="dialog"
            role="dialog"
            aria-modal="true"
            :aria-labelledby="titleId"
            class="modal-panel relative w-full max-h-[92dvh] overflow-y-auto rounded-t-xl border border-line bg-surface p-6 shadow-far sm:rounded-lg sm:p-7"
            :style="{ maxWidth: width }"
          >
            <header v-if="title || closable" class="mb-5 flex items-start justify-between gap-4">
              <h2 :id="titleId" class="font-serif text-xl font-semibold tracking-wide">
                {{ title }}
              </h2>
              <button
                v-if="closable"
                class="rounded-full p-1.5 text-content-subtle transition-colors hover:bg-surface-3 hover:text-content"
                aria-label="关闭"
                @click="close"
              >
                <X class="h-5 w-5" />
              </button>
            </header>
            <slot />
          </section>
        </Transition>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
@media (max-width: 639px) {
  .modal-panel {
    max-height: 88dvh;
  }
}
</style>
