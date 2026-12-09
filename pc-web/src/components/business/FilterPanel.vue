<script setup lang="ts">
import { reactive, watch } from 'vue'
import { LockKeyhole, RotateCcw } from 'lucide-vue-next'
import type { NoticeFilters } from '@/types'
import BaseButton from '@/components/base/BaseButton.vue'

const props = withDefaults(
  defineProps<{
    modelValue: NoticeFilters
    isMember?: boolean
    withActions?: boolean
  }>(),
  { isMember: false, withActions: false },
)

const emit = defineEmits<{
  'update:modelValue': [value: NoticeFilters]
  apply: []
  reset: []
}>()

const draft = reactive<NoticeFilters>({ ...props.modelValue })

watch(
  () => props.modelValue,
  (value) => Object.assign(draft, value),
)

const genders = ['不限', '男', '女']
const ages = ['不限', '22-28', '28-35', '35-45', '45+']
const cities = ['不限', '北京', '上海', '广州', '深圳', '杭州', '成都', '武汉', '南京', '西安']
const educations = ['不限', '大专', '本科', '硕士', '博士']
const incomes = ['不限', '10万以下', '10-20万', '20-50万', '50万以上']

function selectGender(value: string): void {
  draft.gender = value === '不限' ? undefined : value
}
function selectAge(value: string): void {
  const map: Record<string, [number | undefined, number | undefined]> = {
    不限: [undefined, undefined],
    '22-28': [22, 28],
    '28-35': [28, 35],
    '35-45': [35, 45],
    '45+': [45, undefined],
  }
  const [min, max] = map[value]
  draft.minAge = min
  draft.maxAge = max
}
function selectCity(value: string): void {
  draft.housingLocation = value === '不限' ? undefined : value
}
function selectEducation(value: string): void {
  draft.education = value === '不限' ? undefined : value
}
function selectIncome(value: string): void {
  draft.income = value === '不限' ? undefined : value
}

function apply(): void {
  emit('update:modelValue', { ...draft })
  emit('apply')
}
function reset(): void {
  Object.keys(draft).forEach((key) => delete draft[key as keyof NoticeFilters])
  emit('update:modelValue', {})
  emit('reset')
}
</script>

<template>
  <div class="flex flex-col">
    <div class="mb-5 flex items-center justify-between">
      <h3 class="font-serif text-lg font-semibold tracking-wide">筛选条件</h3>
      <button
        class="flex items-center gap-1 text-xs text-content-subtle transition-colors hover:text-accent"
        @click="reset"
      >
        <RotateCcw class="h-3.5 w-3.5" />重置
      </button>
    </div>

    <section class="filter-group">
      <p class="filter-label">性别</p>
      <div class="chip-row">
        <button
          v-for="item in genders"
          :key="item"
          class="chip"
          :class="(draft.gender ?? '不限') === item ? 'chip-active' : ''"
          @click="selectGender(item)"
        >{{ item }}</button>
      </div>
    </section>

    <section class="filter-group">
      <p class="filter-label">年龄段</p>
      <div class="chip-row">
        <button
          v-for="item in ages"
          :key="item"
          class="chip"
          :class="(!draft.minAge && !draft.maxAge ? '不限' : `${draft.minAge}-${draft.maxAge}`) === item ? 'chip-active' : ''"
          @click="selectAge(item)"
        >{{ item }}</button>
      </div>
    </section>

    <section class="filter-group">
      <p class="filter-label">房产城市</p>
      <div class="chip-row">
        <button
          v-for="item in cities"
          :key="item"
          class="chip"
          :class="(draft.housingLocation ?? '不限') === item ? 'chip-active' : ''"
          @click="selectCity(item)"
        >{{ item }}</button>
      </div>
    </section>

    <div class="my-2 h-px bg-line" />

    <div class="mb-3 flex items-center justify-between">
      <p class="text-xs font-medium uppercase tracking-wider2 text-content-subtle">高级筛选</p>
      <span v-if="!isMember" class="flex items-center gap-1 text-[11px] text-gold-600">
        <LockKeyhole class="h-3 w-3" />会员专享
      </span>
    </div>

    <section class="filter-group" :class="!isMember ? 'pointer-events-none opacity-55' : ''">
      <p class="filter-label">学历</p>
      <div class="chip-row">
        <button
          v-for="item in educations"
          :key="item"
          class="chip"
          :class="(draft.education ?? '不限') === item ? 'chip-active' : ''"
          @click="isMember && selectEducation(item)"
        >{{ item }}</button>
      </div>
    </section>

    <section class="filter-group" :class="!isMember ? 'pointer-events-none opacity-55' : ''">
      <p class="filter-label">年收入</p>
      <div class="chip-row">
        <button
          v-for="item in incomes"
          :key="item"
          class="chip"
          :class="(draft.income ?? '不限') === item ? 'chip-active' : ''"
          @click="isMember && selectIncome(item)"
        >{{ item }}</button>
      </div>
    </section>

    <section class="filter-group" :class="!isMember ? 'pointer-events-none opacity-55' : ''">
      <p class="filter-label">身高 / 体重</p>
      <div class="flex items-center gap-2">
        <input v-model.number="draft.minHeight" type="number" placeholder="最低身高" class="mini-input" />
        <span class="text-xs text-content-subtle">—</span>
        <input v-model.number="draft.maxHeight" type="number" placeholder="最高身高" class="mini-input" />
      </div>
    </section>

    <div v-if="withActions" class="sticky bottom-0 mt-6 flex gap-3 border-t border-line bg-surface/95 pb-1 pt-4 backdrop-blur-sm">
      <BaseButton variant="ghost" class="flex-1" @click="reset">重置</BaseButton>
      <BaseButton class="flex-[2]" @click="apply">应用筛选</BaseButton>
    </div>
    <BaseButton v-else block class="mt-6" @click="apply">应用筛选</BaseButton>
  </div>
</template>

<style scoped>
.filter-group {
  margin-bottom: var(--sp-5);
}

.filter-label {
  margin-bottom: var(--sp-2);
  font-size: var(--fs-sm);
  color: rgb(var(--text-2));
}

.chip-row {
  display: flex;
  flex-wrap: wrap;
  gap: var(--sp-2);
}

.chip {
  border: 1px solid rgb(var(--border));
  border-radius: var(--r-full);
  padding: 6px 13px;
  font-size: var(--fs-xs);
  color: rgb(var(--text-2));
  background: rgb(var(--surface) / 0.6);
  transition: all var(--dur-micro) var(--ease-silk);
}

.chip:hover {
  border-color: rgb(var(--gold-300));
  color: rgb(var(--text));
}

.chip-active {
  border-color: rgb(var(--rouge-600));
  background: rgb(var(--rouge-600));
  color: white;
}

.mini-input {
  width: 100%;
  height: 38px;
  border: 1px solid rgb(var(--border));
  border-radius: var(--r-xs);
  background: rgb(var(--surface) / 0.7);
  padding: 0 10px;
  font-size: var(--fs-sm);
  outline: none;
}

.mini-input:focus {
  border-color: rgb(var(--gold-400));
}
</style>
