<script setup lang="ts">
import { ref } from 'vue'
import { noticeApi } from '@/api/notice'
import { useUiStore } from '@/stores/ui'
import BaseModal from '@/components/base/BaseModal.vue'
import BaseButton from '@/components/base/BaseButton.vue'

const ui = useUiStore()
const reason = ref('')
const description = ref('')
const loading = ref(false)
const reasons = ['信息不实', '涉嫌诈骗', '违法违规内容', '恶意骚扰', '重复发布', '其他原因']

async function submit(): Promise<void> {
  if (!reason.value) {
    ui.error('请选择举报原因')
    return
  }
  if (ui.reportTarget === null) return
  loading.value = true
  try {
    await noticeApi.report({
      noticeId: ui.reportTarget,
      reason: reason.value,
      description: description.value || undefined,
    })
    ui.success('举报已收到，我们会在 24 小时内处理')
    ui.closeReport()
    reason.value = ''
    description.value = ''
  } catch {
    // 统一提示
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <BaseModal
    :model-value="ui.reportTarget !== null"
    title="举报启事"
    width="460px"
    @update:model-value="ui.closeReport()"
  >
    <p class="-mt-2 mb-5 text-sm text-content-muted">请选择最贴近的情况，我们会严格保密举报人信息。</p>

    <div class="grid grid-cols-2 gap-2 sm:grid-cols-3">
      <button
        v-for="item in reasons"
        :key="item"
        class="rounded-sm border px-3 py-2.5 text-sm transition-all duration-base"
        :class="
          reason === item
            ? 'border-gold-400 bg-gold-50 text-gold-700 dark:bg-gold-900/30 dark:text-gold-300'
            : 'border-line text-content-muted hover:border-gold-300'
        "
        @click="reason = item"
      >
        {{ item }}
      </button>
    </div>

    <div class="mt-5">
      <label class="mb-2 block text-sm font-medium text-content-muted">补充说明（选填）</label>
      <textarea
        v-model="description"
        maxlength="500"
        rows="4"
        placeholder="请描述具体情况，帮助我们更快处理…"
        class="w-full resize-none rounded-sm border border-line bg-surface/70 p-3 text-sm outline-none transition-colors placeholder:text-content-subtle focus:border-gold-400"
      />
      <p class="mt-1 text-right text-xs text-content-subtle">{{ description.length }}/500</p>
    </div>

    <BaseButton block size="lg" class="mt-4" :loading="loading" @click="submit">提交举报</BaseButton>
  </BaseModal>
</template>
